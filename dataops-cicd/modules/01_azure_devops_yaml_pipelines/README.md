# Module 01: Enterprise Azure DevOps YAML Pipelines & GitOps Governance

![Azure DevOps Multi-Stage YAML Architecture](../../assets/azure-devops-diagrams/azure_devops_multistage_yaml_architecture.webp)
> *Visual Reference: [Azure DevOps Multi-Stage YAML Architecture](../../assets/azure-devops-diagrams/azure_devops_multistage_yaml_architecture.webp) — End-to-end flow from Trunk-Based PR validation through immutable pipeline artifacts, YAML template enforcement, and gated environment promotion.*

> **Module Scope & Versions**: Written for **Azure DevOps Services (2025/2026)** YAML schema, Microsoft-hosted `ubuntu-24.04` agents, `AzureCLI@2` (Workload Identity Federation), `PublishPipelineArtifact@1`, and `DownloadPipelineArtifact@2`.  
> **Code Classification**: Files in this module directory (`azure-pipelines.yml`, `templates/build-and-deploy.yml`, `cross-platform/slim_ci_github_actions.yml`) are **executable pipeline definitions** (using `<PLACEHOLDER>` service connection and subscription values). Inline conceptual snippets in this README are explicitly marked as `[Conceptual]`.  
> **Canonical Runnable Home**: Full 5-environment production orchestration lives in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md); this module provides isolated teaching templates.

---

## 1. Trunk-Based Development & GitOps Foundations

*(Migrated and expanded from legacy Module 01 & Module 04)*

Long-lived feature branches (`dev`, `release/*`, `hotfix/*` diverging for weeks) cause severe merge conflicts across `.sqlproj` XML manifests, Azure Data Factory JSON definitions, and shared YAML pipelines. Enterprise Azure DevOps delivery relies on **Trunk-Based Development (TBD)**:

- **Short-Lived Feature Branches**: Engineers branch from `main`, implement focused changes, and merge back via Pull Request (PR) within **24–48 hours**.
- **Branch Policies on `main`**:
  - Require minimum **2 reviewers** (or 1 platform lead + 1 domain engineer for regulated financial-services workloads).
  - Enforce **Build Validation PR Pipeline** (runs linting, unit tests, Terraform `validate`/`plan`, `.sqlproj` build, and ADF JSON validation—never deploys to production).
  - Require linked Azure Boards Work Item and resolved review comments.
  - Enforce **Squash Merge** or **Rebase and Fast-Forward** so every commit on `main` represents a single atomic, revertible change.
- **Ephemeral PR Validation & Slim CI**:
  - For data transformations (SQL/dbt/Spark) or Terraform changes, PR pipelines validate **only modified scope** or spin up ephemeral schemas (`pr_<PR_ID>_staging`) destroyed automatically upon PR completion.
- **Local Pre-Commit Quality Gates**:
  - Before code ever reaches Azure Repos, local `.pre-commit-config.yaml` hooks (see root [`.pre-commit-config.yaml`](../../.pre-commit-config.yaml) and [Module 06](../06_azure_identity_and_security/README.md)) run `gitleaks` / `trufflehog` secret scanning, YAML syntax validation, `ruff`, and `sqlfluff` so secrets and syntax errors never enter Git history.

---

## 2. Multi-Stage YAML Pipeline Architecture

Enterprise pipelines split **Continuous Integration (CI)** from **Continuous Delivery (CD)** within a single version-controlled `azure-pipelines.yml` file:

```mermaid
flowchart TB
    PR["Pull Request to main"] -->|"PR Validation<br/>Trigger"| CIVal["Stage:<br/>Validate_And_Build<br/>Lint, Test, Build<br/>Artifact"]
    Main["Push to main"] -->|"CI Trigger"| CIVal
    CIVal -->|"PublishPipelineArtifact@1:<br/>Immutable Output"| Art[("Pipeline Artifact<br/>drop-vBuildId")]
    Art -->|"Auto-Deploy"| Dev["Stage: Deploy_DEV<br/>Environment: env-dev"]
    Dev -->|"Approval + Business<br/>Hours Check"| UAT["Stage: Deploy_UAT<br/>Environment: env-uat"]
    UAT -->|"2 Approvers + Change<br/>Ticket Check"| Prod["Stage: Deploy_PROD<br/>Environment: env-prod"]
```

### Key Architectural Principles

1. **Build Once, Promote Everywhere**: Compile binaries, `.dacpac` packages, ADF ARM templates, or Logic Apps zip bundles **once** in the `Build` stage, publish them as immutable pipeline artifacts, and deploy the exact same SHA-verified artifact across `DEV -> UAT -> PROD`. Never re-compile or `git checkout` fresh mutable dependencies in production stages.
2. **Environments as Security Boundaries**: Bind `deployment` jobs to Azure DevOps **Environments** (`env-dev`, `env-uat`, `env-prod`). Approvals, branch control (`refs/heads/main` only for PROD), business-hours checks, and ServiceNow/InvokeRESTAPI change gates live on the **Environment** and **Service Connection**—not in developer-editable YAML conditions alone.
3. **Workload Identity Federation (OIDC)**: Service connections (`sc-azure-dataops-dev-wif`, `sc-azure-dataops-prod-wif`) authenticate to Microsoft Entra ID via short-lived OIDC tokens—zero stored client secrets or expiring certificates.

---

## 3. Variable Expansion Phases & YAML Templates

Understanding **when** Azure DevOps evaluates an expression prevents subtle pipeline bugs:

| Syntax | Evaluation Phase | Use Case | Example |
|---|---|---|---|
| `${{ parameters.env }}` | **Compile Time** (before job starts) | Template conditionals, stage/job generation, choosing agent pool or service connection | `${{ if eq(parameters.deployProd, true) }}` |
| `$[ variables.myVar ]` | **Runtime (Macro / Stage-to-Stage)** | Dynamic expressions, reading output variables from previous jobs/stages | `stageDependencies.Build.BuildJob.outputs['setVar.version']` |
| `$(myVar)` | **Runtime (Step Execution)** | Passing variable values into Bash/PowerShell/task inputs | `az group show --name "$(resourceGroupName)"` |

### Template Hierarchy (`extends` vs `include`)

- **Inclusion (`template: templates/build-and-deploy.yml`)**: Promotes DRY (Don't Repeat Yourself) reuse across teams while keeping stages/jobs modular (demonstrated in [`azure-pipelines.yml`](azure-pipelines.yml) and [`templates/build-and-deploy.yml`](templates/build-and-deploy.yml)).
- **Enforcement (`extends:`)**: In regulated enterprises, a central platform repository holds a locked `extends` template that wraps downstream team steps with mandatory security scans (Gitleaks, Checkov, Microsoft Security DevOps) and restricts which environments can run.

```yaml
# [Conceptual] Enforcing governance via extends template from a protected platform repo
resources:
  repositories:
    - repository: platform-templates
      type: git
      name: PlatformEngineering/pipeline-templates
      ref: refs/tags/v2.4.0

extends:
  template: governance/secure-azure-pipeline.yml@platform-templates
  parameters:
    serviceName: "ledger-ingestion"
    buildSteps:
      - script: echo "Team-specific build steps injected safely"
```

---

## 4. Executable Pipeline Walkthrough

Review the working pipeline files in this module:

1. **[`azure-pipelines.yml`](azure-pipelines.yml)**:
   - Configures CI trigger on `main` (with `paths.exclude` for `docs/**`) and PR validation trigger on `main`.
   - Declares typed runtime `parameters` (`deployToUat`, `deployToProd`, `runExtendedChecks`).
   - Executes **Stage 1 (`ValidateAndBuild`)**: YAML/script validation, package manifest creation, and `PublishPipelineArtifact@1`.
   - Calls [`templates/build-and-deploy.yml`](templates/build-and-deploy.yml) across **DEV**, **UAT**, and **PROD** with `dependsOn` chaining and `eq(variables['Build.SourceBranch'], 'refs/heads/main')` branch guards.
2. **[`templates/build-and-deploy.yml`](templates/build-and-deploy.yml)**:
   - Strictly typed `parameters` (`environmentName`, `azureServiceConnection`, `resourceGroupName`, `artifactName`, `dependsOnStage`).
   - Uses a `deployment` job (`strategy: runOnce`) bound to Azure DevOps `environment: ${{ parameters.environmentName }}`.
   - Explicitly calls `checkout: none` + `DownloadPipelineArtifact@2` so deployment stages operate solely on immutable build artifacts.
   - Runs `AzureCLI@2` verification and deployment script using parameterized placeholders.
3. **[`cross-platform/slim_ci_github_actions.yml`](cross-platform/slim_ci_github_actions.yml)**:
   - Preserves the cross-platform GitHub Actions Slim CI (`state:modified+ --defer`) workflow for multi-cloud/dbt teams, modernized from legacy Module 04 without hardcoded AWS bucket assumptions.

---

## 5. Production Anti-Patterns vs Standards

| Area | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Artifact Handling** | Re-running `git checkout` + `npm/dotnet build` separately in DEV and PROD stages | Build once in `ValidateAndBuild`, publish via `PublishPipelineArtifact@1`, and deploy identical artifact with `checkout: none` | Prevents untested dependency drift (`latest` tag mutation) from hitting PROD |
| **Deployment Jobs** | Using plain `jobs: - job:` for PROD deployments with `condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')` only | Use `deployment:` jobs bound to Azure DevOps **Environments** with required approvals + branch control checks | Eliminates unauthorized deployments from modified PR YAML forks |
| **Secrets & Auth** | Storing Service Principal `clientSecret` in plain pipeline variables or YAML files | Use **Workload Identity Federation (OIDC)** service connections + Azure Key Vault Variable Groups | Zero secret rotation outages and zero credential exfiltration in logs |
| **Template Governance** | Copy-pasting 400-line `azure-pipelines.yml` across 40 microservices | Centralize parameterized YAML templates pinned by Git tag (`@v2.4.0`) or `extends` governance | Cuts pipeline maintenance overhead and enforces uniform compliance gates |

---

## 6. Common Failure Scenarios & Troubleshooting

1. **Error: `Unable to locate executable file` or missing artifact in `Deploy_PROD`**
   - *Cause*: `deployment` jobs do **not** automatically download pipeline artifacts unless `strategy.runOnce.deploy.steps` includes `DownloadPipelineArtifact@2` (or default auto-download behavior isn't overridden), or the artifact name differs between `PublishPipelineArtifact@1` and `DownloadPipelineArtifact@2`.
   - *Fix*: Explicitly declare `DownloadPipelineArtifact@2` with matching `artifact: 'drop'` and `path: '$(Pipeline.Workspace)/drop'`.
2. **Error: `Template parameter validation failed` or unexpected empty variable in `condition:`**
   - *Cause*: Mixing compile-time `${{ parameters.x }}` with runtime `$(var)` inside template expansion conditions (`${{ if eq(variables.x, 'prod') }}` evaluates before runtime variables exist!).
   - *Fix*: Use compile-time `parameters` inside `${{ if ... }}` directives, and runtime `variables` inside job/step `condition: eq(variables['Build.SourceBranch'], 'refs/heads/main')`.
3. **Error: `##[error]This pipeline needs permission to access a resource before this run can continue`**
   - *Cause*: First run referencing a protected Azure DevOps `environment` or `serviceConnection` requires one-time resource authorization (or `Branch control` check failed because the pipeline ran from a feature branch).
   - *Fix*: Authorize the pipeline in Azure DevOps **Project Settings -> Service Connections / Environments -> Security**, and verify `Build.SourceBranch` matches the allowed branch policy.

---

## 7. Official Documentation References

- [Azure Pipelines YAML Schema Reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/?view=azure-devops)
- [Azure Pipelines Templates & Extends Security](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops)
- [Deployment Jobs & Environments](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops)
- [Runtime Parameters vs Variables & Expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops)
- [Workload Identity Federation for Azure Resource Manager Service Connections](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure?view=azure-devops)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*

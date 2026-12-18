# Enterprise Banking Data Platform (EBDP) — Pipeline & Variable Template Architecture

> **Core Invariant**: **Build Once, Publish an Immutable Artifact, Promote the Same Artifact Across Every Environment (`DEV → TEST → SIT → UAT → PROD`).**  
> **Primary Pipeline**: [`azure-pipelines-master.yml`](./azure-pipelines-master.yml)

---

## 1. End-to-End 14-Point Enterprise CI/CD Lifecycle

```mermaid
flowchart TB
    WS["1. Developer Workstation<br/>pre-commit + gitleaks"] --> FB["2. Git Feature Branch<br/>feat/* from main"]
    FB --> PR["3. Pull Request<br/>2 Reviewers + Work Item"]
    PR --> PRVal["4. PR Validation Stage<br/>TF fmt/validate, JSON,<br/>YAML"]
    PRVal --> Sec["5. Quality & Security<br/>Gates<br/>SonarQube, Checkmarx,<br/>Snyk, Gitleaks"]
    Sec --> Build["6. Build & Packaging<br/>.sqlproj → .dacpac +<br/>SBOM + SHA256"]
    Build --> Pub["7. Artifact Publication<br/>ebdp-dacpac +<br/>ebdp-platform-bundle"]
    Pub --> Dev["8. DEV Deploy<br/>Auto-Deploy via WIF"]
    Dev --> Test["9. TEST Deploy<br/>Automated Smoke + SQL<br/>Check"]
    Test --> Sit["10. SIT Deploy<br/>Integration + Exclusive<br/>Lock"]
    Sit --> Uat["11. UAT Deploy<br/>Business Sign-Off +<br/>Private Link"]
    Uat --> Gate["12. PROD Approval Gate<br/>CAB + ServiceNow CRQ +<br/>2-Person Rule"]
    Gate --> Prod["13. PROD Deployment<br/>Sequential Lock +<br/>Blue-Green"]
    Prod --> Verify["14. Post-Deploy &<br/>Monitor<br/>7-Point Smoke + Log<br/>Analytics KQL"]
```

---

## 2. Azure Pipelines Concepts & Mechanics Reference

| Concept | Definition & Operational Behavior |
|---|---|
| **CI vs. CD** | **Continuous Integration (CI)** validates, tests, scans, and compiles source into immutable artifacts on every PR/merge. **Continuous Delivery/Deployment (CD)** promotes those exact artifacts safely through gated environments (`DEV → PROD`). |
| **Multi-Stage vs. Multi-Job** | **Stages** represent major lifecycle phases (`PR_Validation`, `Security_Validation`, `Build_Immutable_Artifacts`, `Deploy_Prod`) separated by approval boundaries. **Jobs** run concurrently or sequentially inside a stage on isolated agent VMs. |
| **Jobs vs. Deployment Jobs** | Standard `job:` runs stateless build/test tasks. `deployment:` targets a named Azure DevOps `environment:` (`ebdp-prod`), enabling deployment history traceability, Environment Approvals & Checks, and rollout strategies (`runOnce`, `rolling`, `canary`). |
| **Steps vs. Jobs vs. Stages** | `Step` = single task/script on one agent; `Job` = group of steps sharing one filesystem on one agent; `Stage` = group of jobs sharing a logical lifecycle boundary and environment gate. |
| **Compile-Time vs. Runtime Expressions** | `${{ ... }}` expands **before** pipeline execution starts (ideal for template loops, `parameters`, conditional stage inclusion). `$[ ... ]` evaluates at runtime across job/stage boundaries (`stageDependencies`). `$( ... )` expands inside step inputs at task execution time. |
| **Parameters vs. Variables** | `parameters` are strictly typed (`string`, `boolean`, `object`, `number`), immutable at runtime, and visible at compile time. `variables` are string key-value pairs evaluated at runtime (or loaded from Variable Groups / Key Vault). |
| **Pipeline Caching** | `Cache@2` speeds up NuGet/pip/npm restores using immutable lockfile hashes (`package-lock.json`), while never bypassing security or artifact immutability. |
| **Self-Hosted vs. Microsoft-Hosted Agents** | Microsoft-hosted (`ubuntu-24.04`) provides clean ephemeral VMs for PRs/CI; Private VNet self-hosted / Managed DevOps Pools (`pool-ebdp-private-prod`) are mandatory when `SqlPackage`, Terraform, or Key Vault calls traverse Private Endpoints. |
| **Triggers, Path Filters & Pipeline Resources** | `trigger:` / `pr:` filter by branch (`main`) and path (`projects/enterprise-azure-data-platform-devops/**`). Cross-repo pipelines use `resources.pipelines` (pipeline completion triggers) or `resources.repositories` (central `extends:` template pinning via Git tags). |
| **Release Versioning & Traceability** | `name: ebdp-$(Date:yyyyMMdd)$(Rev:.r)` paired with `step-git-metadata.yml` and `step-generate-release-manifest.yml` binds every deployed environment back to an exact commit SHA, Build ID, SBOM, and SHA256 checksum. |

---

## 3. Variable Architecture & Precedence (`DEV → TEST → SIT → UAT → PROD`)

Every deployment stage loads configuration in deterministic order:
```yaml
variables:
  - template: variables/common.yml
  - template: variables/environments/dev.yml
  - group: vg-ebdp-dev
```

| Layer | File / Resource | Sensitivity | Scope |
|---|---|---|---|
| **Common Variables** | [`variables/common.yml`](./variables/common.yml) | Non-secret | Shared tool versions, artifact names, Terraform state storage, scanner project keys |
| **Environment Templates** | [`variables/environments/{dev,test,sit,uat,prod}.yml`](./variables/environments/prod.yml) | Non-secret | Resource group, WIF service connection name, subscription ref, region, ADF/SQL/LogicApp/KeyVault/PBI/Fabric IDs, TF state key |
| **Key Vault Variable Groups** | `vg-ebdp-dev` … `vg-ebdp-prod` | **Secret** | Key Vault-backed tokens (`SERVICENOW_API_TOKEN`, `SONAR_TOKEN`, `SNYK_TOKEN`) linked via Azure DevOps Library |
| **Terraform `.tfvars`** | `../infra/terraform/environments/*.tfvars` | Non-secret | IaC SKUs, Private Endpoint flags, log retention, FinOps tags |

### Variable Precedence Rules (Lowest → Highest)
1. YAML `variables:` at root / `variables/common.yml`
2. Stage-level `variables:` / `variables/environments/<env>.yml` and linked Variable Groups (last declared wins if keys collide!)
3. Job-level `variables:`
4. Queue-time pipeline UI overrides (blocked in regulated `PROD` via `extends:` template parameters or read-only variables)

> [!WARNING]
> **Override Risk**: Defining `sqlServerName` in both `environments/prod.yml` and `vg-ebdp-prod` causes silent last-wins override behavior. Keep **non-secret topology** strictly in `variables/environments/<env>.yml` and **secrets only** in Key Vault-linked Variable Groups (`vg-ebdp-<env>`).

---

## 4. Reusable Template Inventory

### Stage Templates (`templates/stages/`)

| Template | Purpose | Inputs | Dependencies | Expected Artifacts |
|---|---|---|---|---|
| [`stage-pr-validation.yml`](./templates/stages/stage-pr-validation.yml) | PR static checks across code, TF, ADF, Logic Apps, Power BI/Fabric | `projectRoot`, `vmImageName`, `terraformVersion`, `enableSonarQube`, `sonarFlavor` | None | Test logs (no CD bundle published on PR) |
| [`stage-security-validation.yml`](./templates/stages/stage-security-validation.yml) | DevSecOps secret, SAST/SCA & dependency gates | `dependsOnStage`, `gitleaksVersion`, `scanGitHistory`, `enableCheckmarx`, `enableSnyk` | `PR_Validation` | Scan exit status / SARIF / Scan IDs |
| [`stage-build.yml`](./templates/stages/stage-build.yml) | Build `.dacpac` once & stage immutable platform bundle + SBOM | `projectRoot`, `dependsOnStage`, `dotnetSdkVersion`, artifact names | `Security_Validation` | `ebdp-dacpac`, `ebdp-platform-bundle`, `ebdp-sbom-attestation` |
| [`stage-deploy-environment.yml`](./templates/stages/stage-deploy-environment.yml) | Parameterized deployment orchestrator (`dev`/`test`/`sit`/`uat`/`prod`) | `stageName`, `environmentName` (enum), `serviceConnection`, TF state params, feature flags | Previous stage | `DeployReport-<env>.xml`, verified Azure resources |
| [`stage-post-deploy.yml`](./templates/stages/stage-post-deploy.yml) | Post-deploy artifact SHA verification & 7-point smoke tests | `stageName`, `dependsOnStage`, `environmentName`, `serviceConnection`, `resourceGroupName`, `agentPoolName` | `Deploy_Prod` | Passed smoke telemetry |

### Job Templates (`templates/jobs/`)

| Template | Purpose | Output / Artifact |
|---|---|---|
| [`job-code-quality.yml`](./templates/jobs/job-code-quality.yml) | Runs `scripts/run_tests.py`, git metadata & SonarQube gate | `gitMeta.shortSha`, `gitMeta.semanticVersion` |
| [`job-secret-scan.yml`](./templates/jobs/job-secret-scan.yml) | Runs Gitleaks against workspace or full Git history | Pass/fail gate |
| [`job-dependency-scan.yml`](./templates/jobs/job-dependency-scan.yml) | Orchestrates Checkmarx One (`CheckmarxAST@2`) & Snyk (`SnykSecurityScan@1`) | `CHECKMARXAST_CXONESCANID` |
| [`job-infrastructure-validation.yml`](./templates/jobs/job-infrastructure-validation.yml) | Runs `terraform fmt -check`, `init -backend=false`, `validate`, 5-env `.tfvars` check | Validated HCL |
| [`job-sql-build.yml`](./templates/jobs/job-sql-build.yml) | Builds `EnterpriseBankingDwh.sqlproj` & checks 5 publish profiles | `ebdp-dacpac` |
| [`job-adf-validation.yml`](./templates/jobs/job-adf-validation.yml) | Validates `arm-template-parameters-definition.json` & 5 env JSONs | Validated ADF metadata |
| [`job-logicapps-validation.yml`](./templates/jobs/job-logicapps-validation.yml) | Validates Consumption ARM + 5 env params & Standard `connections.json`/`workflow.json` | Validated Logic Apps |
| [`job-powerbi-validation.yml`](./templates/jobs/job-powerbi-validation.yml) | Validates 5-env parity across Power BI, Fabric & DABs configs | Validated BI metadata |
| [`job-package-artifacts.yml`](./templates/jobs/job-package-artifacts.yml) | Stages bundle, emits CycloneDX SBOM & SHA256 checksums, publishes artifacts | `ebdp-platform-bundle`, `ebdp-sbom-attestation` |
| [`job-deployment-verification.yml`](./templates/jobs/job-deployment-verification.yml) | Verifies checksums & runs `scripts/verify-deployment.ps1` | Verification summary |

### Step Templates (`templates/steps/`)
`step-setup-toolchain.yml`, `step-git-metadata.yml`, `step-sonarqube-scan.yml`, `step-checkmarx-scan.yml`, `step-snyk-scan.yml`, `step-gitleaks-scan.yml`, `step-build-dacpac.yml`, `step-publish-artifact.yml`, `step-download-artifact.yml`, `step-generate-release-manifest.yml`.

### Workload Deployment Templates (`templates/`)
`terraform-deploy.yml`, `dacpac-deploy.yml`, `adf-deploy.yml`, `logicapps-deploy.yml`, `databricks-fabric-deploy.yml`, `powerbi-deploy.yml`, `post-deploy-verify.yml`, `rollback-orchestration.yml` (plus `pr-validation.yml` preserved for backward compatibility with Lab 02).

---

## 5. How to Test Templates Locally

```bash
# 1. Validate YAML syntax and template file references across the repository
python3 scripts/run_tests.py

# 2. Validate 5-environment configuration parity (dev, test, sit, uat, prod)
python3 -c "
import pathlib, yaml
for env in ['dev', 'test', 'sit', 'uat', 'prod']:
    p = pathlib.Path(f'projects/enterprise-azure-data-platform-devops/pipelines/variables/environments/{env}.yml')
    data = yaml.safe_load(p.read_text(encoding='utf-8'))
    assert any(v['name'] == 'environmentName' and v['value'] == env for v in data['variables'])
    print('OK:', p)
"
```

# Level 1: Foundations — Azure DevOps & Platform Engineering

> **Level**: `L1 (Foundations)` | **Target Roles**: Junior / Associate Azure DevOps Engineer, Data Engineer transitioning to DevOps  
> **Topics Covered**: 8 Foundational Topics (every topic includes Definition, Why It Matters, Architecture, Technical Mechanics, Practical Implementation, Production Considerations, Common Failure Scenarios, Troubleshooting, Interview Questions, Official Documentation References, Prerequisites & Related Topics)

---

## Table of Contents
1. [Git Fundamentals](#1-git-fundamentals)
2. [DevOps Lifecycle](#2-devops-lifecycle)
3. [Azure DevOps Fundamentals](#3-azure-devops-fundamentals)
4. [YAML Basics](#4-yaml-basics)
5. [CI/CD Principles](#5-cicd-principles)
6. [Azure Resource Fundamentals](#6-azure-resource-fundamentals)
7. [SQL Deployment Fundamentals](#7-sql-deployment-fundamentals)
8. [Linux and Scripting Basics](#8-linux-and-scripting-basics)

---

## 1. Git Fundamentals

### Definition
Git is a distributed version control system (DVCS) that tracks file history as content-addressable snapshots (commits, trees, blobs) and enables parallel development via lightweight branches, pull requests (PRs), and cryptographic commit hashes.

### Why It Matters
In enterprise Azure environments (such as regulated banking delivery pipelines), every database schema change, YAML pipeline, ARM template, Logic App workflow, and Terraform configuration must be auditable, peer-reviewed, and traceable to a work item and commit SHA before deployment.

### Architecture
```mermaid
flowchart TB
    Dev["Developer Workstation<br/>git commit"] --> Feature["feature/ticket-123"]
    Feature -->|"Pull Request +<br/>Branch Policy"| Main["main (Protected Trunk)"]
    Main -->|"CI Trigger"| Build["Azure Pipelines Build<br/>Immutable Artifact"]
```

### Technical Mechanics
- **Snapshot Model**: Commits point to a tree SHA and parent commit SHA(s).
- **Branching Strategies**: Trunk-Based Development (short-lived feature branches merged via PR to `main`) minimizes merge conflicts for `.sqlproj`, ADF JSON, and YAML files compared to long-lived GitFlow branches.
- **Branch Policies in Azure Repos**: Require minimum reviewers, linked work items, build validation pipelines, and comment resolution before PR completion.

### Practical Implementation
```bash
# Trunk-based feature workflow with clean history
git checkout main
git pull origin main
git checkout -b feat/add-customer-index
# Make changes, stage, and commit with work-item reference
git add sql/Tables/Customers.sql
git commit -m "feat(sql): add IX_Customers_RegionId covering index"
git push -u origin feat/add-customer-index
```

### Production Considerations
- Enforce **Squash Merge** or **Rebase and Fast-Forward** on `main` to keep rollback history clean and readable.
- Protect `main` and `adf_publish` with Azure Repos branch policies; never allow direct pushes to `main`.
- Configure `.gitignore` to exclude `bin/`, `obj/`, `*.dacpac`, `.terraform/`, `*.tfstate*`, and local `local.settings.json` secrets.

### Common Failure Scenarios
1. **Merge conflicts in ADF or `.sqlproj` XML files** caused by long-lived branches diverging from `main`.
2. **Accidental secret commits** (connection strings, SAS tokens, SQL passwords) pushed to remote history.
3. **Detached HEAD or force-push overwrites** during interactive rebases on shared branches.

### Troubleshooting
```bash
# Inspect commit graph and verify what changed in a PR branch
git log --oneline --graph --decorate -n 15
git diff origin/main...HEAD --stat

# Undo a bad local commit safely without rewriting shared remote history
git revert <commit-sha>
```

### Interview Questions
- **Q**: Why is Trunk-Based Development preferred over GitFlow for SQL projects and ADF repositories?  
  **A**: `.sqlproj` files and ADF `adf_publish` ARM templates are prone to structural merge conflicts when branches stay open for weeks; short-lived PR branches reduce conflict surface and keep CI feedback fast.
- **Q**: What is the difference between `git merge --squash` and `git rebase`?  
  **A**: Squash merge combines all feature commits into one commit on the target branch; rebase replays commits linearly onto the updated base tip (rewriting commit SHAs).

### Official Documentation References
- [Azure Repos Git Documentation](https://learn.microsoft.com/en-us/azure/devops/repos/git/)
- [Branch Policies in Azure Repos](https://learn.microsoft.com/en-us/azure/devops/repos/git/branch-policies)

### Prerequisites and Related Topics
- **Prerequisites**: None
- **Related Topics**: [Azure DevOps Fundamentals](#3-azure-devops-fundamentals), [CI/CD Principles](#5-cicd-principles), [Module 01: Azure DevOps YAML Pipelines](../modules/01_azure_devops_yaml_pipelines/README.md)

---

## 2. DevOps Lifecycle

### Definition
The DevOps lifecycle is a continuous engineering loop—Plan, Code, Build, Test, Release, Deploy, Operate, and Monitor—that unifies software/data development and platform operations through automation, shared ownership, and rapid feedback.

### Why It Matters
Manual handoffs between developers, DBAs, and release teams cause configuration drift, slow release cycles, and high change failure rates. An automated DevOps lifecycle makes every environment reproducible from version control.

### Architecture
```mermaid
flowchart TB
    Plan["Plan Azure Boards"] --> Code["Code Azure Repos"]
    Code --> Build["Build<br/>CI Pipeline"]
    Build --> Test["Test PR Validation"]
    Test --> Release["Release<br/>Approvals & Gates"]
    Release --> Deploy["Deploy<br/>DEV to PROD"]
    Deploy --> Operate["Operate & Monitor<br/>Azure Monitor"]
    Operate -->|"Feedback & Incidents"| Plan
```

### Technical Mechanics
- **Shift-Left Quality**: Linting, unit tests, static SQL analysis, and `terraform validate` run at PR time rather than waiting for UAT/PROD.
- **Immutable Artifacts**: Build once during CI, then promote the exact verified artifact (`.dacpac`, zip package, Terraform plan, ARM template) across DEV → TEST → UAT → PROD.
- **Closed-Loop Telemetry**: Deployment markers and failure alerts in Azure Monitor feed directly back into backlog improvements.

### Practical Implementation
```yaml
# Conceptual lifecycle stages in azure-pipelines.yml
stages:
  - stage: CI_Build_And_Validate
    jobs: [...]
  - stage: Deploy_DEV
    dependsOn: CI_Build_And_Validate
  - stage: Deploy_UAT
    dependsOn: Deploy_DEV
  - stage: Deploy_PROD
    dependsOn: Deploy_UAT
```

### Production Considerations
- Separate **Continuous Integration (Build/Validate)** from **Continuous Delivery (Environment Promotion)** so broken code never produces deployable artifacts.
- Tie every production deployment to traceable work items and pipeline build numbers for enterprise auditability.

### Common Failure Scenarios
1. **Rebuilding artifacts per environment** instead of promoting one immutable build artifact (causing "worked in UAT, failed in PROD" drift).
2. **Manual hotfixes applied in Azure Portal** bypassing the DevOps loop and overwritten on the next pipeline run.

### Troubleshooting
- Compare deployed artifact version/commit SHA against the pipeline run summary and Azure Resource Deployment history (`az deployment group list`).

### Interview Questions
- **Q**: Why does "build once, deploy many" matter in an enterprise DevOps lifecycle?  
  **A**: Compiling code separately for UAT and PROD risks dependency drift or compiler flag differences; promoting one signed/versioned artifact guarantees binary parity.

### Official Documentation References
- [What is DevOps? — Microsoft Learn](https://learn.microsoft.com/en-us/devops/what-is-devops)

### Prerequisites and Related Topics
- **Prerequisites**: [Git Fundamentals](#1-git-fundamentals)
- **Related Topics**: [CI/CD Principles](#5-cicd-principles), [Module 07: Release Management](../modules/07_release_management_and_production_ops/README.md)

---

## 3. Azure DevOps Fundamentals

### Definition
Azure DevOps Services is Microsoft's integrated engineering platform comprising **Azure Repos** (Git), **Azure Pipelines** (YAML CI/CD), **Azure Boards** (Agile/Scrum work tracking), **Azure Artifacts** (NuGet/PyPI/Universal feeds), and **Azure Test Plans**.

### Why It Matters
Enterprise Microsoft-centric organizations frequently standardize on Azure DevOps because of native Microsoft Entra ID integration, Environment Approval Gates, Service Connections, and granular project/repository RBAC.

### Architecture
```mermaid
flowchart TD
    Org["Azure DevOps<br/>Organization"] --> Proj["Project (e.g.,<br/>Enterprise-Data-Platform)"]
    Proj --> Repos["Azure Repos (Git)"]
    Proj --> Boards["Azure Boards (Work<br/>Items)"]
    Proj --> Pipelines["Azure Pipelines (YAML +<br/>Environments)"]
    Proj --> Artifacts["Azure Artifacts (Feeds)"]
    Pipelines -->|"Service Connection<br/>(WIF/OIDC)"| Azure["Azure Subscriptions"]
```

### Technical Mechanics
- **Organization → Project → Service Hierarchy**: Permissions, Agent Pools, and Service Connections are scoped at Organization or Project level and shared selectively.
- **Variable Groups & Secure Files**: Managed under `Pipelines > Library`; can link directly to Azure Key Vault secrets.
- **Environments**: Logical targets (`dev`, `uat`, `prod`) supporting approvals, business-hours checks, branch control, and deployment history.

### Practical Implementation
```bash
# Azure DevOps CLI basics (requires azure-devops extension)
az extension add --name azure-devops
az devops configure --defaults organization=https://dev.azure.com/myorg project=EnterpriseData

# List pipelines and recent runs
az pipelines list --output table
az pipelines runs list --top 5 --output table
```

### Production Considerations
- Configure **Project Settings → Pipelines → Settings** to restrict job authorization scope to current project and limit secret variable exposure on forked PRs.
- Use **Workload Identity Federation** service connections instead of expiring client secrets.

### Common Failure Scenarios
1. **Pipeline lacks permission to use a Service Connection or Environment** when a new YAML file is created.
2. **Classic UI Release Pipelines** drifting out of sync because configuration is stored in UI JSON rather than Git YAML.

### Troubleshooting
- Check **Pipeline > Edit > Triggers / Permissions** and **Project Settings > Service connections > Security** to verify pipeline authorization.

### Interview Questions
- **Q**: Why do enterprises prefer YAML Multi-Stage Pipelines over Classic Release Pipelines in Azure DevOps?  
  **A**: YAML pipelines live in Git alongside application/SQL code, support PR review, enable reusable templates across teams, and eliminate hidden UI configuration drift.

### Official Documentation References
- [Azure DevOps Documentation](https://learn.microsoft.com/en-us/azure/devops/)
- [Azure DevOps CLI Reference](https://learn.microsoft.com/en-us/cli/azure/devops)

### Prerequisites and Related Topics
- **Prerequisites**: [Git Fundamentals](#1-git-fundamentals)
- **Related Topics**: [YAML Basics](#4-yaml-basics), [Advanced Azure Pipelines](level_2_practitioner.md#1-advanced-azure-pipelines)

---

## 4. YAML Basics

### Definition
YAML (YAML Ain't Markup Language) is a human-readable, indentation-sensitive data serialization format used declaratively to define Azure Pipelines, Kubernetes manifests, GitHub Actions workflows, and configuration files.

### Why It Matters
A single misplaced two-space indentation, unquoted colon, or boolean coercion (`yes`/`no`/`on`/`off`) in `azure-pipelines.yml` breaks pipeline compilation before any agent runs.

### Architecture
```text
Scalar types:   string ("dev"), integer (30), boolean (true/false)
Mappings:       key: value (2-space indent)
Sequences:      - item1
                - item2
Multi-line:     | (literal block, preserves newlines)
                > (folded block, joins lines)
```

### Technical Mechanics
- **Indentation**: Always use spaces (never tabs); Azure Pipelines standard is 2 spaces.
- **Quoting Rules**: Quote strings containing colons (`"Build: SQL"`), leading asterisks, or cron expressions (`"0 2 * * *"`).
- **Multi-line Scripts**: Use `|` for inline PowerShell/Bash scripts in `script:`, `bash:`, or `pwsh:` steps.

### Practical Implementation
```yaml
trigger:
  branches:
    include:
      - main

pool:
  vmImage: "ubuntu-latest"

variables:
  buildConfiguration: "Release"

steps:
  - bash: |
      set -euo pipefail
      echo "Building configuration: $(buildConfiguration)"
    displayName: "Print build configuration"
```

### Production Considerations
- Validate YAML locally with Python (`yaml.safe_load`) or IDE extensions (Azure Pipelines VS Code extension) before committing.
- Avoid YAML anchors (`&`, `*`) inside Azure Pipelines when passing parameters across template files—use explicit Azure Pipelines `parameters:` instead.

### Common Failure Scenarios
1. **Tabs mixed with spaces** causing `while scanning for the next token, found character '\t'`.
2. **Unquoted colon in `displayName`** (`displayName: Deploy: PROD`) causing YAML mapping parse error.
3. **Boolean coercion** where environment codes like `no` (Norway) are parsed as `false` unless quoted (`"no"`).

### Troubleshooting
```bash
# Quick local YAML syntax validation in Python
python3 -c "import yaml, sys; yaml.safe_load(open(sys.argv[1]))" azure-pipelines.yml
```

### Interview Questions
- **Q**: What is the difference between `|` and `>` in YAML multi-line strings?  
  **A**: `|` (literal) preserves line breaks—ideal for shell/PowerShell scripts; `>` (folded) collapses single newlines into spaces.

### Official Documentation References
- [Azure Pipelines YAML Schema Reference](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure DevOps Fundamentals](#3-azure-devops-fundamentals)
- **Related Topics**: [YAML Templates](level_2_practitioner.md#2-yaml-templates), [Runbook: YAML Parsing Errors](../reference/runbooks/07_azure_devops_pipeline_failures_and_yaml_errors.md)

---

## 5. CI/CD Principles

### Definition
**Continuous Integration (CI)** automatically builds, lints, and tests code changes on every commit/PR; **Continuous Delivery (CD)** ensures validated artifacts can be promoted deterministically across environments with automated or human-approved gates.

### Why It Matters
CI catches syntax, schema, and security defects within minutes on small PRs; CD eliminates manual deployment toil and ensures consistent, repeatable releases to TEST, UAT, and PROD.

### Architecture
```mermaid
flowchart TB
    PR["Pull Request"] -->|"CI Trigger"| Lint["Lint & Static Scan"]
    Lint --> Build["Compile & Unit Test"]
    Build -->|"Merge to main"| Package["Publish Versioned<br/>Artifact"]
    Package --> DEV["Auto Deploy DEV"]
    DEV -->|"Gate + Approval"| PROD["Deploy PROD + Verify"]
```

### Technical Mechanics
- **CI Feedback Loop**: Fast checks (< 5–10 minutes) run on PRs (`pr:` trigger).
- **CD Promotion**: Pipeline artifacts (`PublishPipelineArtifact@1` / `DownloadPipelineArtifact@2`) guarantee the same package tested in DEV/UAT is deployed to PROD.
- **Idempotency**: Running a deployment twice with the same artifact version should leave the target environment in the exact same valid state.

### Practical Implementation
- Enforce PR validation on `main` that runs `terraform validate`, `dotnet build` on `.sqlproj`, YAML checks, and secret scanning before allowing merge.

### Production Considerations
- Separate **PR validation pipelines** (read-only `terraform plan`, `SqlPackage /Action:Script` or build-only) from **deployment pipelines** that mutate environments.
- Never allow PR pipelines from untrusted forks to access production service connections.

### Common Failure Scenarios
1. **Flaky tests** causing engineers to bypass CI gates.
2. **Non-idempotent post-deployment SQL scripts** failing on the second run (e.g., `INSERT` without `IF NOT EXISTS` or `MERGE`).

### Troubleshooting
- Inspect pipeline timeline logs, verify trigger filters (`paths:` / `branches:`), and test deployment scripts twice consecutively in DEV to verify idempotency.

### Interview Questions
- **Q**: What is the difference between Continuous Delivery and Continuous Deployment?  
  **A**: Continuous Delivery keeps every build in a deployable state with an optional manual approval gate before production; Continuous Deployment automatically releases every passing build to production without manual intervention.

### Official Documentation References
- [Key Concepts for New Azure Pipelines Users](https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/key-pipelines-concepts)

### Prerequisites and Related Topics
- **Prerequisites**: [DevOps Lifecycle](#2-devops-lifecycle), [YAML Basics](#4-yaml-basics)
- **Related Topics**: [Multi-Stage Pipelines](level_2_practitioner.md#3-multi-stage-pipelines)

---

## 6. Azure Resource Fundamentals

### Definition
Azure Resource Manager (ARM) organizes cloud infrastructure hierarchically across **Management Groups → Subscriptions → Resource Groups → Resources**, governed by Role-Based Access Control (RBAC), region placement, resource tags, and Azure Policy.

### Why It Matters
Every Azure DevOps service connection, Terraform module, ADF linked service, and Key Vault reference targets specific Azure scopes (`subscriptionId`, `resourceGroupName`, `resourceId`). Misunderstanding scope inheritance leads to overly broad permissions or blocked deployments.

### Architecture
```mermaid
flowchart TD
    Root["Entra ID Tenant & Root<br/>Management Group"] --> SubDev["Subscription:<br/>Data-NonProd"]
    Root --> SubProd["Subscription: Data-Prod"]
    SubDev --> RGDev["RG: rg-data-dev-weu"]
    RGDev --> ADLS["ADLS Gen2 Storage"]
    RGDev --> SQL["Azure SQL Server & DB"]
    RGDev --> ADF["Azure Data Factory"]
    RGDev --> KV["Azure Key Vault"]
```

### Technical Mechanics
- **Resource Group**: Logical lifecycle container—resources sharing a deployment lifecycle (e.g., one application/data domain per environment) belong together.
- **ARM Templates & Bicep**: Declarative JSON/DSL compiled and deployed via `AzureResourceManagerTemplateDeployment@3` or `az deployment group create`.
- **Consistent Naming & Tagging**: Standard convention like `<workload>-<env>-<region>-<type>` plus mandatory tags (`Environment`, `CostCenter`, `Owner`, `ManagedBy`).

### Practical Implementation
```bash
# Inspect current Azure subscription, resource groups, and resources
az account show --output table
az group list --output table
az resource list --resource-group rg-data-dev-weu --output table
```

### Production Considerations
- Separate Non-Prod (DEV/TEST/UAT) and PROD into distinct Azure Subscriptions to isolate blast radius, quotas, and RBAC.
- Enable resource locks (`CanNotDelete`) on stateful production resources (Production SQL Servers, ADLS Gen2 accounts, Key Vaults).

### Common Failure Scenarios
1. **Deployment fails with `AuthorizationFailed`** because the Service Connection has Contributor on one Resource Group instead of the target Resource Group or Subscription.
2. **Global unique name collision** on Storage Accounts, Key Vaults, or Azure SQL Server FQDNs.

### Troubleshooting
```bash
# Verify effective RBAC role assignments for a principal on a resource group
az role assignment list --resource-group rg-data-dev-weu --include-inherited --output table
```

### Interview Questions
- **Q**: When should resources share a Resource Group versus live in separate Resource Groups?  
  **A**: Resources that share the same deployment lifecycle, permissions, and teardown boundary belong in one Resource Group; shared foundational networking or long-lived state storage belongs in separate Resource Groups.

### Official Documentation References
- [Azure Resource Manager Overview](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/overview)

### Prerequisites and Related Topics
- **Prerequisites**: None
- **Related Topics**: [Azure CLI and PowerShell](level_2_practitioner.md#9-azure-cli-and-powershell), [Multi-Subscription Azure Architecture](level_4_architect_lead.md#2-multi-subscription-azure-architecture)

---

## 7. SQL Deployment Fundamentals

### Definition
SQL deployment fundamentals cover how database schema objects (tables, views, indexes, stored procedures, roles) and reference data are source-controlled, compiled, validated, and promoted safely across environments.

### Why It Matters
Unlike stateless application binaries, databases hold persistent business data. A flawed schema deployment can lock production tables, truncate data, or break downstream ETL pipelines and BI reports.

### Architecture
```text
State-Based (DACPAC / SSDT)                Migration-Based (Flyway / Liquibase)
  Desired schema model (.sqlproj)            Ordered versioned scripts (V1__, V2__)
  Tool computes diff at deploy time          Tool tracks applied versions in history table
  Deterministic end-state schema             Explicit step-by-step transition scripts
```

### Technical Mechanics
- **State-Based (`.sqlproj` → `.dacpac`)**: Developers maintain `CREATE TABLE` / `CREATE PROCEDURE` definitions declaratively in Git; `SqlPackage` computes the delta DDL against the target SQL Server / Azure SQL Database.
- **Migration-Based**: Developers author incremental `ALTER` scripts (`V001__...sql`); useful when exact intermediate data movement order matters, though harder to inspect current full table shape without reading history.
- **Pre/Post-Deployment Scripts**: Handle idempotent reference-data seeding or data-preserving prep work outside declarative object diffs.

### Practical Implementation
```sql
-- Idempotent Post-Deployment Reference Data Script pattern
MERGE INTO [dbo].[CurrencyLookup] AS Target
USING (VALUES
    ('EUR', 'Euro', 1),
    ('USD', 'US Dollar', 1),
    ('GBP', 'British Pound', 1)
) AS Source ([CurrencyCode], [CurrencyName], [IsActive])
ON Target.[CurrencyCode] = Source.[CurrencyCode]
WHEN MATCHED AND (Target.[CurrencyName] <> Source.[CurrencyName] OR Target.[IsActive] <> Source.[IsActive])
    THEN UPDATE SET Target.[CurrencyName] = Source.[CurrencyName], Target.[IsActive] = Source.[IsActive]
WHEN NOT MATCHED BY TARGET
    THEN INSERT ([CurrencyCode], [CurrencyName], [IsActive]) VALUES (Source.[CurrencyCode], Source.[CurrencyName], Source.[IsActive]);
```

### Production Considerations
- Always generate and inspect the deployment DDL script (`SqlPackage /Action:Script`) before executing against UAT/PROD when tables are large or schema changes are complex.
- Keep `BlockOnPossibleDataLoss=True` in production publish profiles.

### Common Failure Scenarios
1. **Adding a `NOT NULL` column without a default** to a populated table fails deployment.
2. **Non-idempotent seed script** throws primary key duplicate violations on second deployment.

### Troubleshooting
- Generate a `DeployReport.xml` via `SqlPackage /Action:DeployReport` to inspect every `Drop`, `Alter`, or `DataLoss` warning before touching production.

### Interview Questions
- **Q**: What is the core trade-off between state-based (DACPAC) and migration-based (Flyway) database deployments?  
  **A**: State-based guarantees target schema parity and catches manual drift cleanly, while migration-based gives explicit control over multi-step data transitions; enterprise SQL Server/Azure SQL teams often combine DACPAC with explicit pre/post scripts and expand-contract patterns.

### Official Documentation References
- [SQL Database Projects Overview](https://learn.microsoft.com/en-us/sql/tools/sql-database-projects/sql-database-projects)

### Prerequisites and Related Topics
- **Prerequisites**: [Git Fundamentals](#1-git-fundamentals)
- **Related Topics**: [DACPAC Deployment](level_2_practitioner.md#4-dacpac-deployment), [SqlPackage](level_2_practitioner.md#5-sqlpackage), [Module 02: SQL Server Database DevOps](../modules/02_sql_server_database_devops/README.md)

---

## 8. Linux and Scripting Basics

### Definition
Linux and shell scripting basics encompass Bash (`set -euo pipefail`, exit codes, pipes, `jq`, environment variables) and PowerShell Core (`pwsh`, `Az` module, structured objects, `$ErrorActionPreference = 'Stop'`) used inside CI/CD pipeline agents.

### Why It Matters
Azure DevOps pipelines execute on Ubuntu Linux (`ubuntu-latest`) or Windows (`windows-latest`) agents. Pipeline automation scripts that ignore exit codes or mishandle quoting silently report green builds even when deployments fail.

### Architecture
```text
Azure Pipelines Agent Step
  ├── bash / pwsh task
  ├── Strict error handling (set -euo pipefail / $ErrorActionPreference = 'Stop')
  ├── Secret masking (##vso[task.setvariable variable=X;issecret=true])
  └── Non-zero exit code -> Fails Pipeline Job immediately
```

### Technical Mechanics
- **Bash Fail-Fast**: `set -euo pipefail` fails on unset variables (`-u`), non-zero command exit (`-e`), and broken pipes (`-o pipefail`).
- **PowerShell Core (`pwsh`)**: Cross-platform on Linux and Windows agents; preferred for AzureRM/ADF/Az.DataFactory/Az.Sql automation modules.
- **Azure DevOps Logging Commands**: `##vso[task.setvariable ...]` passes outputs between steps or jobs.

### Practical Implementation
```bash
#!/usr/bin/env bash
set -euo pipefail

ENVIRONMENT="${1:-dev}"
echo "Validating deployment target: ${ENVIRONMENT}"

if [[ ! "${ENVIRONMENT}" =~ ^(dev|test|uat|prod)$ ]]; then
  echo "##vso[task.logissue type=error]Invalid environment: ${ENVIRONMENT}"
  exit 1
fi
```

### Production Considerations
- Never `echo` secret variables in scripts; even with Azure DevOps secret masking, base64-encoding or splitting strings bypasses masking.
- Pin `pwsh` module versions in agent images or scripts when relying on `Az.DataFactory` or `SqlServer`.

### Common Failure Scenarios
1. **Silent failure in multi-command Bash step** because `set -e` / `pipefail` was omitted.
2. **Line ending (`CRLF` vs `LF`) errors** (`/usr/bin/env: 'bash\r': No such file or directory`) when scripts are edited on Windows without `.gitattributes` / `.editorconfig`.

### Troubleshooting
```bash
# Check line endings and executable permissions
file scripts/deploy.sh
dos2unix scripts/deploy.sh 2>/dev/null || sed -i 's/\r$//' scripts/deploy.sh
chmod +x scripts/deploy.sh
```

### Interview Questions
- **Q**: Why must `set -euo pipefail` be placed at the top of Bash CI/CD scripts?  
  **A**: Without it, an intermediate command failure or unset variable allows subsequent commands to continue and may exit with `0`, falsely marking a failed deployment step as succeeded.

### Official Documentation References
- [Azure Pipelines Logging Commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands)

### Prerequisites and Related Topics
- **Prerequisites**: None
- **Related Topics**: [YAML Basics](#4-yaml-basics), [Azure CLI and PowerShell](level_2_practitioner.md#9-azure-cli-and-powershell)

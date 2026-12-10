# Level 2: Practitioner — Azure DevOps & Platform Engineering

> **Level**: `L2 (Practitioner)` | **Target Roles**: Azure DevOps Engineer, DataOps Engineer, Cloud Infrastructure Engineer  
> **Topics Covered**: 10 Practitioner Topics (each strictly implementing the 11-section contract: Definition, Why It Matters, Architecture, Technical Mechanics, Practical Implementation, Production Considerations, Common Failure Scenarios, Troubleshooting, Interview Questions, Official Documentation References, Prerequisites & Related Topics)

---

## Table of Contents
1. [Advanced Azure Pipelines](#1-advanced-azure-pipelines)
2. [YAML Templates](#2-yaml-templates)
3. [Multi-Stage Pipelines](#3-multi-stage-pipelines)
4. [DACPAC Deployment](#4-dacpac-deployment)
5. [SqlPackage](#5-sqlpackage)
6. [ADF CI/CD](#6-adf-cicd)
7. [Logic Apps Deployment](#7-logic-apps-deployment)
8. [Terraform Fundamentals](#8-terraform-fundamentals)
9. [Azure CLI and PowerShell](#9-azure-cli-and-powershell)
10. [Environment Configuration](#10-environment-configuration)

---

## 1. Advanced Azure Pipelines

### Definition
Advanced Azure Pipelines covers Azure Pipelines' multi-phase YAML compilation and runtime evaluation engine—including compile-time (`${{ }}`), runtime (`$[ ]`), and macro (`$( )`) variable syntax, dynamic job/stage dependencies, matrix strategies, conditional execution, pipeline caching, and self-hosted vs. Microsoft-hosted agent pools.

### Why It Matters
Basic linear YAML scripts break down as soon as a pipeline must conditionally deploy hotfixes, pass outputs from Terraform `plan` jobs to approval-gated `apply` jobs, or fan out builds across multiple SQL/Python targets. Misunderstanding Azure Pipelines' three expression evaluation phases is the #1 cause of empty variables and skipped deployment stages.

### Architecture
```mermaid
flowchart TB
    Commit["Git Push / PR"] --> Compile["1. Compile Time<br/>Expand templates + ${{<br/>parameters }}"]
    Compile --> Queue["2. Queue & Runtime<br/>Expressions<br/>Evaluate $[<br/>dependencies... ] &<br/>conditions"]
    Queue --> Agent["3. Agent Step Execution<br/>Expand $(macro) & ##vso<br/>outputs"]
    Agent --> Artifact["Immutable Pipeline<br/>Artifact"]
```

### Technical Mechanics
- **Three Evaluation Phases**:
  1. **Compile-time (`${{ ... }}`)**: Evaluated before the pipeline starts; expands `template:`, `${{ if }}`, `${{ each }}`, and `parameters`. Cannot read runtime outputs (`##vso[task.setvariable]`).
  2. **Runtime (`$[ ... ]`)**: Evaluated on the Azure Pipelines server just before a stage/job runs; resolves `dependencies.<job>.outputs['step.var']`, `stageDependencies`, and `variables`.
  3. **Macro (`$(var)`)**: Substituted inside agent tasks right before step execution; supports secret masking.
- **Cross-Job & Cross-Stage Outputs**: Steps emit `##vso[task.setvariable variable=hasChanges;isOutput=true]true`, referenced downstream as `$[ stageDependencies.Plan.PlanJob.outputs['tfPlan.hasChanges'] ]`.
- **Execution Control**: `condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))` and `strategy: matrix:` for parallel builds.

### Practical Implementation
```yaml
# Verified Azure Pipelines YAML illustrating compile-time, runtime, and cross-job outputs
trigger:
  branches:
    include:
      - main

pool:
  vmImage: "ubuntu-latest"

parameters:
  - name: targetEnvironment
    type: string
    default: "dev"
    values: ["dev", "test", "uat", "prod"]

stages:
  - stage: DetectChanges
    displayName: "Detect Changed Components"
    jobs:
      - job: DiffJob
        steps:
          - bash: |
              set -euo pipefail
              CHANGED=$(git diff --name-only HEAD~1 HEAD || true)
              if echo "${CHANGED}" | grep -q "^sql/"; then
                echo "##vso[task.setvariable variable=deploySql;isOutput=true]true"
              else
                echo "##vso[task.setvariable variable=deploySql;isOutput=true]false"
              fi
            name: pathFilter
            displayName: "Check SQL changes"

  - stage: BuildSql
    displayName: "Build SQL DACPAC (${{ parameters.targetEnvironment }})"
    dependsOn: DetectChanges
    condition: and(succeeded(), eq(dependencies.DetectChanges.outputs['DiffJob.pathFilter.deploySql'], 'true'))
    jobs:
      - job: CompileSql
        steps:
          - task: DotNetCoreCLI@2
            displayName: "Build SQL Project"
            inputs:
              command: "build"
              projects: "sql/EnterpriseDwh/EnterpriseDwh.sqlproj"
              arguments: "--configuration Release"
```

### Production Considerations
- Pin pipeline task major versions (`AzureCLI@2`, `Cache@2`) and never rely on unversioned third-party marketplace tasks without security review.
- Use `timeoutInMinutes` and `cancelTimeoutInMinutes` on long-running Terraform/SQL jobs so hung locks do not exhaust agent concurrency.
- Use **Self-Hosted Agents** (or Managed DevOps Pools) inside an Azure VNet when pipelines must reach private-endpoint SQL Servers, Key Vaults, or Storage Accounts.

### Common Failure Scenarios
1. **Using `${{ variables.myRuntimeVar }}` in a condition**: Always evaluates to empty string because `${{ }}` expands at compile time before the variable is set.
2. **Missing `isOutput=true`** in `##vso[task.setvariable]`, causing downstream jobs to receive blank values.
3. **Force-push or shallow fetch (`fetchDepth: 1`)** breaking `git diff HEAD~1` in path-detection steps.

### Troubleshooting
```yaml
# Enable diagnostic logging in YAML or Queue-Time variables:
variables:
  system.debug: true
```
- Download the **expanded YAML** from the Azure Pipelines run summary (`Download logs` → `azure-pipelines-expanded.yaml`) to verify exactly how `${{ }}` templates and conditions compiled.

### Interview Questions
- **Q**: Explain the difference between `${{ variables.x }}`, `$[ variables.x ]`, and `$(variables.x)` (or `$(x)`) in Azure Pipelines.  
  **A**: `${{ }}` is evaluated at YAML compile time (useful for template loops and `parameters`); `$[ ]` is evaluated at runtime before a job/stage starts (useful for `condition:` and `dependencies` outputs); `$( )` is macro-expanded right before each step executes on the agent.
- **Q**: Why does `git diff HEAD~1` sometimes fail on an Azure Pipelines checkout?  
  **A**: By default Azure Pipelines may use shallow clone (`fetchDepth: 1`), so `HEAD~1` does not exist locally unless `checkout: self` sets `fetchDepth: 0` or `2`.

### Official Documentation References
- [Azure Pipelines Expressions](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions)
- [Define Variables & Output Variables](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure DevOps Fundamentals](level_1_foundations.md#3-azure-devops-fundamentals), [YAML Basics](level_1_foundations.md#4-yaml-basics)
- **Related Topics**: [YAML Templates](#2-yaml-templates), [Multi-Stage Pipelines](#3-multi-stage-pipelines), [Module 01: Azure DevOps YAML Pipelines](../modules/01_azure_devops_yaml_pipelines/README.md)

---

## 2. YAML Templates

### Definition
YAML templates allow Azure Pipelines definitions—steps, jobs, stages, or variables—to be extracted into parameterized, reusable files (either in the same repository or a centralized governance repository) and composed via `template:` insertion or security-enforced `extends:` inheritance.

### Why It Matters
Without templates, an enterprise with 30 data domains duplicates identical DACPAC build, Terraform plan, and security scanning steps across 30 repositories—making compliance updates (like upgrading `SqlPackage` or adding Trivy scanning) slow and error-prone.

### Architecture
```mermaid
flowchart TD
    RepoApp["Domain Repo: azure-pipelines.yml"] -->|"extends / uses"| RepoGov["Central Templates Repo:<br/>pipeline-templates"]
    RepoGov --> TStage["stages/deploy-data-platform.yml"]
    TStage --> TJob["jobs/deploy-dacpac.yml"]
    TJob --> TStep["steps/sqlpackage-publish.yml"]
    TStage --> TVar["variables/env-config.yml"]
```

### Technical Mechanics
- **Insertion Templates (`- template:`)**: Plug reusable `steps:`, `jobs:`, `stages:`, or `variables:` into an existing pipeline.
- **Extends Templates (`extends:`)**: Inverts control—the central template owns the outer stage structure and compliance checks, while domain teams only pass validated `parameters` (`stepList`, `object`, `string`). Paired with Azure DevOps **Required Template Check** on Environments/Service Connections, this prevents teams from bypassing security gates.
- **Cross-Repository References**: Declare `resources: repositories:` with `ref: refs/tags/v1.4.0` to pin immutable template versions.

### Practical Implementation
```yaml
# File: templates/steps/terraform-validate.yml
parameters:
  - name: workingDirectory
    type: string
  - name: azureServiceConnection
    type: string

steps:
  - task: AzureCLI@2
    displayName: "Terraform fmt and validate"
    inputs:
      azureSubscription: "${{ parameters.azureServiceConnection }}"
      scriptType: "bash"
      scriptLocation: "inlineScript"
      workingDirectory: "${{ parameters.workingDirectory }}"
      inlineScript: |
        set -euo pipefail
        terraform fmt -check -recursive
        terraform init -backend=false
        terraform validate
```
```yaml
# Caller pipeline: azure-pipelines.yml
resources:
  repositories:
    - repository: templates
      type: git
      name: Platform-Core/azure-pipeline-templates
      ref: refs/tags/v2.1.0

stages:
  - stage: Validate
    jobs:
      - job: TerraformCheck
        steps:
          - template: templates/steps/terraform-validate.yml@templates
            parameters:
              workingDirectory: "infra/terraform"
              azureServiceConnection: "sc-azure-data-dev-wif"
```

### Production Considerations
- Version central template repositories using **semantic Git tags** (`v2.1.0`) rather than `refs/heads/main`, so a breaking template change does not silently break 40 downstream teams simultaneously.
- Enforce strict parameter types (`string`, `boolean`, `number`, `object`, `stepList`) and `values:` allowlists to block arbitrary parameter injection.

### Common Failure Scenarios
1. **Exceeding Azure Pipelines template expansion limits** (max 100 separate template files or 20 MB expanded YAML size) from deeply nested `${{ each }}` loops.
2. **Relative path resolution errors** when a template in repo A calls another template without `@self` or `@templates` suffix.
3. **Unpinned `ref: main`** breaking production deployments during an active release window.

### Troubleshooting
- Test template compilation without running agents using the Azure DevOps REST/CLI preview API:
```bash
az pipelines runs create --id <PIPELINE_ID> --dry-run
```
- Or inspect `Validate and save` in the Azure Pipelines web editor, which immediately surfaces parameter type mismatches and invalid template paths.

### Interview Questions
- **Q**: What is the security difference between `template:` inclusion and `extends:` templates in Azure Pipelines?  
  **A**: `template:` is optional helper inclusion that a pipeline author can omit or edit freely. `extends:` wraps the pipeline inside an authoritative template enforced by Environment/Service Connection **Required template** checks—guaranteeing mandatory security scans or approvals cannot be bypassed.

### Official Documentation References
- [Templates in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates)
- [Security Through Templates (`extends`)](https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates)

### Prerequisites and Related Topics
- **Prerequisites**: [Advanced Azure Pipelines](#1-advanced-azure-pipelines)
- **Related Topics**: [Reusable Pipeline Frameworks](level_3_senior_engineer.md#2-reusable-pipeline-frameworks), [Centralized Pipeline Governance](level_4_architect_lead.md#4-centralized-pipeline-governance)

---

## 3. Multi-Stage Pipelines

### Definition
A multi-stage Azure Pipeline models the end-to-end delivery lifecycle (`Build` → `DEV` → `TEST` → `UAT` → `PROD`) inside a single version-controlled YAML file using `stages:`, `deployment` jobs, Azure DevOps **Environments**, and automated or manual **Approvals and Checks**.

### Why It Matters
Multi-stage YAML replaces legacy Classic Release Pipelines with Git-tracked promotion logic, ensuring that every production release carries full commit lineage, immutable build artifacts, environment-level change approvals, and audit trails required in regulated banking and enterprise workloads.

### Architecture
```mermaid
flowchart TB
    CI["Stage 1: CI_Build<br/>Compile + Lint + Publish<br/>Artifact"] --> DEV["Stage 2: Deploy_DEV<br/>Auto Deploy"]
    DEV --> TEST["Stage 3: Deploy_TEST<br/>Integration Tests"]
    TEST -->|"Approval + Branch<br/>Check"| UAT["Stage 4: Deploy_UAT<br/>Business Sign-Off"]
    UAT -->|"CAB / Peer Approval<br/>+ Business Hours"| PROD["Stage 5: Deploy_PROD<br/>Production + Smoke<br/>Verify"]
```

### Technical Mechanics
- **`deployment` Jobs**: Unlike regular `job:` blocks, `deployment:` jobs bind to an `environment:` (e.g., `enterprise-data-prod`), automatically download pipeline artifacts unless `download: none` is set, and record deployment history against commits/work items.
- **Deployment Strategies**:
  - `runOnce`: Standard atomic execution (`preDeploy`, `deploy`, `routeTraffic`, `postRouteTraffic`, `on: failure`/`success`).
  - `rolling`: Updates VMs/pods in `maxParallel` batches.
  - `canary`: Deploys to a percentage increment (`increments: [10, 50]`) before full rollout.
- **Environment Checks**: Branch control (`refs/heads/main`), Approvals (separate reviewer from pipeline triggerer), Exclusive Lock (prevents concurrent PROD runs), Business Hours, and Invoke Azure Function/REST API gates.

### Practical Implementation
```yaml
stages:
  - stage: CI_Build
    displayName: "CI: Build & Publish Artifact"
    jobs:
      - job: Package
        steps:
          - publish: "$(Build.ArtifactStagingDirectory)"
            artifact: "drop"

  - stage: Deploy_DEV
    dependsOn: CI_Build
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: DeployDev
        environment: "data-platform-dev"
        strategy:
          runOnce:
            deploy:
              steps:
                - bash: echo "Deploying $(Pipeline.Workspace)/drop to DEV"
                  displayName: "Deploy DEV payload"

  - stage: Deploy_PROD
    dependsOn: Deploy_DEV
    condition: succeeded()
    jobs:
      - deployment: DeployProd
        environment: "data-platform-prod" # Enforces manual approval + branch check in Azure DevOps UI
        strategy:
          runOnce:
            deploy:
              steps:
                - bash: echo "Deploying immutable artifact to PROD"
                  displayName: "Deploy PROD payload"
            on:
              failure:
                steps:
                  - bash: echo "##vso[task.logissue type=error]PROD deployment failed; trigger incident runbook"
```

### Production Considerations
- Enable **Exclusive Lock** (`Lock behavior: Sequential` or `Run latest`) on `data-platform-prod` environments so two simultaneous merges to `main` never race on Terraform state or `SqlPackage` schema changes.
- Enforce **Approvers cannot approve their own changes** on UAT and PROD environments for segregation-of-duties (SoD) compliance.

### Common Failure Scenarios
1. **Stuck queued stage** because an Environment Check (Branch Control) fails silently if a release was triggered from a feature branch rather than `main`.
2. **Artifact overwritten or missing** when `PublishPipelineArtifact@1` is omitted or uses a dynamic name not matched by `DownloadPipelineArtifact@2`.

### Troubleshooting
- Inspect the **Checks** tab on the failed stage in the Azure DevOps Run view to see exact check evaluation payloads (e.g., `Branch control: refs/heads/feat/x is not in allowed branches refs/heads/main`).

### Interview Questions
- **Q**: What capabilities does a `deployment` job provide that a standard `job` does not?  
  **A**: Integration with Azure DevOps Environments (audit history, linked work items/commits), built-in `runOnce`/`rolling`/`canary` lifecycle hooks (`on: failure`/`on: success`), automatic artifact download, and server-side Approvals & Checks enforcement before agent allocation.

### Official Documentation References
- [Deployment Jobs in Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs)
- [Define Approvals and Checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals)

### Prerequisites and Related Topics
- **Prerequisites**: [CI/CD Principles](level_1_foundations.md#5-cicd-principles), [YAML Templates](#2-yaml-templates)
- **Related Topics**: [Deployment Governance](level_3_senior_engineer.md#3-deployment-governance), [Module 07: Release Management and Production Ops](../modules/07_release_management_and_production_ops/README.md)

---

## 4. DACPAC Deployment

### Definition
A **DACPAC** (Data-tier Application Package, `.dacpac`) is a single compiled ZIP/XML archive generated from a SQL Server Database Project (`.sqlproj`) that encapsulates the complete desired relational schema model (tables, views, indexes, stored procedures, schemas, security objects) plus optional Pre-Deployment and Post-Deployment SQL scripts.

### Why It Matters
In enterprise SQL Server and Azure SQL Data Warehouses, DACPAC ensures deterministic schema parity across DEV, TEST, UAT, and PROD while automatically detecting out-of-band manual database changes (drift) and preventing unsafe drops when configured correctly.

### Architecture
```mermaid
flowchart TB
    SqlProj[".sqlproj Source in Git<br/>Tables, Procs, Pre/Post<br/>Scripts"] -->|"dotnet build /<br/>MSBuild"| Dacpac["Immutable .dacpac<br/>Artifact"]
    Dacpac -->|"SqlPackage<br/>/Action:DeployReport"| Report["XML Drift & Impact<br/>Report"]
    Dacpac -->|"SqlPackage<br/>/Action:Script"| Script["Reviewable T-SQL<br/>Migration Script"]
    Dacpac -->|"SqlPackage<br/>/Action:Publish"| TargetDB["Azure SQL / SQL Server<br/>Pre → Schema Diff → Post"]
```

### Technical Mechanics
- **Compilation**: SDK-style `Microsoft.Build.Sql` `.sqlproj` compiles on Linux (`ubuntu-latest`) via `dotnet build` without requiring Visual Studio or Windows! Legacy SSDT `.sqlproj` requires MSBuild on `windows-latest`.
- **Execution Order during Publish**:
  1. DACPAC unpacks `model.xml` and compares it against the live target database's catalog metadata.
  2. **Pre-Deployment Script** runs *before* generated DDL (useful for staging data before column refactoring; not parsed into the model).
  3. **Generated Schema Diff DDL** executes `CREATE`/`ALTER`/`DROP` statements.
  4. **Post-Deployment Script** runs *after* DDL completes (ideal for idempotent `MERGE` reference/seed data).
- **Critical Non-Reversibility**: DACPAC deployments are **NOT automatically reversible**. Rolling back to an older `.dacpac` after a `DROP COLUMN` or `DROP TABLE` cannot restore deleted data, and running an older `.dacpac` with `DropObjectsNotInSource=False` leaves newly added objects behind, while `DropObjectsNotInSource=True` may fail or destroy live tables.

### Practical Implementation
```xml
<!-- Minimal SDK-style Microsoft.Build.Sql .sqlproj (compiles cross-platform on ubuntu-latest) -->
<Project Sdk="Microsoft.Build.Sql/0.2.0-preview">
  <PropertyGroup>
    <Name>EnterpriseBankingDwh</Name>
    <DSP>Microsoft.Data.Tools.Schema.Sql.SqlAzureV12DatabaseSchemaProvider</DSP>
    <ModelCollation>1033, CI</ModelCollation>
  </PropertyGroup>
  <ItemGroup>
    <PreDeploy Include="Scripts\Script.PreDeployment.sql" />
    <PostDeploy Include="Scripts\Script.PostDeployment.sql" />
  </ItemGroup>
</Project>
```
```yaml
# Azure Pipelines DACPAC Build on Ubuntu + Deploy via SqlAzureDacpacDeployment@1 (Windows) or AzureCLI@2 (SqlPackage Linux)
- task: DotNetCoreCLI@2
  displayName: "Build SDK-style SQL Project"
  inputs:
    command: "build"
    projects: "sql/EnterpriseBankingDwh/EnterpriseBankingDwh.sqlproj"
    arguments: "-c Release -o $(Build.ArtifactStagingDirectory)/dacpac"
```

### Production Considerations
- **Always use Expand-and-Contract** for destructive schema changes (add nullable column → backfill → switch readers/writers → drop legacy column in a subsequent release) rather than relying on rollback.
- **Database Backup / Point-in-Time Restore (PITR)**: Take an explicit pre-deployment backup or verify Azure SQL PITR retention before any high-risk PROD schema release.
- Never place environment-specific passwords or hardcoded server names inside `.sqlproj`; use `SQLCMD` variables (`$(LinkedServerName)`, `$(EnvCode)`) injected at deploy time.

### Common Failure Scenarios
1. **Unresolved SQL71561 reference errors** when cross-database or `master`/`msdb` objects are referenced without adding database reference `.dacpac`s.
2. **Table rebuild blocking/timeout** when changing column nullability or inserting a column in the middle of a multi-billion-row table.
3. **Accidental object deletion** if `DropObjectsNotInSource=True` drops tables created dynamically by ETL tools (e.g., staging tables or Azure Data Factory auto-created tables).

### Troubleshooting
- Always inspect generated DDL before production execution by generating a script first:
```bash
sqlpackage /Action:Script \
  /SourceFile:EnterpriseBankingDwh.dacpac \
  /Profile:PublishProfiles/prod.publish.xml \
  /OutputPath:deploy_preview.sql
```
- Check `deploy_preview.sql` for `sp_rename`, `DROP TABLE`, or temp-table data motion (`tmp_ms_xx_`) before approving PROD.

### Interview Questions
- **Q**: Why are DACPAC deployments not automatically reversible, and how should teams handle a broken production schema deployment?  
  **A**: `SqlPackage` computes a forward diff from target state to `.dacpac` model; it has no built-in "undo" log for dropped columns, truncated data, or widened/narrowed types. Safe recovery relies on forward-fix patches, **expand-and-contract** deployments that keep old schemas compatible during rollout, or Azure SQL PITR / backup restore for catastrophic data loss.
- **Q**: What is the difference between `PreDeployment` and `PostDeployment` scripts in `.sqlproj`?  
  **A**: Only one of each is allowed per project (`Build Action = PreDeploy / PostDeploy`), they are excluded from schema model validation, and they run immediately before and after the generated DDL diff respectively.

### Official Documentation References
- [SQL Database Projects Overview (Microsoft.Build.Sql)](https://learn.microsoft.com/en-us/sql/tools/sql-database-projects/sql-database-projects)
- [Data-tier Applications (DAC) Overview](https://learn.microsoft.com/en-us/sql/relational-databases/data-tier-applications/data-tier-applications)

### Prerequisites and Related Topics
- **Prerequisites**: [SQL Deployment Fundamentals](level_1_foundations.md#7-sql-deployment-fundamentals)
- **Related Topics**: [SqlPackage](#5-sqlpackage), [Advanced Database Deployment Strategies](level_3_senior_engineer.md#4-advanced-database-deployment-strategies), [Module 02: SQL Server Database DevOps](../modules/02_sql_server_database_devops/README.md)

---

## 5. SqlPackage

### Definition
`SqlPackage` is Microsoft's cross-platform command-line utility (available on Windows, Linux, and macOS via `dotnet tool` or Azure DevOps hosted agents) that automates DACPAC/BACPAC operations including schema comparison (`Script`, `DeployReport`, `DriftReport`), publishing (`Publish`), extraction (`Extract`), and logical data export/import (`Export`/`Import`).

### Why It Matters
`SqlPackage` is the execution engine behind Azure SQL / SQL Server CI/CD. Mastering its Publish Profile flags, timeout controls, Microsoft Entra authentication modes, and pre-deployment reporting prevents catastrophic silent drops and production table locks.

### Architecture
```mermaid
flowchart TD
    Cmd["SqlPackage CLI"] --> Action{"Select /Action"}
    Action -->|"/Action:DeployReport"| XML["XML Impact Summary<br/>Alerts on DataLoss /<br/>Drops"]
    Action -->|"/Action:Script"| SQL["Idempotent T-SQL DDL<br/>Human / DBA Review"]
    Action -->|"/Action:Publish"| Live["Direct Target Execution<br/>+ Drift Check"]
    Action -->|"/Action:DriftReport"| Drift["Detect Manual PROD Edits"]
```

### Technical Mechanics
- **Core Actions**:
  - `Publish`: Compares `.dacpac` to target DB and executes DDL + Pre/Post scripts.
  - `Script`: Produces the exact T-SQL script without modifying the database.
  - `DeployReport`: Generates an XML report listing every `Create`, `Alter`, `Drop`, and `Warning`.
  - `DriftReport`: Compares target database against the registered DACPAC version in `msdb.dbo.sysdac_instances` (when `RegisterDataTierApplication=True`).
- **Critical Publish Flags**:
  - `/p:BlockOnPossibleDataLoss=True` (MANDATORY in PROD).
  - `/p:DropObjectsNotInSource=False` (or `True` with `/p:DoNotDropObjectTypes=Users;RoleMembership;Logins` so AD/Entra DB users provisioned outside `.sqlproj` are never dropped).
  - `/p:CommandTimeout=300` (prevents 30s default timeout on large index builds).
  - `/p:IncludeCompositeObjects=True` when referencing composite `.dacpac` dependencies.

### Practical Implementation
```xml
<!-- PublishProfiles/prod.publish.xml -->
<?xml version="1.0" encoding="utf-8"?>
<Project ToolsVersion="Current" xmlns="http://schemas.microsoft.com/developer/msbuild/2003">
  <PropertyGroup>
    <IncludeCompositeObjects>True</IncludeCompositeObjects>
    <TargetDatabaseName>EnterpriseBankingDwh</TargetDatabaseName>
    <DeployScriptFileName>EnterpriseBankingDwh.sql</DeployScriptFileName>
    <BlockOnPossibleDataLoss>True</BlockOnPossibleDataLoss>
    <DropObjectsNotInSource>True</DropObjectsNotInSource>
    <DoNotDropObjectTypes>Users;RoleMembership;Logins;Permissions;Credentials</DoNotDropObjectTypes>
    <ExcludeObjectTypes>Users;RoleMembership;Logins</ExcludeObjectTypes>
    <CommandTimeout>300</CommandTimeout>
    <GenerateSmartDefaults>True</GenerateSmartDefaults>
  </PropertyGroup>
</Project>
```
```bash
# Executing SqlPackage on Linux agent using Microsoft Entra Access Token (Passwordless!)
ACCESS_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)

sqlpackage /Action:Publish \
  /SourceFile:"$(Pipeline.Workspace)/dacpac/EnterpriseBankingDwh.dacpac" \
  /Profile:"sql/EnterpriseBankingDwh/PublishProfiles/prod.publish.xml" \
  /TargetServerName:"sql-banking-prod-weu.database.windows.net" \
  /TargetDatabaseName:"EnterpriseBankingDwh" \
  /AccessToken:"${ACCESS_TOKEN}" \
  /Variables:EnvironmentName="PROD"
```

### Production Considerations
- Prefer `/AccessToken` (from Entra ID Workload Identity Federation / Managed Identity) over SQL username/password connection strings.
- Always set `DoNotDropObjectTypes` and `ExcludeObjectTypes` for `Users`, `Logins`, `RoleMembership`, and `Permissions` if DB access is managed via Terraform/Entra groups rather than `.sqlproj`.
- Run `/Action:DeployReport` in the PR or pre-PROD stage and fail the pipeline if `<Alert Name="DataLoss">` appears when `BlockOnPossibleDataLoss` is audited.

### Common Failure Scenarios
1. **Deployment fails with `Rows were detected. The schema update is terminating because data loss might occur`** due to dropping a populated column with `BlockOnPossibleDataLoss=True`.
2. **Pipeline drops all Entra ID database users** because `DropObjectsNotInSource=True` ran without `ExcludeObjectTypes=Users;RoleMembership`.
3. **Default `CommandTimeout=30` exceeded** when adding a clustered index or `NOT NULL` constraint on a large table.

### Troubleshooting
```bash
# Check installed SqlPackage version and inspect deployment diagnostics
sqlpackage /Version
sqlpackage /Action:DeployReport \
  /SourceFile:EnterpriseBankingDwh.dacpac \
  /TargetConnectionString:"Server=tcp:sql-dev.database.windows.net,1433;Database=EnterpriseBankingDwh;Authentication=Active Directory Default;" \
  /OutputPath:DeployReport.xml
cat DeployReport.xml
```

### Interview Questions
- **Q**: How do you prevent `SqlPackage` from deleting environment-specific Entra ID database users and role memberships during a deployment?  
  **A**: Set `/p:ExcludeObjectTypes=Users;RoleMembership;Logins` and `/p:DoNotDropObjectTypes=Users;RoleMembership;Logins` in the `.publish.xml` profile or CLI arguments, while managing environment RBAC through idempotent post-deploy scripts or Terraform.

### Official Documentation References
- [SqlPackage CLI Reference](https://learn.microsoft.com/en-us/sql/tools/sqlpackage/sqlpackage)
- [SqlPackage Publish Parameters](https://learn.microsoft.com/en-us/sql/tools/sqlpackage/sqlpackage-publish)

### Prerequisites and Related Topics
- **Prerequisites**: [DACPAC Deployment](#4-dacpac-deployment)
- **Related Topics**: [Advanced Database Deployment Strategies](level_3_senior_engineer.md#4-advanced-database-deployment-strategies), [Module 02: SQL Server Database DevOps](../modules/02_sql_server_database_devops/README.md)

---

## 6. ADF CI/CD

### Definition
Azure Data Factory (ADF) CI/CD automates the validation, ARM template generation, trigger lifecycle management, and promotion of ADF artifacts (pipelines, datasets, linked services, data flows, triggers, integration runtimes) from a Git-integrated DEV Data Factory to non-Git TEST, UAT, and PROD Data Factories.

### Why It Matters
In Microsoft's recommended ADF model, **only the DEV Data Factory is connected to Git**; TEST, UAT, and PROD factories exist in "Live Mode" and receive deployments strictly via CI/CD ARM templates. Deploying directly without stopping active triggers fails with `TriggerCannotBeUpdatedWhileEnabled`, and failing to restart them leaves scheduled banking/ETL loads silently paused!

### Architecture
```mermaid
flowchart TB
    DevUI["DEV ADF Studio<br/>(Git Integrated)"] -->|"PR to main"| CI["CI: @microsoft/<br/>azure-data-factory-utilities<br/>validate & export<br/>ARMTemplateForFactory.json"]
    CI -->|"Immutable Artifact"| Stop["CD: Stop Active Triggers<br/>(Stop-AzDataFactoryV2Trigger)"]
    Stop --> Deploy["CD: Deploy ARM Template<br/>+ env.parameters.json"]
    Deploy --> Clean["CD: Delete Orphaned<br/>Resources<br/>+ Start Configured<br/>Triggers"]
```

### Technical Mechanics
- **Automated CI Export vs Manual `adf_publish`**:
  - *Legacy flow*: Engineers manually click **Publish** in ADF Studio to update the `adf_publish` branch.
  - *Modern Enterprise flow (`npm run build`)*: CI checks out `main` (the collaboration branch) and runs `@microsoft/azure-data-factory-utilities` (`ADFUtilities validate` + `export`) to generate `ARMTemplateForFactory.json` and `ARMTemplateParametersForFactory.json` deterministically without manual UI Publish clicks.
- **`arm-template-parameters-definition.json`**: Controls which JSON properties inside linked services, datasets, and triggers are parameterized (e.g., Key Vault base URLs, Storage Account DFS URLs, SQL Server FQDNs, Self-Hosted IR names).
- **Pre/Post Deployment Script (`PrePostDeploymentScript.ps1`)**:
  1. Stops triggers that changed or all active triggers before ARM deployment.
  2. Deletes resources removed from Git that Incremental ARM deployment would otherwise leave behind as orphans.
  3. Restarts only triggers marked `runtimeState: Started` in the target environment.

### Practical Implementation
```json
// arm-template-parameters-definition.json (excerpt for Key Vault + ADLS Gen2 + Triggers)
{
  "Microsoft.DataFactory/factories/linkedServices": {
    "*": {
      "properties": {
        "typeProperties": {
          "baseUrl": "=",
          "url": "=",
          "connectionString": "=",
          "serviceEndpoint": "="
        }
      }
    }
  },
  "Microsoft.DataFactory/factories/triggers": {
    "*": {
      "properties": {
        "runtimeState": "="
      }
    }
  }
}
```
```powershell
# Verified Pre/Post Trigger Stop-Start Pattern (Az.DataFactory)
param(
    [Parameter(Mandatory)] [string]$ResourceGroupName,
    [Parameter(Mandatory)] [string]$DataFactoryName,
    [Parameter(Mandatory)] [ValidateSet("Stop", "Start")] [string]$Action
)
$ErrorActionPreference = "Stop"

$triggers = Get-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName
foreach ($t in $triggers) {
    if ($Action -eq "Stop" -and $t.RuntimeState -eq "Started") {
        Write-Host "Stopping trigger: $($t.Name)"
        Stop-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName -Name $t.Name -Force
    }
    elseif ($Action -eq "Start" -and $t.RuntimeState -ne "Started") {
        Write-Host "Starting trigger: $($t.Name)"
        Start-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName -Name $t.Name -Force
    }
}
```

### Production Considerations
- Use **Azure Key Vault Linked Services** for all SQL/API/SFTP secrets so `ARMTemplateParametersForFactory.json` only stores Key Vault secret *names* and Key Vault *URLs*, never secret values.
- Use **Self-Hosted Integration Runtime (SHIR) Shared Linked Model** or consistent IR names across environments (`shir-enterprise-core`) to avoid broken IR references in UAT/PROD.
- Never deploy ADF in `Complete` ARM mode on a shared Resource Group—that would delete non-ADF resources! Always use `Incremental` mode + Microsoft's ADF cleanup script for deleted ADF pipelines/triggers.

### Common Failure Scenarios
1. **Deployment fails with `Cannot update an enabled trigger`**: Trigger was running in PROD and pre-deployment stop script did not execute or targeted the wrong factory name.
2. **Orphaned pipelines remain in PROD** after a developer deleted/renamed them in Git because ARM `Incremental` deployment does not delete removed sub-resources.
3. **ARM template exceeds 4 MB limit** (or 256 parameters limit) in massive monolith factories; mitigated by linked nested templates (`ArmTemplate_0.json`, `ArmTemplate_master.json`) generated automatically by `ADFUtilities`.

### Troubleshooting
- Run `npm run validate` locally or in PR CI using `@microsoft/azure-data-factory-utilities` to catch broken dataset/pipeline references before merge.
- Verify trigger state after deployment:
```powershell
Get-AzDataFactoryV2Trigger -ResourceGroupName "rg-data-prod-weu" -DataFactoryName "adf-banking-prod-weu" |
  Select-Object Name, RuntimeState
```

### Interview Questions
- **Q**: Why should TEST, UAT, and PROD Azure Data Factories NOT be connected directly to Git?  
  **A**: Connecting multiple factories to Git risks developers accidentally editing UAT/PROD in Live/Git mode and breaks deterministic artifact promotion. Keeping Git on DEV only and deploying compiled ARM templates + environment parameters to TEST/UAT/PROD guarantees immutable releases and proper approval gates.
- **Q**: How does ADF CI/CD clean up deleted pipelines or triggers if ARM `Incremental` mode doesn't delete them?  
  **A**: A post-deployment PowerShell step diffs live factory resources (`Get-AzDataFactoryV2Pipeline`, `Dataset`, `Trigger`) against the deployed `ARMTemplateForFactory.json` resource list and removes orphaned objects in reverse dependency order.

### Official Documentation References
- [Continuous Integration and Delivery in Azure Data Factory](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery)
- [Automated Publishing with Azure Data Factory Utilities](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery-improvements)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals), [Multi-Stage Pipelines](#3-multi-stage-pipelines)
- **Related Topics**: [Azure CLI and PowerShell](#9-azure-cli-and-powershell), [Module 03: Azure Data Factory CI/CD](../modules/03_azure_data_factory_cicd/README.md)

---

## 7. Logic Apps Deployment

### Definition
Azure Logic Apps CI/CD packages and deploys serverless workflow integrations across two distinct hosting models: **Logic Apps Consumption** (multi-tenant, billed per action, deployed via ARM/Bicep JSON templates) and **Logic Apps Standard** (single-tenant Azure Functions runtime, multi-workflow `workflow.json`, `connections.json`, `host.json`, deployed as an application ZIP package separately from its hosting infrastructure).

### Why It Matters
Enterprise data platforms rely heavily on Logic Apps for pipeline alert dispatching (Teams/Slack/PagerDuty), SFTP/email ingestion triggers, ServiceNow ticket creation, and approval webhooks. Mixing up Consumption ARM deployment mechanics with Standard App Service ZIP deployment causes broken API connections and wiped workflow triggers.

### Architecture
```mermaid
flowchart TB
    subgraph Consumption["Logic Apps Consumption<br/>(Multi-Tenant)"]
        ARM["ARM / Bicep Template<br/>Workflow + API<br/>Connections"] -->|"AzureResourceManagerTemplateDeployment@3"| ConsApp["Workflow Resource"]
    end
    subgraph Standard["Logic Apps Standard<br/>(Single-Tenant)"]
        Infra["Terraform / Bicep<br/>App Service Plan +<br/>Storage + Logic App"] --> Zip["CI: Zip workflows +<br/>connections.json +<br/>host.json"]
        Zip -->|"AzureFunctionApp@2<br/>/ az logicapp<br/>deploy"| StdApp["Logic App Standard<br/>Runtime"]
    end
    Consumption ~~~ Standard
```

### Technical Mechanics
- **Consumption Model**: Single workflow per Azure resource (`Microsoft.Logic/workflows`). Managed API connectors (`Microsoft.Web/connections`) must be provisioned and authorized (OAuth consent or Managed Identity) alongside or prior to the workflow.
- **Standard Model**:
  - Hosts multiple stateful and stateless workflows inside one `Microsoft.Web/sites` (`kind: functionapp,workflowapp`) resource backed by an Azure Storage Account (`AzureWebJobsStorage`).
  - **`connections.json`**: Defines Managed API connections (using Managed Identity + `connectionRuntimeUrl` + `authentication`) and built-in connector configurations.
  - **`parameters.json`**: Externalizes environment-specific endpoints/thresholds referenced via `@parameters('AlertWebhookUrl')` or App Settings (`@appsetting('KeyVaultUri')`).
  - **`host.json`**: Configures runtime extensions, concurrency, and retry policies.

### Practical Implementation
```json
// Logic Apps Standard: connections.json (using Managed Identity for Azure Blob / Key Vault)
{
  "managedApiConnections": {
    "azureblob": {
      "api": {
        "id": "/subscriptions/@appsetting('WORKFLOWS_SUBSCRIPTION_ID')/providers/Microsoft.Web/locations/@appsetting('WORKFLOWS_LOCATION_NAME')/managedApis/azureblob"
      },
      "connection": {
        "id": "/subscriptions/@appsetting('WORKFLOWS_SUBSCRIPTION_ID')/resourceGroups/@appsetting('WORKFLOWS_RESOURCE_GROUP_NAME')/providers/Microsoft.Web/connections/azureblob-mi"
      },
      "connectionRuntimeUrl": "@appsetting('BLOB_CONNECTION_RUNTIME_URL')",
      "authentication": {
        "type": "ManagedServiceIdentity"
      }
    }
  }
}
```
```yaml
# Azure Pipelines ZIP deployment for Logic Apps Standard
- task: ArchiveFiles@2
  displayName: "Package Logic App Standard artifact"
  inputs:
    rootFolderOrFile: "$(System.DefaultWorkingDirectory)/logicapps/standard"
    includeRootFolder: false
    archiveType: "zip"
    archiveFile: "$(Build.ArtifactStagingDirectory)/logicapp-standard.zip"

- task: AzureFunctionApp@2
  displayName: "Deploy Logic App Standard workflows"
  inputs:
    connectedServiceNameARM: "sc-azure-data-prod-wif"
    appType: "functionApp"
    appName: "logic-alerts-prod-weu"
    package: "$(Pipeline.Workspace)/drop/logicapp-standard.zip"
    deploymentMethod: "zipDeploy"
```

### Production Considerations
- Prefer **Logic Apps Standard** for enterprise banking/VNet-isolated data platforms because it supports VNet integration, private endpoints, local VS Code debugging, and Managed Identity authentication without interactive OAuth user consent.
- Separate **infrastructure deployment** (Terraform provisions `azurerm_logic_app_standard` + `azurerm_storage_account` + App Settings) from **workflow code deployment** (ZIP deploy of `workflows/`, `connections.json`, `host.json`).
- Configure `WEBSITE_CONTENTSHARE` and `AzureWebJobsStorage` carefully—wiping the storage account deletes stateful workflow run history and trigger state.

### Common Failure Scenarios
1. **`connections.json` contains hardcoded DEV `connectionRuntimeUrl`** deployed to PROD, causing `401 Unauthorized` or cross-environment calls. Always tokenize with `@appsetting('...')`.
2. **API Connection OAuth token expires** in Consumption Logic Apps when created with a personal user account instead of a Service Principal / Managed Identity.
3. **Zip package wraps parent folder** (`standard/host.json` instead of `host.json` at zip root), resulting in zero workflows detected after deployment.

### Troubleshooting
```bash
# Verify Logic App Standard App Settings and deployed workflows via Azure CLI
az logicapp config appsettings list \
  --name logic-alerts-prod-weu \
  --resource-group rg-data-prod-weu \
  --output table

# Check workflow runtime status via Kudu / REST or Azure CLI
az resource show \
  --resource-group rg-data-prod-weu \
  --name logic-alerts-prod-weu \
  --resource-type "Microsoft.Web/sites" \
  --query "{state:properties.state, defaultHostName:properties.defaultHostName}"
```

### Interview Questions
- **Q**: How does Logic Apps Standard deployment differ structurally from Logic Apps Consumption deployment?  
  **A**: Consumption defines one workflow per ARM resource and deploys JSON definitions directly via ARM/Bicep; Standard runs on the single-tenant Azure Functions host, groups multiple workflows with `host.json`/`connections.json`/`parameters.json`, separates IaC provisioning from application ZIP deployment, and supports VNet isolation natively.

### Official Documentation References
- [Set Up DevOps Deployment for Logic Apps Standard](https://learn.microsoft.com/en-us/azure/logic-apps/set-up-devops-deployment-single-tenant-azure-logic-apps)
- [Automate Deployment for Logic Apps Consumption](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-deploy-azure-resource-manager-templates)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals), [Multi-Stage Pipelines](#3-multi-stage-pipelines)
- **Related Topics**: [Environment Configuration](#10-environment-configuration), [Module 04: Azure Logic Apps CI/CD](../modules/04_azure_logic_apps_cicd/README.md)

---

## 8. Terraform Fundamentals

### Definition
Terraform (by HashiCorp) is a declarative Infrastructure-as-Code (IaC) tool that uses HashiCorp Configuration Language (HCL) and the `azurerm` provider to model, plan, provision, and update Azure cloud resources while tracking live infrastructure mappings in a state file (`.tfstate`).

### Why It Matters
Manual Azure Portal clicks ("ClickOps") create undocumented configuration drift, inconsistent RBAC roles, and irreproducible disaster recovery setups. Terraform gives data platform teams a repeatable `plan` → `review` → `apply` workflow across DEV, TEST, UAT, and PROD.

### Architecture
```mermaid
flowchart TB
    HCL["HCL Files (.tf)<br/>Desired Azure State"] --> Init["terraform init<br/>Download azurerm +<br/>Connect Backend"]
    Init --> Plan["terraform plan<br/>-out=tfplan<br/>Diff HCL vs Remote State<br/>+ Live Azure"]
    Plan -->|"Manual Approval Gate"| Apply["terraform apply tfplan<br/>Mutate Azure ARM APIs"]
    Apply --> State["Remote State (.tfstate)<br/>Azure Storage Blob +<br/>Lease Lock"]
```

### Technical Mechanics
- **Core Workflow**:
  1. `terraform fmt -check` & `terraform validate`: Static syntax and type checking.
  2. `terraform init`: Initializes provider plugins (`hashicorp/azurerm ~> 4.0`) and remote backend (`azurerm` Blob Storage).
  3. `terraform plan -out=tfplan`: Refreshes current Azure state, computes dependency DAG, and writes a binary execution plan showing `+` create, `~` update in-place, and `-/+` destroy-and-recreate.
  4. `terraform apply tfplan`: Executes exact planned mutations without re-evaluating drift outside the saved plan.
- **State File Anatomy**: Records resource IDs, attributes, and dependencies (`azurerm_storage_account.datalake.id`). Never commit `.tfstate` to Git!

### Practical Implementation
```hcl
# Verified AzureRM v4 Terraform configuration (versions.tf + main.tf)
terraform {
  required_version = ">= 1.9.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
  backend "azurerm" {} # Configured dynamically per environment via backend.hcl
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy = false
    }
  }
  use_oidc = true
}

variable "environment" {
  type        = string
  description = "Deployment environment (dev, test, uat, prod)"
  validation {
    condition     = contains(["dev", "test", "uat", "prod"], var.environment)
    error_message = "Environment must be dev, test, uat, or prod."
  }
}

resource "azurerm_resource_group" "data_platform" {
  name     = "rg-banking-data-${var.environment}-weu"
  location = "westeurope"
  tags = {
    Environment = upper(var.environment)
    ManagedBy   = "Terraform"
  }
}
```

### Production Considerations
- Always save the plan (`terraform plan -out=tfplan`), inspect destructive replacements (`-/+` on SQL Databases or Storage Accounts!), and apply the exact saved `tfplan` after approval—never run un-planned `terraform apply -auto-approve` in PROD.
- Enable `prevent_destroy = true` lifecycle blocks on stateful production databases and ADLS Gen2 accounts.

### Common Failure Scenarios
1. **Accidental `-/+` resource replacement** caused by renaming a resource group, changing storage account kind, or altering an immutable property without realizing Terraform plans a destroy-and-recreate.
2. **State lock stuck (`Error acquiring the state lock`)** after a canceled pipeline left an active Azure Blob lease.
3. **Sensitive outputs/secrets leaked into `.tfstate`** (e.g., `azurerm_storage_account` access keys); restrict RBAC on the Terraform state storage account strictly to deployment identities.

### Troubleshooting
```bash
# Inspect state resources without modifying infrastructure
terraform state list
terraform state show azurerm_resource_group.data_platform

# Safely break a confirmed orphaned Blob lease lock (only after verifying no pipeline is running!)
terraform force-unlock <LOCK_ID>
```

### Interview Questions
- **Q**: Why must `terraform apply` in CI/CD execute a saved `-out=tfplan` file rather than running `terraform apply -auto-approve`?  
  **A**: Saving `tfplan` guarantees the exact create/update/destroy actions reviewed and approved at the UAT/PROD gate are executed atomically—preventing new commits or out-of-band drift between approval and execution from triggering unintended deletions.

### Official Documentation References
- [Terraform on Azure Documentation](https://learn.microsoft.com/en-us/azure/developer/terraform/overview)
- [HashiCorp AzureRM Provider Docs](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)

### Prerequisites and Related Topics
- **Prerequisites**: [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals)
- **Related Topics**: [Terraform Modules and Remote State](level_3_senior_engineer.md#5-terraform-modules-and-remote-state), [Module 05: Terraform Azure IaC](../modules/05_terraform_azure_iac/README.md)

---

## 9. Azure CLI and PowerShell

### Definition
**Azure CLI (`az`)** and **Azure PowerShell (`Az` module on `pwsh`)** are Microsoft's primary command-line automation interfaces for querying ARM resources, orchestrating imperative operational tasks (ADF trigger management, Key Vault access tokens, smoke tests), and automating Azure DevOps pipelines via `AzureCLI@2` and `AzurePowerShell@5`.

### Why It Matters
While Terraform and Bicep handle declarative infrastructure, real-world pipelines still depend on imperative scripting for pre/post-deployment verification, ADF trigger stop/start, SqlPackage token acquisition, and post-release smoke tests.

### Architecture
```mermaid
flowchart TB
    Task["Pipeline Task<br/>AzureCLI@2 /<br/>AzurePowerShell@5"] -->|"WIF / OIDC Token"| Auth["Microsoft Entra ID<br/>Service Connection"]
    Auth -->|"ARM / Data Plane REST"| Az["az CLI (Bash/JMESPath)<br/>or Az PowerShell (pwsh<br/>Objects)"]
    Az --> Output["Structured Output<br/>##vso[task.setvariable]<br/>/ Smoke Assertions"]
```

### Technical Mechanics
- **Azure CLI (`az`)**: Ideal in Bash steps; uses `--query` (JMESPath) and `--output tsv` / `json` for clean variable extraction without fragile `grep`/`awk`.
- **Azure PowerShell (`Az`)**: Cross-platform via `pwsh` (`azurePowerShellVersion: LatestVersion`); passes strongly typed .NET objects across pipeline cmdlets and provides deep modules like `Az.DataFactory`, `Az.Sql`, and `Az.OperationalInsights`.
- **Auth Context**: Inside `AzureCLI@2` or `AzurePowerShell@5`, the Azure DevOps Service Connection injects short-lived credentials automatically (`addSpnToEnvironment: true` exposes `servicePrincipalId` and `idToken` for OIDC tools like Terraform).

### Practical Implementation
```yaml
# AzureCLI@2 with JMESPath query and fail-fast error handling
- task: AzureCLI@2
  displayName: "Verify ADLS Gen2 and Key Vault post-deploy health"
  inputs:
    azureSubscription: "sc-azure-data-prod-wif"
    scriptType: "bash"
    scriptLocation: "inlineScript"
    inlineScript: |
      set -euo pipefail
      KV_URI=$(az keyvault show \
        --name "kv-banking-prod-weu" \
        --resource-group "rg-data-prod-weu" \
        --query "properties.vaultUri" -o tsv)
      test -n "${KV_URI}"
      echo "Verified Key Vault endpoint: ${KV_URI}"
```
```powershell
# PowerShell Core smoke test with strict error action
$ErrorActionPreference = "Stop"
$factory = Get-AzDataFactoryV2 -ResourceGroupName "rg-data-prod-weu" -Name "adf-banking-prod-weu"
if ($factory.ProvisioningState -ne "Succeeded") {
    throw "Data Factory provisioning state is $($factory.ProvisioningState)"
}
```

### Production Considerations
- Always set `$ErrorActionPreference = "Stop"` in PowerShell and `set -euo pipefail` in Bash—by default, many PowerShell cmdlets treat non-terminating errors as warnings and exit `0`!
- Avoid mixing `az login` interactively inside CI/CD; rely exclusively on `AzureCLI@2` / `AzurePowerShell@5` backed by Workload Identity Federation.
- Pin `Az` module versions on self-hosted agents to avoid breaking cmdlet parameter changes during major module releases.

### Common Failure Scenarios
1. **PowerShell script succeeds with exit code `0` despite failed `Set-Az...` command** because `$ErrorActionPreference = "Stop"` was missing.
2. **JMESPath quoting issues in Bash** returning `"null"` or empty strings instead of failing.
3. **Azure CLI token cache conflict** when multiple concurrent jobs share a single persistent self-hosted agent home directory (`AZURE_CONFIG_DIR` not isolated per job).

### Troubleshooting
```bash
# Isolate Azure CLI config directory per pipeline job on self-hosted agents
export AZURE_CONFIG_DIR="$(Agent.TempDirectory)/.azure"
az account show --output json
```

### Interview Questions
- **Q**: Why should `AZURE_CONFIG_DIR` be set to `$(Agent.TempDirectory)/.azure` on self-hosted Azure DevOps agents running concurrent jobs?  
  **A**: By default `az` stores login tokens in `~/.azure`, which is shared across parallel agent processes on the same VM; isolating `AZURE_CONFIG_DIR` per job prevents token overwrites and cross-subscription race conditions.

### Official Documentation References
- [AzureCLI@2 Pipeline Task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-cli-v2)
- [AzurePowerShell@5 Pipeline Task](https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/azure-power-shell-v5)

### Prerequisites and Related Topics
- **Prerequisites**: [Linux and Scripting Basics](level_1_foundations.md#8-linux-and-scripting-basics), [Azure Resource Fundamentals](level_1_foundations.md#6-azure-resource-fundamentals)
- **Related Topics**: [ADF CI/CD](#6-adf-cicd), [Environment Configuration](#10-environment-configuration)

---

## 10. Environment Configuration

### Definition
Environment configuration is the disciplined separation of **immutable build artifacts** (`.dacpac`, `.zip`, Docker image, ADF ARM template) from **environment-specific runtime settings** (parameter files, `.publish.xml`, `.tfvars`, Azure DevOps Variable Groups, App Configuration, and Key Vault secrets) injected cleanly at deployment time per target tier (`DEV`, `TEST`, `UAT`, `PROD`).

### Why It Matters
Hardcoding connection strings, server names, or environment flags inside code or `.dacpac`/ARM builds forces teams to rebuild per environment and risks deploying DEV endpoints into PROD. Clean late-bound configuration ensures deterministic promotions and zero secret sprawl.

### Architecture
```mermaid
flowchart TB
    Build["Immutable Artifact<br/>(One Binary / Template)"] --> Inject["Late-Bound Config<br/>Injection at Stage Time"]
    VarGroup["Azure DevOps Variable<br/>Group<br/>(Non-Secret Env<br/>Metadata)"] --> Inject
    KV["Azure Key Vault<br/>(Secrets via Linked<br/>Group / Task)"] --> Inject
    ParamFile["Git Config Files<br/>(dev.tfvars /<br/>prod.publish.xml)"] --> Inject
    Inject --> Target["Target Environment (DEV<br/>/ TEST / UAT / PROD)"]
```

### Technical Mechanics
- **Three Configuration Tiers**:
  1. **Versioned Non-Secret Config in Git**: `environments/prod.tfvars`, `PublishProfiles/prod.publish.xml`, `adf/parameters/prod.parameters.json` (peer-reviewed via PR!).
  2. **Azure DevOps Variable Groups**: Store environment-scoped deployment targets (`subscriptionId`, `resourceGroupName`, `serviceConnectionName`).
  3. **Azure Key Vault Secrets**: Linked into Variable Groups or fetched at runtime via `AzureKeyVault@2` / Key Vault references (`@Microsoft.KeyVault(SecretUri=...)`) in App Service / Logic Apps.
- **Token Replacement vs Native Parameters**: Prefer native parameterization (`-var-file=prod.tfvars`, `/Variables:...`, `-TemplateParameterFile prod.parameters.json`, `@appsetting(...)`) over fragile regex find-and-replace token substitution whenever native tools support it.

### Practical Implementation
```yaml
# Stage-level Variable Group + Environment Parameter File pattern
stages:
  - stage: Deploy_UAT
    variables:
      - group: "vg-banking-data-uat"       # Non-secret env vars
      - group: "vg-banking-kv-uat"         # Linked Azure Key Vault secrets
      - name: tfVarFile
        value: "environments/uat.tfvars"
      - name: sqlProfile
        value: "PublishProfiles/uat.publish.xml"
    jobs:
      - deployment: ApplyUAT
        environment: "data-platform-uat"
        strategy:
          runOnce:
            deploy:
              steps:
                - bash: |
                    echo "Deploying with $(tfVarFile) and $(sqlProfile)"
                  displayName: "Verify late-bound environment bindings"
```

### Production Considerations
- Lock down production Variable Groups with **Pipeline permissions** so feature-branch or PR validation pipelines can never read UAT/PROD Variable Groups or Key Vault secrets.
- Audit configuration parity across environments using automated schema validation scripts (verifying every key in `dev.tfvars` exists in `test.tfvars`, `uat.tfvars`, and `prod.tfvars`).

### Common Failure Scenarios
1. **Configuration drift across environments**: A developer adds a new variable to `dev.tfvars` and `dev.parameters.json` but forgets `prod.tfvars`, breaking PROD three weeks later.
2. **Secret stored as plain-text Variable Group variable** instead of Key Vault-linked secret, preventing centralized rotation and audit logging.
3. **Environment-scoped Variable Group accidentally attached at root pipeline level**, causing DEV and PROD stages to collide or overwrite values.

### Troubleshooting
```bash
# Compare keys between dev.tfvars and prod.tfvars to detect missing environment parameters
diff -u <(grep -E '^[a-zA-Z0-9_]+\s*=' environments/dev.tfvars | cut -d= -f1 | sort) \
        <(grep -E '^[a-zA-Z0-9_]+\s*=' environments/prod.tfvars | cut -d= -f1 | sort)
```

### Interview Questions
- **Q**: What belongs in Git parameter files versus Azure DevOps Variable Groups versus Azure Key Vault?  
  **A**: Non-secret, code-coupled environment settings (SKUs, retention days, region, SQL publish flags, ADF target URLs) belong in Git parameter files (`prod.tfvars`, `prod.publish.xml`) for PR review; pipeline orchestration bindings live in Variable Groups; sensitive credentials, connection strings, and certificates belong exclusively in Azure Key Vault.

### Official Documentation References
- [Azure Pipelines Variable Groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/variable-groups)
- [Integrate Azure Key Vault with Variable Groups](https://learn.microsoft.com/en-us/azure/devops/pipelines/release/azure-key-vault)

### Prerequisites and Related Topics
- **Prerequisites**: [Multi-Stage Pipelines](#3-multi-stage-pipelines), [Terraform Fundamentals](#8-terraform-fundamentals)
- **Related Topics**: [Key Vault Integration](level_3_senior_engineer.md#8-key-vault-integration), [Reusable Pipeline Frameworks](level_3_senior_engineer.md#2-reusable-pipeline-frameworks), [Module 14: Power BI & Fabric CI/CD](../modules/14_powerbi_fabric_cicd_and_production_support/README.md)

> **Additional `L2` Module Integration**: Practice Power BI `.pbip` & REST API promotion (`DEV → TEST → SIT → UAT → PROD`), SonarQube Quality Gates (`Lab 09`), Gitleaks (`Lab 12`), and Environment Variable Precedence (`Lab 13`) in [`exercises/`](../exercises/README.md).

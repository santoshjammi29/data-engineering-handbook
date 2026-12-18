# 🎓 Tier 1: Azure DevOps Engineer — Foundations & Core CI/CD Interview Guide

> **Target Role**: Associate / Junior Azure DevOps & DataOps Engineer (`L1 → L2`)  
> **Core Coverage**: Trunk-Based Git & Azure Repos Branch Policies, Azure Pipelines YAML Basics, Expressions & Variables, `.sqlproj` & DACPAC (`SqlPackage`) Basics, Azure Data Factory GitOps & ARM Export, Azure Logic Apps (Consumption vs Standard), Service Connections, Agent Pools, and Azure CLI / PowerShell Automation  
> **Question Count**: `15` Azure-first Core Questions (`Q1.1`–`Q1.15`) + `3` Cross-Platform Appendix Questions (`Q1.A1`–`Q1.A3`)

---

## Core Azure DevOps & DataOps Questions (`Q1.1`–`Q1.15`)

### Q1.1 (Git & Azure Repos): How do you enforce Trunk-Based Development on Azure Repos without slowing down a 10-engineer data team?

**Scenario:**  
A team currently maintains long-lived `dev`, `sit`, and `release/q1` branches in Azure Repos, causing weekly merge conflicts in `.sqlproj` and ADF JSON files. You are asked to migrate them to Trunk-Based Development on `main`.

**Model Answer:**  
1. **Branch Model**: Protect `main` as the single always-deployable trunk. Engineers cut short-lived `feat/<ticket>-<slug>` or `fix/<ticket>-<slug>` branches (1–2 days max) and merge via Pull Request.
2. **Azure Repos Branch Policies on `main`**:
   - **Minimum number of reviewers**: `1` or `2` (disallow self-approval for regulated financial workloads).
   - **Check for linked work items**: Required (traceability from Azure Boards ticket to commit).
   - **Check for comment resolution**: Required (blocks merge until PR review threads are resolved).
   - **Limit merge types**: Allow **Squash merge** (keeps `main` history linear, 1 commit per PR, easy `git revert <sha>`).
   - **Build validation**: Trigger PR CI pipeline (`azure-pipelines-ci.yml`) automatically, expiring stale builds after 24 hours or when `main` advances.
3. **Handling Incomplete Features**: Use environment feature flags (e.g., disabled ADF trigger flags or SQL config table toggles) instead of holding branches open for weeks.

**Verification Command (`az repos policy`):**
```bash
# Inspect enforced branch policies on main in Azure Repos
az repos policy list \
  --organization https://dev.azure.com/<ORG_NAME> \
  --project <PROJECT_NAME> \
  --branch main \
  --repository-id <REPO_GUID> \
  --output table
```

**Production Gotcha:**  
Never grant `Bypass policies when pushing` to regular contributor groups—even one direct push to `main` skips SQL/YAML validation and breaks downstream CD artifact provenance.

---

### Q1.2 (YAML Coding Exercise): Write an Azure Pipelines CI definition triggered on PRs and pushes to `main` that builds a `.sqlproj` into a `.dacpac` and publishes it as a pipeline artifact.

**Scenario:**  
Your repository contains `sql/RetailLedger/RetailLedger.sqlproj` alongside `docs/`. You want CI to run only when SQL or pipeline files change, compile the DACPAC on `windows-latest` (or SDK-style `.sqlproj` on `ubuntu-latest`), and publish the immutable `.dacpac` artifact.

**Model Answer:**
```yaml
# azure-pipelines-ci.yml — SDK-style SQL Database Project CI
trigger:
  branches:
    include:
      - main
  paths:
    include:
      - sql/RetailLedger/**
      - azure-pipelines-ci.yml

pr:
  branches:
    include:
      - main
  paths:
    include:
      - sql/RetailLedger/**

pool:
  vmImage: 'ubuntu-latest'

variables:
  buildConfiguration: 'Release'
  sqlProjectPath: 'sql/RetailLedger/RetailLedger.sqlproj'

stages:
  - stage: BuildDacpac
    displayName: 'Build and Validate SQL DACPAC'
    jobs:
      - job: CompileSqlProj
        displayName: 'Compile .sqlproj to .dacpac'
        steps:
          - checkout: self
            fetchDepth: 1

          - task: UseDotNet@2
            displayName: 'Install .NET 8 SDK'
            inputs:
              packageType: 'sdk'
              version: '8.0.x'

          - script: |
              dotnet build "$(sqlProjectPath)" -c "$(buildConfiguration)" -o "$(Build.ArtifactStagingDirectory)/dacpac"
            displayName: 'Build SDK-style .sqlproj'

          - script: |
              ls -lh "$(Build.ArtifactStagingDirectory)/dacpac/"
              test -f "$(Build.ArtifactStagingDirectory)/dacpac/RetailLedger.dacpac"
            displayName: 'Verify .dacpac artifact exists'

          - task: PublishPipelineArtifact@1
            displayName: 'Publish DACPAC Pipeline Artifact'
            inputs:
              targetPath: '$(Build.ArtifactStagingDirectory)/dacpac'
              artifact: 'sql-dacpac'
              publishLocation: 'pipeline'
```

**Key Concept Check:**  
If the team uses a legacy MSBuild `.sqlproj` (non-SDK `Microsoft.Data.Tools.Schema.SqlTasks.targets`), you must run on `windows-latest` using `VSBuild@1` instead of `dotnet build` on Ubuntu. Using `Microsoft.Build.Sql` SDK-style projects enables fast cross-platform `ubuntu-latest` builds.

---

### Q1.3 (YAML Expressions & Variables): Contrast compile-time, macro, and runtime expressions in Azure Pipelines YAML with a concrete failure example.

**Scenario:**  
A junior engineer writes `condition: eq('${{ variables.deployEnv }}', 'prod')` on a job whose variable `deployEnv` is set dynamically by an earlier Bash step using `##vso[task.setvariable variable=deployEnv]prod`. The condition always evaluates to `False`. Why?

**Model Answer:**

| Syntax | Evaluation Phase | Primary Use Case | Can Read `setvariable` Output? |
|---|---|---|---|
| `${{ expr }}` | **Compile time** (YAML parse / template expansion) | `parameters.*`, `if`/`each` loops, conditional stage/step inclusion | **No** (evaluates before agents run) |
| `$(var)` | **Macro runtime** (right before each task executes) | Passing variable values into script args & task `inputs` | **Yes** (within same job or mapped output) |
| `$[ expr ]` | **Runtime expression** (job/stage start evaluation) | `condition:`, dynamic variable assignment `variables:` | **Yes** (reads `dependencies.*` / `stageDependencies.*`) |

**Fixed Implementation:**
```yaml
jobs:
  - job: DetectTarget
    steps:
      - bash: |
          if [ "$(Build.SourceBranch)" = "refs/heads/main" ]; then
            echo "##vso[task.setvariable variable=deployEnv;isOutput=true]prod"
          else
            echo "##vso[task.setvariable variable=deployEnv;isOutput=true]dev"
          fi
        name: EnvStep

  - job: DeployProdOnly
    dependsOn: DetectTarget
    condition: eq(dependencies.DetectTarget.outputs['EnvStep.deployEnv'], 'prod')
    variables:
      targetEnv: $[ dependencies.DetectTarget.outputs['EnvStep.deployEnv'] ]
    steps:
      - bash: echo "Deploying safely to $(targetEnv)"
```

---

### Q1.4 (SQL DACPAC Basics): What happens inside `SqlPackage /Action:Publish`, and how does it differ from running raw `ALTER TABLE` scripts?

**Scenario:**  
Your team stores T-SQL table definitions in `CREATE TABLE dbo.Customers (...)` inside a `.sqlproj`. A developer asks why there are no `ALTER TABLE` files in Git and how Azure SQL knows what to change.

**Model Answer:**  
- **Declarative State-Based Model**: A `.sqlproj` stores the *desired end state* of every schema object (`CREATE TABLE`, `CREATE PROCEDURE`, `CREATE VIEW`). Compiling produces a `.dacpac` containing `model.xml` (an AST representation of the schema).
- **Publish Execution Lifecycle**:
  1. `SqlPackage` connects to the target Azure SQL Database and extracts the live target schema model.
  2. It computes a schema comparison graph (`model.xml` vs live DB).
  3. It automatically calculates dependency order (e.g., tables before foreign keys and views) and emits an execution plan of `CREATE`/`ALTER`/`DROP` statements.
  4. It wraps schema changes in deployment checks (e.g., `BlockOnPossibleDataLoss`) and updates `__RefactorLog` / DACPAC metadata if registered.

```bash
# Example SqlPackage publish command using Entra Access Token (no SQL password)
sqlpackage \
  /Action:Publish \
  /SourceFile:"$(Pipeline.Workspace)/sql-dacpac/RetailLedger.dacpac" \
  /TargetServerName:"sql-retail-dev.database.windows.net" \
  /TargetDatabaseName:"RetailLedgerDB" \
  /AccessToken:"$(AZURE_SQL_TOKEN)" \
  /p:BlockOnPossibleDataLoss=True \
  /p:DropObjectsNotInSource=False
```

---

### Q1.5 (DACPAC Scenario): A DBA created a hotfix nonclustered index directly in PROD Azure SQL (`IX_Orders_Hotfix`). Your next DACPAC deployment runs. What happens under default settings vs `DropObjectsNotInSource=True`?

**Scenario:**  
Someone applied an emergency index in PROD via SSMS without committing it to the `.sqlproj` repo.

**Model Answer:**  
- **With `/p:DropObjectsNotInSource=False` (Safe Default)**: `SqlPackage` ignores objects present in the target DB that do not exist in the `.dacpac`. `IX_Orders_Hotfix` remains untouched in PROD. However, **schema drift** now exists—if the underlying table requires a rebuild later or is deployed to UAT, the hotfix index is missing in UAT.
- **With `/p:DropObjectsNotInSource=True` (Strict Git-State Enforcement)**: `SqlPackage` generates `DROP INDEX [IX_Orders_Hotfix] ON [dbo].[Orders]`, destroying the DBA's emergency performance fix (and worse, could drop production users, permissions, or ad-hoc reporting tables if unmanaged!).
- **Correct Remediation**: Keep `DropObjectsNotInSource=False` for safety (or restrict `DoNotDropObjectTypes=Users;RoleMembership;Logins`), detect drift using `SqlPackage /Action:DriftReport`, and backport `IX_Orders_Hotfix` into the `.sqlproj` via PR immediately.

---

### Q1.6 (ADF Git Integration Basics): Explain the roles of the `collaboration` branch (`main`), feature branches, and `adf_publish` in Azure Data Factory.

**Scenario:**  
A new engineer connects a DEV Azure Data Factory to Azure Repos Git, clicks "Save" in ADF Studio, and wonders why pipelines in `TEST` and `PROD` haven't updated yet.

**Model Answer:**  
1. **Feature Branch (`feat/add-ledger-copy`)**: Developer edits pipelines/datasets in ADF Studio UI; changes save immediately as individual JSON files in Git (`pipeline/*.json`, `dataset/*.json`, `linkedService/*.json`) **without** altering the live DEV ADF service until "Debug" or merge.
2. **Collaboration Branch (`main`)**: PR merges feature JSON files into `main`. This is the **source of truth** in Git.
3. **Publish Branch (`adf_publish`)** *(Legacy Portal Publish Flow)*: Clicking **Publish** in ADF Studio validates `main`, deploys to DEV ADF live mode, and commits monolithic `ARMTemplateForFactory.json` + `ARMTemplateParametersForFactory.json` to the `adf_publish` branch.
4. **Why Portal Publish Falls Short in Enterprise**: Clicking Publish manually requires developer write permissions on DEV ADF and breaks CI automation. Enterprise teams disable manual `adf_publish` in favor of headless `@microsoft/azure-data-factory-utilities` inside Azure Pipelines (covered in Tier 2).

---

### Q1.7 (ADF Troubleshooting): Your Azure Pipeline fails during `AzureResourceManagerTemplateDeployment@3` against ADF TEST with `"Cannot update trigger 'trg_HourlyIngest' because it is enabled"`. How do you fix it?

**Scenario:**  
The ADF ARM deployment works on the first deployment to a blank factory, then fails on every subsequent deployment once triggers are started.

**Model Answer:**  
- **Root Cause**: Azure Data Factory forbids ARM template updates or deletions of triggers whose `runtimeState` is `Started`.
- **Resolution Pattern**: Wrap the `AzureResourceManagerTemplateDeployment@3` task with Microsoft's official pre- and post-deployment PowerShell lifecycle hooks:
  1. **Pre-Deployment**: Query all triggers in target ADF (`Get-AzDataFactoryV2Trigger`), stop active triggers (`Stop-AzDataFactoryV2Trigger -Force`).
  2. **ARM Deploy**: Deploy `ARMTemplateForFactory.json` + environment `parameters.json`.
  3. **Post-Deployment**: Delete orphaned triggers removed from Git (`Remove-AzDataFactoryV2Trigger`), then restart only triggers defined as active in the deployed template (`Start-AzDataFactoryV2Trigger`).

```powershell
# Minimal pre-deployment trigger stop snippet (Az.DataFactory module)
param(
    [Parameter(Mandatory)] [string]$ResourceGroupName,
    [Parameter(Mandatory)] [string]$DataFactoryName
)

$activeTriggers = Get-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName |
    Where-Object { $_.RuntimeState -eq 'Started' }

foreach ($trigger in $activeTriggers) {
    Write-Host "Stopping active ADF trigger: $($trigger.Name)"
    Stop-AzDataFactoryV2Trigger -ResourceGroupName $ResourceGroupName -DataFactoryName $DataFactoryName -Name $trigger.Name -Force
}
```

---

### Q1.8 (Logic Apps Basics): Compare Azure Logic Apps Consumption versus Logic Apps Standard from a CI/CD deployment perspective.

**Scenario:**  
Your data platform uses Logic Apps to dispatch pipeline failure notifications and trigger ingestion webhooks. Should the team standardize on Consumption or Standard?

**Model Answer:**

| Dimension | Logic Apps **Consumption** | Logic Apps **Standard** |
|---|---|---|
| **Runtime & Hosting** | Multi-tenant serverless (per-action billing) | Single-tenant Azure Functions runtime on App Service Plan (`WS1`/`WS2`) |
| **Workflow Packaging** | 1 Logic App = 1 workflow embedded inside an ARM/Bicep template | Multiple stateful & stateless workflows (`workflow.json`) in one deployable app |
| **CI/CD Separation** | Infra & workflow coupled in `template.json` | **Clean split**: Terraform provisions host/plan; CI/CD deploys zip (`AzureFunctionApp@2` / `az logicapp deployment`) |
| **VNet & Private Endpoints** | Requires costly Integration Service Environment (deprecated) or public connectors | Native VNet Integration & Private Endpoints built into App Service Plan |
| **Local Dev & Testing** | Portal-heavy; difficult local unit testing | VS Code local debugging via Azurite + `connections.json` parameterization |

**Recommendation**: Use **Standard** for enterprise private-VNet data platforms with steady/high execution volume or strict CI/CD separation; use **Consumption** only for low-frequency lightweight utility alerts with no VNet constraint.

---

### Q1.9 (YAML Coding Exercise): Build a PR validation pipeline that lints SQL with `sqlfluff`, runs `pytest`, and surfaces test & coverage reports inside the Azure DevOps Summary tab.

**Scenario:**  
PR authors currently merge Python helper scripts and T-SQL transformations without automated linting or visible test pass/fail badges in Azure DevOps.

**Model Answer:**
```yaml
# azure-pipelines-pr-quality.yml
trigger: none

pr:
  branches:
    include:
      - main

pool:
  vmImage: 'ubuntu-latest'

steps:
  - task: UsePythonVersion@0
    displayName: 'Set Python 3.11'
    inputs:
      versionSpec: '3.11'

  - script: |
      python -m pip install --upgrade pip
      pip install -r requirements-dev.txt
    displayName: 'Install test & lint dependencies'

  - script: |
      sqlfluff lint sql/ --dialect tsql
    displayName: 'Lint T-SQL with SQLFluff'

  - script: |
      pytest tests/ \
        --junitxml="$(Common.TestResultsDirectory)/junit.xml" \
        --cov=src \
        --cov-report=xml:"$(Common.TestResultsDirectory)/coverage.xml"
    displayName: 'Run pytest with JUnit & Coverage'

  - task: PublishTestResults@2
    displayName: 'Publish JUnit Test Results'
    condition: succeededOrFailed()
    inputs:
      testResultsFormat: 'JUnit'
      testResultsFiles: '$(Common.TestResultsDirectory)/junit.xml'
      failTaskOnFailedTests: true

  - task: PublishCodeCoverageResults@2
    displayName: 'Publish Code Coverage'
    condition: succeededOrFailed()
    inputs:
      summaryFileLocation: '$(Common.TestResultsDirectory)/coverage.xml'
```

**Why `condition: succeededOrFailed()` matters:**  
If `pytest` exits with code `1` due to a failing unit test, `PublishTestResults@2` would be skipped under default `succeeded()`, hiding the exact test failure report from the Azure DevOps Tests tab!

---

### Q1.10 (Service Connections Basics): What is an Azure Resource Manager Service Connection, and why must new connections use Workload Identity Federation (WIF)?

**Scenario:**  
A senior colleague asks you to create a new Service Connection to the `sub-data-dev` Azure subscription. Azure DevOps offers Service Principal (Manual/Automatic with secret) vs Workload Identity Federation.

**Model Answer:**
- **Service Connection**: An authenticated trust boundary stored in Azure DevOps Project Settings allowing pipeline tasks (`AzureCLI@2`, `TerraformTaskV4`, `AzureResourceManagerTemplateDeployment@3`) to request Azure tokens without embedding credentials in YAML.
- **Secret-Based Service Principal (Legacy Risk)**: Stores an Entra Client Secret inside Azure DevOps that expires every 6–24 months (causing surprise pipeline outages) and can be compromised if mismanaged.
- **Workload Identity Federation (Production Standard)**: Uses OpenID Connect (OIDC) federation between Azure DevOps and Entra ID. No client secret exists anywhere; Azure DevOps presents a signed short-lived OIDC JWT (`api://AzureADTokenExchange`) and Entra issues a short-lived RBAC token scoped strictly to that subscription/resource group.

---

### Q1.11 (Agent Pools): When must a pipeline move from `vmImage: 'ubuntu-latest'` to a self-hosted agent pool, and how do `demands` work?

**Scenario:**  
Your `SqlPackage` deployment succeeds in `DEV` (public firewall rule temporarily open) and fails with `Client with IP address '20.x.x.x' is not allowed` in `TEST` where `publicNetworkAccess` is disabled.

**Model Answer:**
- **Why Microsoft-Hosted Fails**: Microsoft-hosted agents use dynamic Azure datacenter public IPs (`ubuntu-latest`/`windows-latest`). Private-Endpoint-only Azure SQL, Key Vault, and Storage Accounts reject all public IPs.
- **Self-Hosted Private Agent Pool**: Deploy VM Scale Set or Azure Container Apps Job agents inside a subnet peered to the Data Landing Zone VNet, giving them private DNS resolution (`privatelink.database.windows.net`) and private routing.
- **Routing via `pool` + `demands`**:
```yaml
pool:
  name: 'pool-azdo-private-vnet'
  demands:
    - Agent.OS -equals Linux
    - sqlpackage
    - terraform
```
`demands` ensure the job is scheduled only on agents advertising the required capability binaries (`sqlpackage`, `terraform`).

---

### Q1.12 (Azure CLI & PowerShell Tasks): Compare `AzureCLI@2` vs `AzurePowerShell@5` and write a safe inline script checking Storage Account TLS and public access flags.

**Scenario:**  
Before deploying ADF pipelines, you want a lightweight pre-flight check verifying the target ADLS Gen2 account enforces TLS 1.2 and disables public blob access.

**Model Answer:**
- **`AzureCLI@2`**: Cross-platform (`bash`/`pwsh`), wraps `az` CLI using the Service Connection's authenticated session, fast JSON/JMESPath (`--query`) filtering, ideal for Linux agents.
- **`AzurePowerShell@5`**: Uses `Az.*` PowerShell modules (`Get-AzStorageAccount`, `Az.DataFactory`), strongly typed objects, preferred when calling Windows/COM tooling or `Az.DataFactory` trigger scripts.

```yaml
- task: AzureCLI@2
  displayName: 'Verify ADLS Gen2 security baseline'
  inputs:
    azureSubscription: 'sc-data-dev-wif'
    scriptType: 'bash'
    scriptLocation: 'inlineScript'
    inlineScript: |
      set -euo pipefail
      TLS_VER=$(az storage account show \
        --resource-group "$(rgName)" \
        --name "$(storageAccountName)" \
        --query "minimumTlsVersion" -o tsv)

      PUBLIC_BLOB=$(az storage account show \
        --resource-group "$(rgName)" \
        --name "$(storageAccountName)" \
        --query "allowBlobPublicAccess" -o tsv)

      if [ "$TLS_VER" != "TLS1_2" ] || [ "$PUBLIC_BLOB" != "false" ]; then
        echo "##vso[task.logissue type=error]Storage baseline failed: TLS=$TLS_VER, PublicBlob=$PUBLIC_BLOB"
        exit 1
      fi
      echo "Storage security baseline verified."
```

---

### Q1.13 (Artifact Immutability): Why is rebuilding code inside the `Deploy_Prod` stage an anti-pattern?

**Scenario:**  
A pipeline currently checks out the repo again inside both `Deploy_Test` and `Deploy_Prod` stages and runs `dotnet build` + `npm run build export` each time.

**Model Answer:**
1. **Non-Determinism**: Floating NuGet/npm patch versions (`^1.2.0`) or transient mirror changes can produce a subtly different binary or ARM template in `PROD` than what passed `TEST`/`UAT`.
2. **Traceability Break**: Security sign-off and test evidence tied to the `TEST` run no longer match the bytes deployed to `PROD`.
3. **Fix**: Set `checkout: none` in deployment stages (`deployment:` jobs auto-download the immutable `PipelineArtifact` created during `Build` stage, or explicitly use `DownloadPipelineArtifact@2`).

---

### Q1.14 (YAML Debugging Exercise): Find and fix all 4 defects in this broken Tier-1 `azure-pipelines.yml`.

**Broken Snippet:**
```yaml
trigger: main
pool: ubuntu-latest

variables:
  - group: vg-dev-secrets # contains SQL_ADMIN_TOKEN as a secret variable

stages:
  - stage: Build
    jobs:
      - job: BuildSql
        steps:
          - script: echo "Token length is ${#SQL_ADMIN_TOKEN}"
          - publish: $(Build.ArtifactStagingDirectory)
            artifact: drop

  - stage: Deploy
    dependsOn: []
    condition: succeeded()
    jobs:
      - job: PublishSql
        steps:
          - download: current
            artifact: drop
          - script: echo "Deploying from $(Pipeline.Workspace)/drop"
```

**Model Answer (4 Defects & Fixes):**
1. **Secret Variable Not Mapped via `env:`**: Azure Pipelines **never** maps secret variables from variable groups automatically into process environment variables. In Bash, `$(SQL_ADMIN_TOKEN)` or `$SQL_ADMIN_TOKEN` evaluates to empty unless explicitly mapped under `env: { SQL_ADMIN_TOKEN: $(SQL_ADMIN_TOKEN) }`.
2. **`dependsOn: []` Breaks Ordering**: Setting `dependsOn: []` on `Deploy` forces `Deploy` to run **in parallel** with `Build`, failing when `download: current` cannot find `drop` yet! Fix: `dependsOn: Build`.
3. **`trigger: main` Syntax Invalid / Incomplete**: `trigger:` takes a list (`trigger: [ main ]`) or `branches: include:`. Writing `trigger: main` fails YAML schema validation.
4. **Empty Artifact Staging Directory**: `publish: $(Build.ArtifactStagingDirectory)` succeeds with 0 files because nothing copied the `.dacpac` into `$(Build.ArtifactStagingDirectory)`. Fix: add the build step targeting `$(Build.ArtifactStagingDirectory)` before `publish`.

---

### Q1.15 (Whiteboard Scenario): Sketch an end-to-end Tier-1 CI/CD flow deploying an Azure SQL `.dacpac` and an ADF ARM package from Git PR to `TEST`.

**Model Answer:**
```mermaid
flowchart TB
    Dev["Engineer Feature Branch"] -->|"PR + Build<br/>Validation"| CI["CI Pipeline: Build<br/>.sqlproj + ADF npm build"]
    CI -->|"Publish Immutable<br/>Artifacts"| Art["Pipeline Artifacts:<br/>dacpac + ARM"]
    Art -->|"Auto-Deploy"| DevEnv["DEV Environment:<br/>SqlPackage + ADF ARM"]
    DevEnv -->|"Manual Approval Gate"| TestEnv["TEST Environment: Stop<br/>Triggers → ARM →<br/>SqlPackage → Start<br/>Triggers"]
```

**Walkthrough Talking Points:**
1. **PR Gate**: Runs `sqlfluff`, `.sqlproj` compile check, and `npm run build validate` on ADF JSON—no cloud mutation on PRs.
2. **Main Merge CI**: Compiles `.dacpac` and exports ADF ARM templates once into versioned Pipeline Artifacts.
3. **DEV Stage**: Auto-deploys via WIF Service Connection `sc-data-dev-wif`; runs smoke SQL check (`SELECT 1` / table count).
4. **TEST Stage**: Protected by Azure DevOps Environment approval; executes pre-deploy trigger stop, deploys ADF ARM + `SqlPackage /Action:Publish`, and restarts triggers.

---

## Cross-Platform Appendix (`Q1.A1`–`Q1.A3`)

### Q1.A1 (Apache Airflow): When should you choose `LocalExecutor` vs `CeleryExecutor`, and why must Airflow Sensors use `mode='reschedule'`?

**Model Answer:**
- **`LocalExecutor`** runs tasks as subprocesses on the scheduler VM (zero broker overhead, capped vertically by single-node CPU/RAM); **`CeleryExecutor`** distributes tasks horizontally across a worker pool backed by Redis/RabbitMQ.
- **Sensors**: Default `mode='poke'` holds a worker slot continuously while sleeping between checks, causing **worker slot starvation** under high concurrency. Setting `mode='reschedule'` releases the worker slot between `poke_interval` retries and persists wake-up state in the Airflow metadata DB.

### Q1.A2 (GitHub Actions): How do GitHub Actions workflow triggers and artifact handoffs compare to Azure Pipelines?

**Model Answer:**
- Triggers use `on: { push: { branches: [main] }, pull_request: { paths: [...] }, workflow_dispatch: {} }` (equivalent to Azure Pipelines `trigger:` and `pr:`).
- Artifacts use `actions/upload-artifact@v4` and `actions/download-artifact@v4` across `jobs` (`needs: build`) within a single workflow run, whereas Azure Pipelines separates `stages` and persists Pipeline Artifacts across multi-stage deployment jobs bound to Environments.

### Q1.A3 (Pre-Commit & SQLFluff): How does `.pre-commit-config.yaml` prevent broken YAML and unformatted SQL from ever reaching CI?

**Model Answer:**
Running `pre-commit install` executes local Git hooks (`yamllint`, `sqlfluff-lint`, `gitleaks`, `trailing-whitespace`) prior to `git commit`, catching syntax errors and accidental secret commits on the laptop in <3 seconds instead of waiting 5 minutes for a remote CI runner failure.

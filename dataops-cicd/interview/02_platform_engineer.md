# 🎓 Tier 2: Senior Azure DevOps Engineer — Templates, IaC, Release Governance & Troubleshooting

> **Target Role**: Senior Azure DevOps / Platform Engineer (`L2 → L3`)  
> **Core Coverage**: Reusable YAML Templates & `extends` Security, Non-Reversible DACPACs & Expand-and-Contract, Idempotent Pre/Post SQLCMD Scripts, ADF Headless Build & `arm-template-parameters-definition.json`, Logic Apps Standard `connections.json`, Terraform `azurerm` + Blob Lease State + OIDC, Key Vault Integration, Environments & Exclusive Locks, and Production Deployment Troubleshooting  
> **Question Count**: `15` Azure-first Core Questions (`Q2.1`–`Q2.15`) + `3` Cross-Platform Appendix Questions (`Q2.A1`–`Q2.A3`)

---

## Core Senior Azure DevOps Questions (`Q2.1`–`Q2.15`)

### Q2.1 (YAML Coding Exercise): Design a reusable parameterized stage template (`templates/deploy-dacpac-stage.yml`) supporting multiple environments (`dev`, `test`, `prod`) with optional manual script-only preview mode.

**Scenario:**  
Five data squads duplicate 90 lines of `SqlPackage` deployment YAML across 12 repositories. You need one centralized stage template enforcing typed parameters, Environment binding, and an optional `scriptOnly` dry-run mode for `PROD` DBA sign-off.

**Model Answer:**
```yaml
# templates/deploy-dacpac-stage.yml
parameters:
  - name: stageName
    type: string
  - name: dependsOnStages
    type: object
    default: []
  - name: environmentName
    type: string
  - name: serviceConnection
    type: string
  - name: agentPool
    type: string
    default: 'pool-azdo-private-vnet'
  - name: sqlServerFqdn
    type: string
  - name: databaseName
    type: string
  - name: publishProfilePath
    type: string
  - name: scriptOnly
    type: boolean
    default: false

stages:
  - stage: ${{ parameters.stageName }}
    displayName: 'Deploy DACPAC to ${{ parameters.environmentName }}'
    dependsOn: ${{ parameters.dependsOnStages }}
    jobs:
      - deployment: DeploySqlDacpac
        displayName: 'SqlPackage (${{ parameters.databaseName }})'
        environment: ${{ parameters.environmentName }}
        pool:
          name: ${{ parameters.agentPool }}
        strategy:
          runOnce:
            deploy:
              steps:
                - download: current
                  artifact: 'sql-dacpac'

                - task: AzureCLI@2
                  displayName: 'Generate DriftReport + Script or Publish DACPAC'
                  inputs:
                    azureSubscription: ${{ parameters.serviceConnection }}
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    inlineScript: |
                      set -euo pipefail
                      SQL_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)
                      DACPAC="$(Pipeline.Workspace)/sql-dacpac/EnterpriseBankingDwh.dacpac"
                      PROFILE="$(Pipeline.Workspace)/sql-dacpac/${{ parameters.publishProfilePath }}"

                      sqlpackage /Action:DriftReport \
                        /TargetServerName:"${{ parameters.sqlServerFqdn }}" \
                        /TargetDatabaseName:"${{ parameters.databaseName }}" \
                        /AccessToken:"$SQL_TOKEN" \
                        /OutputPath:"$(Agent.TempDirectory)/drift-report.xml" || true

                      if [ "${{ parameters.scriptOnly }}" = "True" ]; then
                        sqlpackage /Action:Script \
                          /SourceFile:"$DACPAC" \
                          /Profile:"$PROFILE" \
                          /TargetServerName:"${{ parameters.sqlServerFqdn }}" \
                          /TargetDatabaseName:"${{ parameters.databaseName }}" \
                          /AccessToken:"$SQL_TOKEN" \
                          /OutputPath:"$(Build.ArtifactStagingDirectory)/deploy-preview.sql"
                      else
                        sqlpackage /Action:Publish \
                          /SourceFile:"$DACPAC" \
                          /Profile:"$PROFILE" \
                          /TargetServerName:"${{ parameters.sqlServerFqdn }}" \
                          /TargetDatabaseName:"${{ parameters.databaseName }}" \
                          /AccessToken:"$SQL_TOKEN"
                      fi
```

---

### Q2.2 (YAML `extends` Security): How do `extends` templates enforce mandatory security gates so application squads cannot delete Gitleaks or Checkov steps?

**Scenario:**  
A team uses a shared `steps` template (`- template: security-scan.yml@templates`), but an engineer deletes that line in their repo's `azure-pipelines.yml` to rush a hotfix to `PROD`.

**Model Answer:**
1. **Why Plain `template:` Fails Governance**: Include-style templates are opt-in; any repo owner can remove the `- template:` reference and retain access to the `PROD` Service Connection.
2. **The `extends` Control Plane Pattern**:
   - The consumer repo's `azure-pipelines.yml` starts with `extends: { template: golden-data-pipeline.yml@platform-templates, parameters: { ... } }`.
   - The consumer **cannot** define top-level `stages:` or inject arbitrary steps outside declared `stepList`/`jobList` parameters—and the golden template runs `Gitleaks`, `Checkov`, and artifact signing before any deployment stage.
3. **Hard Enforcement via Required Template Check**:
   - In Azure DevOps **Environments** (`prod-data-env`) and **Service Connections** (`sc-data-prod-wif`), configure **Approvals and checks → Required template** pointing to `platform-templates/golden-data-pipeline.yml@refs/tags/v2.0.0`.
   - Azure DevOps rejects any pipeline run that does not extend that exact pinned template tag before issuing an OIDC token.

---

### Q2.3 (DACPAC Deep Dive): Explain why DACPAC deployments are NOT automatically reversible and implement a 3-release Expand-and-Contract column rename on a 200M-row banking ledger table.

**Scenario:**  
You need to rename `dbo.LedgerEntries.AcctNo` (`VARCHAR(20)`) to `AccountNumber` (`VARCHAR(34)` IBAN) without downtime, breaking existing stored procedures, or losing rows if a release must be aborted.

**Model Answer:**  
- **Why DACPACs Are NOT Reversible**: `SqlPackage` has no "undo log." Rolling back by re-deploying `v1.0.dacpac` after `v2.0.dacpac` simply generates a *new forward diff* from `v2.0` → `v1.0`. If `v2.0` dropped a column or truncated data, `v1.0` adds an empty column back—never restoring deleted data—and `BlockOnPossibleDataLoss=True` will block the rollback outright if `v2.0` added a new column.
- **3-Release Expand-and-Contract Pattern**:

```sql
-- RELEASE 1 (EXPAND): Add nullable AccountNumber + sync trigger; keep AcctNo active
ALTER TABLE dbo.LedgerEntries ADD AccountNumber VARCHAR(34) NULL;
GO
CREATE OR ALTER TRIGGER dbo.tr_LedgerEntries_SyncAccountNumber
ON dbo.LedgerEntries
AFTER INSERT, UPDATE
AS
BEGIN
    SET NOCOUNT ON;
    UPDATE tgt
    SET tgt.AccountNumber = COALESCE(i.AccountNumber, i.AcctNo),
        tgt.AcctNo        = COALESCE(i.AcctNo, LEFT(i.AccountNumber, 20))
    FROM dbo.LedgerEntries tgt
    INNER JOIN inserted i ON tgt.LedgerEntryId = i.LedgerEntryId
    WHERE tgt.AccountNumber IS NULL OR tgt.AcctNo IS NULL;
END;
```

- **RELEASE 2 (BACKFILL & SWITCH)**: Run batched chunked backfill (`TOP (50000)`) in `Script.PostDeployment.sql` where `AccountNumber IS NULL`, deploy updated stored procedures/ADF pipelines reading/writing `AccountNumber`, and verify zero reads on `AcctNo` via Query Store. (Safe rollback window: `AcctNo` is still populated!)
- **RELEASE 3 (CONTRACT)**: Once telemetry confirms zero dependencies for 7+ days, drop the sync trigger and drop `AcctNo` (using `/p:BlockOnPossibleDataLoss=False` scoped strictly to that planned contract release, or an explicit `Script.PreDeployment.sql` drop after backup).

---

### Q2.4 (DACPAC Idempotency): Write an idempotent `Script.PostDeployment.sql` that seeds reference currency codes and avoids failing on repeated pipeline runs.

**Scenario:**  
A developer wrote `INSERT INTO dbo.RefCurrency (Code, Name) VALUES ('EUR', 'Euro')` in `Script.PostDeployment.sql`. The first deployment passed; the second failed with `Violation of PRIMARY KEY constraint`.

**Model Answer:**  
Pre- and post-deployment scripts execute on **every** `SqlPackage /Action:Publish`, regardless of whether the table schema changed. They must always be idempotent:

```sql
-- Scripts/Script.PostDeployment.sql (SQLCMD mode enabled)
SET NOCOUNT ON;
PRINT 'Starting idempotent reference data merge...';

MERGE INTO dbo.RefCurrency AS target
USING (
    VALUES
        ('EUR', 'Euro', 1),
        ('USD', 'US Dollar', 1),
        ('GBP', 'British Pound', 1)
) AS source (CurrencyCode, CurrencyName, IsActive)
ON target.CurrencyCode = source.CurrencyCode
WHEN MATCHED AND (
    target.CurrencyName <> source.CurrencyName
    OR target.IsActive <> source.IsActive
) THEN
    UPDATE SET
        target.CurrencyName = source.CurrencyName,
        target.IsActive = source.IsActive
WHEN NOT MATCHED BY TARGET THEN
    INSERT (CurrencyCode, CurrencyName, IsActive)
    VALUES (source.CurrencyCode, source.CurrencyName, source.IsActive);
GO
```
*Note*: Notice the `WHEN MATCHED AND (...)` predicate prevents unnecessary transaction log writes and lock escalation when reference rows have not changed.

---

### Q2.5 (ADF Headless CI/CD): Replace manual Azure Portal "Publish" clicks with `@microsoft/azure-data-factory-utilities` in Azure Pipelines, and write an `arm-template-parameters-definition.json` rule.

**Scenario:**  
Developers have Reader-only access to `adf-bank-prod` and no manual Publish rights in `DEV`. You must compile ADF JSON directly from `main` in CI and parameterize a REST Linked Service `baseUrl` plus a Global Parameter `envName`.

**Model Answer:**
1. **`package.json` (in ADF root folder)**:
```json
{
  "scripts": {
    "build": "node node_modules/@microsoft/azure-data-factory-utilities/lib/index"
  },
  "dependencies": {
    "@microsoft/azure-data-factory-utilities": "^1.0.3"
  }
}
```
2. **Azure Pipeline Build Steps**:
```yaml
- task: NodeTool@0
  inputs:
    versionSpec: '18.x'
- script: |
    npm ci
    npm run build validate "$(Build.SourcesDirectory)/adf" "/subscriptions/$(SUB_ID)/resourceGroups/$(DEV_RG)/providers/Microsoft.DataFactory/factories/$(DEV_ADF_NAME)"
    npm run build export "$(Build.SourcesDirectory)/adf" "/subscriptions/$(SUB_ID)/resourceGroups/$(DEV_RG)/providers/Microsoft.DataFactory/factories/$(DEV_ADF_NAME)" "$(Build.ArtifactStagingDirectory)/adf-arm"
  workingDirectory: '$(Build.SourcesDirectory)/adf'
  displayName: 'Validate & Export ADF ARM Templates'
```
3. **`arm-template-parameters-definition.json`**:
```json
{
  "Microsoft.DataFactory/factories/linkedServices": {
    "*": {
      "properties": {
        "typeProperties": {
          "url": "=",
          "baseUrl": "=",
          "secretName": "="
        }
      }
    }
  },
  "Microsoft.DataFactory/factories/globalParameters": {
    "*": {
      "properties": {
        "*": {
          "value": "="
        }
      }
    }
  }
}
```

---

### Q2.6 (ADF Troubleshooting): Diagnose an ADF ARM deployment failing with `DeploymentTemplateExceededSizeLimit` (over 4 MB) and explain why Global Parameters broke `TEST` after deployment.

**Scenario:**  
Your enterprise factory now holds 320 pipelines. ARM deployment fails with template size > 4 MB, and last week Global Parameters in `TEST` were accidentally overwritten with `DEV` URLs.

**Model Answer:**
1. **4 MB / 800-Resource ARM Limit**:
   - **Cause**: `ARMTemplateForFactory.json` grows beyond Azure Resource Manager's 4 MB hard limit or 800-resource cap per template.
   - **Fix**: Switch to **Linked Templates** (`LinkedTemplates/` subfolder generated automatically by `npm run build export`). Upload `LinkedTemplates/` to a private Azure Storage container, generate a short-lived SAS token (15 min) in the pipeline via `AzureCLI@2`, and deploy `ArmTemplate_master.json` passing `containerUri` + `containerSasToken`. Long-term: decompose monolithic factories by bounded business domain.
2. **Global Parameters Overwrite**:
   - **Cause**: Legacy ADF settings stored Global Parameters inside factory properties without `IncludeGlobalParamsInArmTemplate`, or `arm-template-parameters-definition.json` omitted `globalParameters` so `DEV` hardcoded values leaked into `ARMTemplateForFactory.json`.
   - **Fix**: Enable **"Include global parameters in ARM template"** in ADF Git configuration (modern mode), parameterize `Microsoft.DataFactory/factories/globalParameters` in `arm-template-parameters-definition.json`, and supply environment-specific `test.parameters.json` / `prod.parameters.json`.

---

### Q2.7 (Logic Apps Standard CI/CD): Design `connections.json` parameterization and a two-track pipeline separating Logic Apps Standard Terraform infra from workflow zip deployment.

**Scenario:**  
A Logic App Standard (`la-alerts-std`) reads from Azure Service Bus and writes failure telemetry to Azure SQL using Managed Identity. You must deploy the same workflow zip unchanged across `DEV`, `TEST`, and `PROD`.

**Model Answer:**
- **Track 1 (Infra via Terraform)**: Provisions `azurerm_service_plan` (`WS1`), `azurerm_logic_app_standard` with System/User-Assigned Managed Identity, VNet integration, and App Settings (`SERVICEBUS_FQDN`, `SQL_CONN_STR` backed by Key Vault reference `@Microsoft.KeyVault(SecretUri=...)`).
- **Track 2 (Workflow Code Zip)**: CI archives `host.json`, `connections.json`, `parameters.json`, and `<workflow>/workflow.json` (excluding `local.settings.json`!) and deploys via `AzureFunctionApp@2` (`appType: 'functionApp'`, `deploymentMethod: 'zipDeploy'`).

**Parameterized `connections.json` (Managed Identity + `@appsetting`):**
```json
{
  "serviceProviderConnections": {
    "serviceBus": {
      "parameterValues": {
        "fullyQualifiedNamespace": "@appsetting('SERVICEBUS_FQDN')",
        "authProvider": {
          "Type": "ManagedServiceIdentity"
        }
      },
      "serviceProvider": {
        "id": "/serviceProviders/serviceBus"
      },
      "displayName": "EnterpriseServiceBus"
    }
  }
}
```

---

### Q2.8 (Logic Apps Troubleshooting): A Consumption Logic App deploys cleanly via ARM in `UAT`, then every run fails with `401 Unauthorized / Unauthenticated` on its `Microsoft.Web/connections` resource. Why?

**Scenario:**  
In `DEV` someone authorized the API connection in the Azure Portal. In `UAT`, the ARM template deployed `Microsoft.Web/connections`, yet runtime triggers fail.

**Model Answer:**
- **Root Cause**: ARM deployment creates the `Microsoft.Web/connections` metadata shell, but managed connectors using **user-delegated OAuth** (e.g., Outlook 365, Teams user) remain in `Status: Unauthenticated` until a human completes an interactive OAuth consent flow—impossible in headless CI/CD. Even for SQL/Blob connectors, omitting `parameterValueSet` (`managedIdentityAuth`) causes ARM to expect static connection strings or uninitialized tokens.
- **Remediation**:
  1. For Azure data services (Blob, SQL, Key Vault, Service Bus, Event Hubs), switch `Microsoft.Web/connections` to `"parameterValueSet": { "name": "managedIdentityAuth", "values": {} }`, enable Managed Identity on the Logic App, and grant RBAC (`Storage Blob Data Contributor`, DB user) in Terraform/SQL.
  2. For webhook notifications (Teams/Slack), post via **HTTP action** to a webhook URL stored in Key Vault (or migrate to Logic Apps Standard built-in Service Provider connectors).

---

### Q2.9 (Terraform Practical Challenge): Configure `azurerm` remote state with Entra ID RBAC authentication (`use_azuread_auth`) and explain how Blob lease locking prevents corruption—plus stale lock recovery.

**Scenario:**  
Two engineers merge PRs 10 seconds apart targeting `infra/terraform`. You must ensure state never corrupts and zero Storage Account Access Keys are used.

**Model Answer:**
```hcl
# backend.tf + partial backend config per environment (dev.hcl / prod.hcl)
terraform {
  required_version = ">= 1.8.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  backend "azurerm" {
    use_oidc         = true
    use_azuread_auth = true # Eliminates storage account access keys
  }
}
```
```hcl
# environments/prod.backend.hcl
resource_group_name  = "rg-tfstate-prod"
storage_account_name = "sttfstatebankprod01"
container_name       = "tfstate"
key                  = "data-platform/prod.tfstate"
```
- **Locking Mechanics**: When `terraform plan` or `apply` starts, Terraform invokes the Azure Blob Lease API (`Acquire Lease`) on `prod.tfstate`. Any concurrent pipeline gets `Error acquiring the state lock: blobs: LeaseAlreadyPresent` until the active run completes and releases the lease.
- **Stale Lock Recovery**: If an agent is forcefully killed mid-apply, confirm **zero** active Azure DevOps pipelines are touching `prod.tfstate`, inspect the lock ID in pipeline logs, and run `terraform force-unlock -force <LOCK_ID>` (or `az storage blob lease break --blob-name data-platform/prod.tfstate --container-name tfstate --account-name sttfstatebankprod01 --auth-mode login`), then run `terraform plan` immediately to detect partial applies.

---

### Q2.10 (Terraform Practical Challenge): Compare `terraform workspace` vs separate `.tfvars` + state keys, and protect stateful Azure data resources with `lifecycle` blocks.

**Scenario:**  
A junior engineer suggests using `terraform workspace select prod` on a single backend key to manage `DEV` and `PROD`. Why do enterprise Azure teams reject this, and how do you guard ADLS Gen2 / Key Vault from accidental replacement?

**Model Answer:**
- **Why Separate Backend Keys + `.tfvars` Win**:
  1. `terraform workspace` stores all environments inside **one** Storage Account container using a single Service Connection RBAC scope—an engineer running `apply` locally or in a misconfigured pipeline could mutate `PROD` with `DEV` credentials.
  2. Separate backend configs (`dev.backend.hcl` in `sub-platform-dev` vs `prod.backend.hcl` in `sub-platform-prod`) enforce **physical subscription & Entra WIF isolation**.
- **Lifecycle Guardrails on Stateful Resources**:
```hcl
resource "azurerm_storage_account" "adls_gen2" {
  name                            = var.adls_name
  resource_group_name             = azurerm_resource_group.data.name
  location                        = azurerm_resource_group.data.location
  account_tier                    = "Standard"
  account_replication_type        = var.env == "prod" ? "ZRS" : "LRS"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  public_network_access_enabled   = false

  lifecycle {
    prevent_destroy = true
    ignore_changes  = [tags["LastAuditedAt"]]
  }
}
```
*Bonus Guard*: Pair `prevent_destroy = true` with an Azure `CanNotDelete` management lock (`azurerm_management_lock`) in `PROD` so even Terraform state removal or portal clicks cannot delete the Data Lake.

---

### Q2.11 (Entra Workload Identity Federation): Trace the step-by-step OIDC token exchange when an Azure Pipeline connects to Azure without a client secret.

**Scenario:**  
Security audits your Azure DevOps project and asks you to prove how `sc-data-prod-wif` authenticates to `sub-data-prod` with zero stored secrets.

**Model Answer:**
```mermaid
sequenceDiagram
    participant ADO as "Azure DevOps<br/>Pipeline"
    participant Entra as "Microsoft Entra ID"
    participant ARM as "Azure<br/>Resource<br/>Manager"

    ADO->>ADO: Generate signed OIDC JWT<br/>(iss,<br/>sub, aud)
    ADO->>Entra: POST /oauth2/v2.0/token<br/>(client_assertion = OIDC<br/>JWT)
    Note over Entra: Validate JWT signature via<br/>ADO<br/>JWKS and match Federated<br/>Identity<br/>Credential
    Entra-->>ADO: Return short-lived Entra<br/>Access<br/>Token (exp ~1 hour)
    ADO->>ARM: Call Azure API with Bearer<br/>Token
    ARM-->>ADO: Enforce RBAC (Contributor /<br/>Storage Blob Data)
```

**Key Fields on the Entra Federated Identity Credential:**
- **Issuer**: `https://vstoken.dev.azure.com/<ORG_GUID>`
- **Subject Identifier**: `sc://<ORG_NAME>/<PROJECT_NAME>/<SERVICE_CONNECTION_NAME>`
- **Audience**: `api://AzureADTokenExchange`
Because `sub` encodes the exact service connection name, another Azure DevOps project cannot impersonate `sc-data-prod-wif` even within the same Entra tenant.

---

### Q2.12 (Key Vault Integration): Compare three ways to consume Azure Key Vault secrets in Azure DevOps & Azure Data workloads—when is each appropriate?

**Scenario:**  
Your pipeline deploys Terraform, SQL DACPAC, and Logic Apps Standard. Some engineers fetch secrets via `AzureKeyVault@2`, others link Variable Groups, and others use `@Microsoft.KeyVault(...)` runtime references.

**Model Answer:**

| Pattern | Mechanism | Best Used For | Key Risk / Limitation |
|---|---|---|---|
| **1. Runtime Key Vault Reference** | App Setting `@Microsoft.KeyVault(SecretUri=...)` or ADF Linked Service KV lookup using **Managed Identity** | Logic Apps Standard, ADF Linked Services, AKS CSI Driver | Zero secrets ever touch Azure DevOps logs or pipeline memory (**Gold Standard**) |
| **2. `AzureKeyVault@2` Pipeline Task** | Pipeline WIF identity pulls specific secrets at job start (`SecretsFilter`) | Build/deploy-time tokens (e.g., third-party SaaS API key needed only during deploy) | Secrets exist in pipeline runner memory; require Azure RBAC `Key Vault Secrets User` |
| **3. Linked Variable Group** | Project Library links Key Vault secrets dynamically | Legacy multi-pipeline shared build tokens | Caches secret list; harder to audit per-stage least privilege |

**RBAC vs Access Policy:** Always configure Key Vault with `enable_rbac_authorization = true` (`Key Vault Secrets User` per secret or vault scope) instead of legacy Access Policies.

---

### Q2.13 (Release Governance): Design Azure DevOps Environment Checks (`DEV` → `TEST` → `UAT` → `PROD`) to block out-of-order releases and feature-branch leaks.

**Scenario:**  
Last month, two hotfix pipelines ran concurrently against `PROD` SQL, interleaving their DACPAC and ADF releases, and an engineer accidentally queued a `PROD` deploy from `feat/experiment`.

**Model Answer:**  
Configure four checks directly on the `prod-data-platform` Azure DevOps **Environment** (and `sc-data-prod-wif` Service Connection):
1. **Branch Control**: Allow only `refs/heads/main` (and optionally `refs/heads/hotfix/*`). Immediately blocks `feat/*`.
2. **Exclusive Lock (`lockBehavior: sequential`)**: Ensures only one `PROD` release mutates state at a time, preserving commit order for sequential SQL/ADF deployments (instead of `runLatest` which cancels older DB migrations).
3. **Approvals**: Require 1–2 approvals from `Data Platform Leads` group with *"Prevent approvers from approving their own changes"* enabled.
4. **Required Template**: Enforce `extends: templates/golden-release.yml@refs/tags/v2.*` so security/test stages cannot be skipped.

---

### Q2.14 (Deployment Troubleshooting): Your `SqlPackage /Action:Publish` fails in `UAT` with `SQL72014: Rows were detected. The schema update is terminating because data loss might occur` AND a 120s lock timeout on `dbo.Transactions`.

**Scenario:**  
A developer changed `Amount DECIMAL(18,4)` to `DECIMAL(12,2)` and added `BatchTag VARCHAR(20) NOT NULL` in the middle of the `CREATE TABLE dbo.Transactions` column list.

**Model Answer:**  
Two distinct `SqlPackage` traps occurred simultaneously:
1. **Narrowing Precision (`DECIMAL(18,4)` → `DECIMAL(12,2)`)**: Triggers `BlockOnPossibleDataLoss=True` (`SQL72014`) because existing rows could overflow or lose decimal precision.
2. **Column Reordering**: Inserting a new column into the *middle* of `CREATE TABLE` forces `SqlPackage` to allocate a temporary `tmp_ms_xx_Transactions` table, copy all 500M rows, drop the original, and rename—causing massive `SCH-M` lock blocking and transaction log bloat.

**Fix:**
- **Always append new columns at the end** of `CREATE TABLE` (as `NULL` or with an inline `DEFAULT` constraint, which is metadata-only in modern SQL Server/Azure SQL).
- Never narrow types in-place; use **Expand-and-Contract** (add new column, validate data fit, backfill, swap).
- Generate `Action:Script` in PR/UAT to catch any `tmp_ms_xx_` table rebuild statements automatically in CI!

---

### Q2.15 (Whiteboard Scenario): Draw and explain the dependency order of a coordinated multi-workload deployment (Terraform → Key Vault/SQL → ADF → Logic Apps Standard).

**Model Answer:**
```mermaid
flowchart TB
    T["Stage 1: Terraform Plan<br/>& Apply (Infra +<br/>Identities)"] -->|"Outputs: SQL FQDN,<br/>KV URI, UAMI"| S["Stage 2: SQL DACPAC<br/>Publish + MI DB Roles"]
    T -->|"App Settings + KV Refs"| L["Stage 3B: Logic Apps<br/>Standard Zip Deploy"]
    S -->|"Tables & Procs Ready"| A["Stage 3A: ADF ARM Deploy<br/>(Stop → Deploy → Start<br/>Triggers)"]
    A --> V["Stage 4: Post-Deploy<br/>Smoke Tests & Telemetry"]
    L --> V
```

**Why Strict Ordering Matters:**
1. **Terraform First**: Provisions the Resource Group, ADLS Gen2, Key Vault, Azure SQL Server, Managed Identities, and RBAC assignments.
2. **SQL DACPAC Second**: Must complete *before* ADF pipelines or Logic Apps run so target schemas, tables, stored procedures, and `CREATE USER [adf-identity] FROM EXTERNAL PROVIDER` grants exist.
3. **ADF & Logic Apps Third (Parallel)**: Can deploy in parallel once SQL & KV references exist, followed by automated post-deploy health checks.

---

## Cross-Platform Appendix (`Q2.A1`–`Q2.A3`)

### Q2.A1 (Apache Airflow): How does Dynamic Task Mapping (`.expand()`) scale unknown file volumes safely without crashing the Airflow scheduler?

**Model Answer:**  
Airflow 2.3+ `.expand(file_uri=upstream_list)` dynamically spawns parallel task instances at runtime from an upstream `@task` list instead of top-level Python loops. To protect the metadata DB, keep mapped lists lightweight (file paths/IDs only, never DataFrames), cap `max_map_length=1024`, and avoid heavy top-level imports or DB queries outside `@task` callables so scheduler parsing stays sub-second.

### Q2.A2 (GitHub Actions): How do reusable workflows (`workflow_call`) and `azure/login@v2` OIDC mirror Azure Pipelines `extends` + WIF?

**Model Answer:**  
A central repository exposes `on: workflow_call` with typed `inputs` (never `secrets: inherit` indiscriminately), called via `uses: org/platform-workflows/.github/workflows/deploy-az.yml@v2.1.0`. Combined with `permissions: { id-token: write, contents: read }` and `azure/login@v2` (`client-id`, `tenant-id`, `subscription-id` without `creds`), GitHub mints an OIDC token matched against an Entra Federated Identity Credential—identical Zero-Secret security to Azure DevOps WIF.

### Q2.A3 (dbt Slim CI): How does `dbt build --select state:modified+ --defer --state ./prod-manifest` accelerate pull request validation?

**Model Answer:**  
By comparing the PR's code against the production `manifest.json` downloaded from Azure Blob/S3, `--select state:modified+` builds and tests **only** modified models and their downstream dependents, while `--defer` resolves unmodified upstream `ref()` calls directly against production schemas instead of rebuilding an entire 500-model warehouse per PR.

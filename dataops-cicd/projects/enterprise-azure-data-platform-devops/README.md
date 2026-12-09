# Enterprise Banking Data Platform (EBDP) — Flagship Azure DevOps Framework

> **Context**: Anonymized enterprise financial-services data platform delivery framework built for **safe execution in a test Azure subscription** (zero real credentials, zero client identifiers).  
> **Delivery Model**: Single immutable CI build (`PR_Validation` → `Security_Validation` → `Build_Immutable_Artifacts`) promoted across `DEV` → `TEST` → `SIT` → `UAT` → `PROD` via **hierarchical Azure Pipelines YAML templates (`stages/`, `jobs/`, `steps/`, `variables/`)**, **Entra ID Workload Identity Federation (OIDC)**, **Terraform AzureRM**, **SQL DACPAC (`SqlPackage`)**, **Azure Data Factory**, **Logic Apps (Consumption & Standard)**, **Azure Databricks (DABs)**, **Microsoft Fabric**, and **Power BI**.

![Enterprise Azure Data Platform Flagship Architecture](../../assets/azure-devops-diagrams/enterprise_azure_data_platform_flagship.webp)

---

## 1. End-to-End Delivery Architecture

```mermaid
flowchart TB
    Dev["Engineer PR<br/>Trunk-Based Git"] --> CI["PR_Validation Stage<br/>TF fmt/validate, JSON<br/>check,<br/>.sqlproj → .dacpac"]
    CI -->|"Immutable Pipeline<br/>Artifacts"| DevStage["DEV Stage<br/>Auto-Deploy via OIDC"]
    DevStage -->|"Automated Smoke<br/>Tests"| TestStage["TEST Stage<br/>Integration Gate"]
    TestStage -->|"QA Sign-Off"| UatStage["UAT Stage<br/>Private Endpoints<br/>Enabled"]
    UatStage -->|"CAB + Change<br/>Approval"| ProdStage["PROD Stage<br/>Zone Redundant + Audit"]

    subgraph Targets["Provisioned Azure Platform<br/>Stack"]
        TF["Terraform AzureRM<br/>RG, ADLS Gen2, KV, SQL,<br/>ADF, LA, DBW"]
        SQL["Azure SQL DWH<br/>SqlPackage + Entra Token"]
        ADF["Azure Data Factory<br/>Trigger<br/>Stop/Deploy/Start"]
        LA["Logic Apps<br/>Standard Zip +<br/>Consumption ARM"]
        Lake["Databricks DABs + Fabric<br/>Stage Parameter Rules"]
    end

    ProdStage --> Targets
```

---

## 2. Folder Walkthrough

| Path | Purpose | Key Files |
|---|---|---|
| `pipelines/` | Multi-stage Azure Pipelines orchestrator, 5-env variable templates & DevSecOps/build/deploy templates | [`azure-pipelines-master.yml`](pipelines/azure-pipelines-master.yml), [`pipelines/README.md`](pipelines/README.md), [`variables/`](pipelines/variables/common.yml) |
| `pipelines/templates/` | Modular `stages/` (5), `jobs/` (10), `steps/` (10), and workload deployment templates (TF, DACPAC, ADF, Logic Apps, DABs/Fabric, Power BI, Rollback) | [`stage-pr-validation.yml`](pipelines/templates/stages/stage-pr-validation.yml), [`stage-build.yml`](pipelines/templates/stages/stage-build.yml), [`stage-deploy-environment.yml`](pipelines/templates/stages/stage-deploy-environment.yml), [`powerbi-deploy.yml`](pipelines/templates/powerbi-deploy.yml), [`rollback-orchestration.yml`](pipelines/templates/rollback-orchestration.yml) |
| `infra/terraform/` | Declarative AzureRM IaC provisioning RG, Log Analytics, App Insights, ADLS Gen2, Key Vault (RBAC), Azure SQL (Entra-only), ADF, Logic Apps Standard, and Databricks | [`main.tf`](infra/terraform/main.tf), [`variables.tf`](infra/terraform/variables.tf), [`outputs.tf`](infra/terraform/outputs.tf), [`backend.tf`](infra/terraform/backend.tf), [`environments/`](infra/terraform/environments/) |
| `sql/EnterpriseBankingDwh/` | SDK-style SQL Server Database Project (`Microsoft.Build.Sql`), tables, stored procedures, idempotent pre/post-deploy scripts, and publish profiles | [`EnterpriseBankingDwh.sqlproj`](sql/EnterpriseBankingDwh/EnterpriseBankingDwh.sqlproj), [`Transactions.sql`](sql/EnterpriseBankingDwh/dbo/Tables/Transactions.sql), [`usp_UpsertDailyLedger.sql`](sql/EnterpriseBankingDwh/dbo/StoredProcedures/usp_UpsertDailyLedger.sql), [`dev.publish.xml`](sql/EnterpriseBankingDwh/PublishProfiles/dev.publish.xml), [`prod.publish.xml`](sql/EnterpriseBankingDwh/PublishProfiles/prod.publish.xml) |
| `adf/` | Custom ARM parameter extraction rules, per-environment parameter overrides, and trigger lifecycle PowerShell automation | [`arm-template-parameters-definition.json`](adf/arm-template-parameters-definition.json), [`parameters/`](adf/parameters/), [`Manage-AdfTriggers.ps1`](adf/scripts/Manage-AdfTriggers.ps1) |
| `logicapps/` | Dual hosting support: Consumption ARM template + Key Vault reference and Standard stateful workflow (`host.json`, `connections.json`, `parameters.json`) | [`consumption/template.json`](logicapps/consumption/template.json), [`standard/workflows/alert-dispatcher/workflow.json`](logicapps/standard/workflows/alert-dispatcher/workflow.json) |
| `databricks-fabric/` | Databricks Asset Bundle (`dev`/`test`/`uat`/`prod` targets) and Microsoft Fabric multi-stage workspace deployment mapping | [`databricks.yml`](databricks-fabric/databricks.yml), [`fabric-workspace-config.json`](databricks-fabric/fabric-workspace-config.json) |
| `scripts/` | Post-deployment Azure PowerShell verification suite and multi-workload incident rollback playbook | [`verify-deployment.ps1`](scripts/verify-deployment.ps1), [`rollback-playbook.md`](scripts/rollback-playbook.md) |

---

## 3. Prerequisites (Test Azure Subscription Setup)

1. **Tools Installed Locally / On Build Agents**:
   - Azure CLI (`az >= 2.60`) + PowerShell (`pwsh >= 7.4` with `Az` module)
   - Terraform (`>= 1.7.0`)
   - .NET 8 SDK (`dotnet`) + `Microsoft.SqlPackage` (`dotnet tool install -g microsoft.sqlpackage`)
   - Databricks CLI (`>= 0.220`)
2. **Remote Terraform State Bootstrap (One-Time per Subscription)**:
   ```bash
   az group create --name rg-ebdp-tfstate-uksouth --location uksouth
   az storage account create --name stebdptfstate01 --resource-group rg-ebdp-tfstate-uksouth --sku Standard_ZRS --min-tls-version TLS1_2
   az storage container create --name tfstate --account-name stebdptfstate01 --auth-mode login
   ```
3. **Passwordless Workload Identity Federation (OIDC)**:
   - Create four Azure DevOps **Azure Resource Manager** service connections using **Workload Identity Federation (automatic)** named `sc-ebdp-wif-dev`, `sc-ebdp-wif-test`, `sc-ebdp-wif-uat`, and `sc-ebdp-wif-prod`.
   - Grant each federated identity `Contributor` + `User Access Administrator` (or least-privilege RBAC) on its target scope, plus `Storage Blob Data Contributor` on `stebdptfstate01`.
4. **Azure DevOps Environments**:
   - Create four Environments in Azure Pipelines: `ebdp-dev`, `ebdp-test`, `ebdp-uat`, and `ebdp-prod`.
   - Configure manual **Approvals** and **Business Hours** checks on `ebdp-uat` and `ebdp-prod`.

---

## 4. Local Validation & Deployment Procedure

### Step 1: Run Local Pre-Flight Checks (Zero Azure Spend)
```bash
# Terraform format & syntax validation
cd projects/enterprise-azure-data-platform-devops/infra/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate

# Build SQL Server DACPAC locally
cd ../../sql/EnterpriseBankingDwh
dotnet build EnterpriseBankingDwh.sqlproj --configuration Release

# Validate all JSON templates & parameter files
cd ../..
python3 -c "import json, pathlib; [json.loads(p.read_text()) for p in pathlib.Path('.').rglob('*.json')]"
```

### Step 2: Run the Multi-Stage Azure Pipeline
1. Import [`pipelines/azure-pipelines-master.yml`](pipelines/azure-pipelines-master.yml) in Azure DevOps.
2. Open a Pull Request to `main` to execute `PR_Validation` (Terraform check, JSON validation, `.sqlproj` build, artifact publish).
3. Merge to `main` to trigger automatic `DEV` deployment (`Deploy_Dev`), followed by `TEST`, `UAT`, and approval-gated `PROD`.
4. Confirm all 7 platform health assertions pass in `PostDeployVerify_<env>` via [`scripts/verify-deployment.ps1`](scripts/verify-deployment.ps1).

---

## 5. Rollback Procedure Summary

- **ADF / Logic Apps / Databricks**: Re-run the previous green pipeline or redeploy the immutable pipeline artifact from the last known good tag (stopping ADF triggers first via [`Manage-AdfTriggers.ps1`](adf/scripts/Manage-AdfTriggers.ps1)).
- **SQL DACPAC**: **Never force destructive downgrades**. Use a forward-fix Git revert PR to restore stored procedures/views while preserving additive columns, or perform Azure SQL Point-in-Time Restore (PITR) using the UTC timestamp recorded in `[dbo].[DeploymentAuditLog]`.
- **Full Runbook**: See [`scripts/rollback-playbook.md`](scripts/rollback-playbook.md).

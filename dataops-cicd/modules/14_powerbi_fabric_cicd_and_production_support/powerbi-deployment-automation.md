# Power BI & Fabric Deployment Automation Engineering Guide

> **Target Platform**: Power BI Service, Microsoft Fabric Deployment Pipelines (up to 10 stages), Azure DevOps YAML (`powerbi-deploy.yml`), Power BI REST API `v1.0`, XMLA & Tabular Editor CLI.

---

## 1. Prerequisites: Microsoft Entra App Registration, Security Group & Tenant Settings

Power BI REST APIs do **not** allow arbitrary App Registrations to call workspace APIs unless explicitly enabled by a Power BI/Fabric Administrator:

1. **Entra Security Group**: Create `grp-ebdp-fabric-pbi-spns` and add your Service Principal (`sp-ebdp-pbi-prod` or UAMI).
2. **Power BI Admin Portal → Tenant Settings → Developer Settings**:
   - Enable ***"Service principals can use Fabric APIs"*** (or *"Allow service principals to use Power BI APIs"*), scoped strictly to **`grp-ebdp-fabric-pbi-spns`** (never "The entire organization").
   - Under **XMLA Endpoint** capacity settings, set **Read/Write** on the Premium/Fabric capacity.
3. **Workspace & Pipeline Permissions**:
   - Grant the Service Principal **Admin** on the Deployment Pipeline.
   - Grant the Service Principal **Admin** or **Member** on every stage workspace (`pbi-ebdp-dev-banking` through `pbi-ebdp-prod-banking`).
4. **Thin Report vs. Shared Semantic Model Separation**: Split heavy semantic models into dedicated `.SemanticModel` workspaces/items and thin `.Report` files connected via live connection, enabling independent report UI updates without wiping model partitions.

---

## 2. Semantic Model Parameterization, Data Sources, Gateways & RLS/OLS

### 2.1 Power Query (`M`) Parameters for Environment Promotion
Define explicit Power Query parameters inside the semantic model (`SqlServerFqdn`, `SqlDatabaseName`):
```powerquery
let
    Source = Sql.Database(SqlServerFqdn, SqlDatabaseName),
    dbo_Transactions = Source{[Schema="dbo", Item="Transactions"]}[Data]
in
    dbo_Transactions
```
When promoting `DEV → TEST → SIT → UAT → PROD`, **Deployment Rules** (or `POST /datasets/{datasetId}/Default.UpdateParameters`) rewrite `SqlServerFqdn` from `sql-ebdp-dev-01.database.windows.net` to `sql-ebdp-prod-01.database.windows.net`.

### 2.2 Gateways & Data Source Credentials
- **Cloud Sources (Azure SQL / ADLS Gen2)**: Prefer **OAuth2 / Service Principal / Workspace Identity** or **VNet Data Gateway** (when Azure SQL disables public network access).
- **On-Premises SQL Server**: Requires **On-Premises Data Gateway** (clustered across >= 2 VMs for HA). Bind the semantic model datasource to the target environment gateway via `POST /groups/{groupId}/datasets/{datasetId}/Default.BindToGateway`.

### 2.3 Row-Level Security (RLS) & Object-Level Security (OLS)
- **RLS**: Defined as DAX filter expressions on roles (`[RegionCode] = "UK"` or dynamic `USERPRINCIPALNAME()`). Test RLS in CI/CD via XMLA `EffectiveUserName` impersonation!
- **OLS**: Configured via Tabular Editor (`TablePermission` / `ColumnPermission = None`) to hide sensitive PII/compensation columns completely from unauthorized roles.

---

## 3. Executable Power BI REST API Promotion & Refresh Automation

```bash
#!/usr/bin/env bash
set -euo pipefail

# Acquire Entra token for Power BI REST API (inside AzureCLI@2 WIF or Service Principal auth)
PBI_TOKEN=$(az account get-access-token --resource https://analysis.windows.net/powerbi/api --query accessToken -o tsv)

PIPELINE_ID="<DEPLOYMENT_PIPELINE_GUID>"
TARGET_WORKSPACE_ID="<TARGET_WORKSPACE_GUID>"
DATASET_ID="<TARGET_SEMANTIC_MODEL_GUID>"

# 1. Promote items from Source Stage (e.g., 0=DEV -> 1=TEST, or Fabric multi-stage)
curl -fsS -X POST \
  -H "Authorization: Bearer ${PBI_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "sourceStageOrder": 0,
    "options": { "allowOverwriteArtifact": true, "allowCreateArtifact": true },
    "note": "Automated Azure DevOps promotion Build $(Build.BuildNumber)"
  }' \
  "https://api.powerbi.com/v1.0/myorg/pipelines/${PIPELINE_ID}/deployAll"

# 2. Update Semantic Model Parameters post-deploy (if not handled solely by Deployment Rules)
curl -fsS -X POST \
  -H "Authorization: Bearer ${PBI_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{
    "updateDetails": [
      { "name": "SqlServerFqdn", "newValue": "sql-ebdp-prod-01.database.windows.net" },
      { "name": "SqlDatabaseName", "newValue": "EnterpriseBankingDwh" }
    ]
  }' \
  "https://api.powerbi.com/v1.0/myorg/groups/${TARGET_WORKSPACE_ID}/datasets/${DATASET_ID}/Default.UpdateParameters"

# 3. Trigger & Poll Post-Deployment Semantic Model Refresh
curl -fsS -X POST \
  -H "Authorization: Bearer ${PBI_TOKEN}" \
  -H "Content-Type: application/json" \
  -d '{ "notifyOption": "NoNotification" }' \
  "https://api.powerbi.com/v1.0/myorg/groups/${TARGET_WORKSPACE_ID}/datasets/${DATASET_ID}/refreshes"

# Poll latest refresh status
curl -fsS \
  -H "Authorization: Bearer ${PBI_TOKEN}" \
  "https://api.powerbi.com/v1.0/myorg/groups/${TARGET_WORKSPACE_ID}/datasets/${DATASET_ID}/refreshes?%24top=1"
```

### 3.1 XMLA & Tabular Editor CLI Deployment (Metadata-Only Without Wiping Partitions)
```powershell
# Run Tabular Editor 2.x/3.x CLI Best Practice Analyzer (BPA) in CI
TabularEditor.exe "SemanticModel/definition" -A "bpa-rules.json" -V

# Deploy TMDL/BIM metadata cleanly via XMLA endpoint using Service Principal
TabularEditor.exe "SemanticModel/definition" `
  -D "Provider=MSOLAP;Data Source=powerbi://api.powerbi.com/v1.0/myorg/pbi-ebdp-prod-banking;User ID=app:<CLIENT_ID>@<TENANT_ID>;Password=$(PBI_SP_TOKEN)" `
  "EBDP-Treasury-Ledger-Model" -O -C -P -R -M -E -W
```
*(Flags: `-O` overwrite, `-C` connections, `-P` partitions—omit `-P` to preserve live incremental refresh partitions in `PROD`!)*

---

## 4. Official Documentation References

- [Microsoft Learn: Power BI Deployment Pipelines `Deploy All` REST API](https://learn.microsoft.com/rest/api/power-bi/pipelines/deploy-all)
- [Microsoft Learn: Power BI Project (`.pbip`) Developer Mode](https://learn.microsoft.com/power-bi/developer/projects/projects-overview)
- [Microsoft Learn: Semantic Model Connectivity with the XMLA Endpoint](https://learn.microsoft.com/power-bi/enterprise/service-premium-connect-tools)
- [Microsoft Learn: Automate Power BI with Service Principals](https://learn.microsoft.com/power-bi/developer/embedded/embed-service-principal)

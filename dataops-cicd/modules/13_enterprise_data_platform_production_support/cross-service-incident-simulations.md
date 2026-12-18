# Cross-Service Incident Propagation Simulations (10 Banking Platform Drills)

> **Purpose**: Teach Senior Engineers and SRE Leads to trace **downstream symptoms** back to **upstream root causes** across the full Enterprise Banking Data Platform (`ebdp`) dependency chain.

---

## 1. End-to-End Platform Dependency Chain

```mermaid
flowchart TB
    ADO["1. Azure DevOps Release<br/>(WIF + Templates +<br/>Approvals)"] --> SQL1["2. SQL Database<br/>Deployment<br/>(DACPAC + SqlPackage)"]
    SQL1 --> ADF["3. ADF Ingestion<br/>Pipeline<br/>(Triggers + Linked<br/>Services + IR)"]
    ADF --> Lake["4. ADLS / Databricks /<br/>Fabric<br/>(Medallion Delta +<br/>OneLake)"]
    Lake --> DWH["5. SQL Data Warehouse<br/>(Gold Serving Layer)"]
    DWH --> PBIModel["6. Power BI Semantic<br/>Model (Refresh + Gateway<br/>+ RLS)"]
    PBIModel --> PBIReport["7. Power BI Reports<br/>(Executive & Risk<br/>Dashboards)"]
    LA["Logic Apps Event & Alert<br/>Layer<br/>(Teams / PagerDuty /<br/>ServiceNow)"] -.->|"Monitors &<br/>Orchestrates"| ADO
    LA -.-> ADF
    LA -.-> PBIModel
```

---

## 2. Ten Cross-Service Incident Simulations

### Simulation 1: SQL Schema Change Breaks Downstream ADF & Power BI
- **Initial Alert**: Power BI semantic model refresh failed (`Column 'LegacyAccountCode' not found`) + ADF Copy activity failed (`Invalid column name`).
- **Primary Failure**: Uncoordinated breaking `ALTER TABLE` / DACPAC column rename in `EnterpriseBankingDwh` without Expand-and-Contract.
- **Downstream Symptom**: ADF sink mapping and Power BI Power Query (`M`) fail simultaneously.
- **Dependency Chain**: `SQL DWH Deployment -> ADF Copy Sink -> Power BI Semantic Model`.
- **Evidence to Collect**: `DeployReport-prod.xml`, `dbo.DeploymentAuditLog`, ADF `ADFActivityRun` error message, Power BI refresh failure detail.
- **Diagnostic Sequence**: Check `DeploymentAuditLog` for recent release -> diff `.dacpac` commit -> inspect ADF dataset schema & PBI M query.
- **Immediate Containment**: Pause affected scheduled ADF trigger and Power BI refresh to prevent alert storm.
- **Root Cause**: Column renamed directly instead of 3-phase Expand-and-Contract.
- **Recovery**: Deploy forward-fix SQL view/computed column aliasing the old column name (`LegacyAccountCode`) alongside the new column.
- **Prevention**: Enforce `SqlPackage /Action:DeployReport` review gate + contract tests in `TEST`/`SIT`.

### Simulation 2: ADF Pipeline Succeeds (`Succeeded`) But Lands Incomplete Data
- **Initial Alert**: Business reconciliation report in Power BI shows 40% drop in daily settlement totals (`SEV-1` silent data corruption).
- **Primary Failure**: Upstream SFTP/source drop arrived late; ADF `Copy` activity read an empty/partial staging folder and exited `0` (no minimum-row assertion!).
- **Downstream Symptom**: Databricks Silver/Gold jobs and Power BI refresh all report **"Succeeded"** with incomplete figures.
- **Dependency Chain**: `Source -> ADF Copy (Silent Partial) -> Databricks -> SQL DWH -> Power BI`.
- **Evidence to Collect**: ADF `ADFActivityRun` `rowsRead`/`rowsCopied` metrics, ADLS file timestamps, Databricks Delta table history (`DESCRIBE HISTORY`).
- **Diagnostic Sequence**: Query `ADFActivityRun` for `rowsCopied == 0` -> inspect source arrival timestamps -> check Delta table version row counts.
- **Immediate Containment**: Quarantine/flag incomplete Gold partition; notify Treasury Risk consumers via Logic App alert.
- **Root Cause**: Missing data-completeness gate (Write-Audit-Publish / row-count threshold check).
- **Recovery**: Re-run ADF pipeline once source file completes; overwrite/merge affected partition idempotently.
- **Prevention**: Add WAP audit assertion (`rowsCopied >= baseline_min`) before Gold publish.

### Simulation 3: Logic App Connector Authentication Expires -> Silent Alert Blindness
- **Initial Alert**: Zero `SEV-1` Teams/ServiceNow notifications fired during an overnight ADF failure; discovered manually by business users at 08:00 UTC.
- **Primary Failure**: OAuth user-consent token on Consumption Logic App `Microsoft.Web/connections` expired (90-day refresh token expiry or user password reset).
- **Downstream Symptom**: Action Group webhook returned `401 Unauthorized` silently; operations team remained unpaged.
- **Dependency Chain**: `Azure Monitor Alert -> Action Group -> Logic App -> Teams/ServiceNow`.
- **Evidence to Collect**: `AzureActivity` Action Group failures, Logic App run history (`401 Unauthenticated`), `Microsoft.Web/connections` status.
- **Diagnostic Sequence**: Inspect Logic App runs -> verify `Microsoft.Web/connections` -> test Azure Monitor Action Group secondary paging path.
- **Immediate Containment**: Trigger manual PagerDuty/Teams bridge; verify backup Action Group SMS/email receiver.
- **Root Cause**: User-based OAuth connection used in production instead of Managed Identity / Service Principal webhook.
- **Recovery**: Re-authorize connection immediately, then migrate to Logic App Standard with `ManagedServiceIdentity`.
- **Prevention**: Weekly synthetic alert canary + secondary non-Logic-App paging path in Action Groups.

### Simulation 4: Ingestion Succeeds, Semantic Model Refresh Fails (`SQL + Gateway/Capacity`)
- **Initial Alert**: Power BI scheduled refresh failed at 06:15 UTC (`Timeout expired / Memory allocation failure`).
- **Primary Failure**: Sudden 5x month-end ledger volume saturated Power BI Premium/Fabric capacity memory during VertiPaq dictionary encoding (or SQL DWH `TEMPDB` spill).
- **Downstream Symptom**: Morning Power BI executive dashboards display stale yesterday's balances despite green ADF & Databricks runs.
- **Dependency Chain**: `Databricks/ADF (High Volume) -> SQL DWH -> Power BI Refresh`.
- **Evidence to Collect**: Power BI Refresh History error, Fabric Capacity Metrics App (`CU %` / memory), SQL `sys.dm_db_resource_stats`.
- **Diagnostic Sequence**: Check Power BI error message -> inspect Capacity Metrics App for throttling/eviction -> check SQL query execution duration during refresh window.
- **Immediate Containment**: Pause non-critical workspace refreshes to free capacity memory.
- **Root Cause**: Full-table import refresh without incremental refresh partitioning + unindexed view on SQL DWH.
- **Recovery**: Run targeted partition refresh via XMLA/REST API after optimizing SQL view / scaling capacity temporarily.
- **Prevention**: Implement Power BI Incremental Refresh + capacity utilization alert at 80% CU.

### Simulation 5: Power BI Service Principal Loses Workspace Access
- **Initial Alert**: `PowerBI_prod` stage in Azure DevOps fails with `HTTP 401 Unauthorized` / `403 Forbidden` on `deployAll`.
- **Primary Failure**: Entra group membership cleanup removed `sp-ebdp-pbi-prod` from `grp-ebdp-fabric-pbi-spns` (or workspace Admin role removed during workspace audit).
- **Downstream Symptom**: CI/CD pipeline blocks all BI releases even though SQL and ADF deployed cleanly.
- **Dependency Chain**: `Azure DevOps -> Entra Group / Power BI Tenant Setting -> Deployment Pipeline API`.
- **Evidence to Collect**: Azure DevOps task log HTTP status, Entra Audit Logs (Group member removals), Power BI Activity Log.
- **Diagnostic Sequence**: Decode token claims (`aud=https://analysis.windows.net/powerbi/api`) -> check Entra group -> verify Power BI Admin Portal Tenant Setting & Workspace Access.
- **Immediate Containment**: Hold downstream PROD BI promotion; SQL/ADF remain healthy.
- **Root Cause**: Uncontrolled manual group/workspace permission edit outside Terraform/IaC governance.
- **Recovery**: Restore `sp-ebdp-pbi-prod` to `grp-ebdp-fabric-pbi-spns` and Workspace Admin role; re-run `PowerBI_prod` job.
- **Prevention**: Manage Entra security group membership via IaC/PIM with alerts on group modifications.

### Simulation 6: Key Vault Secret Rotation Breaks SQL and Logic Apps Simultaneously
- **Initial Alert**: Logic App Standard throws `403 / KeyVaultSecretNotFound`; ADF Linked Service test fails.
- **Primary Failure**: Secret version rotated in Key Vault with a **versioned URI** (`.../secrets/webhook/abc123`) pinned in App Settings, and old version was disabled immediately—or secret name changed.
- **Downstream Symptom**: Multiple services using the shared secret fail simultaneously within 15 minutes.
- **Dependency Chain**: `Key Vault Secret Version -> Logic Apps App Settings + ADF Linked Service`.
- **Evidence to Collect**: Key Vault `AuditEvent` logs in Log Analytics, Logic Apps `configreferences/appsettings` status.
- **Diagnostic Sequence**: Query `AzureDiagnostics | where ResourceType == "VAULTS"` -> inspect `OperationName` (`SecretUpdate`/`SecretDelete`) -> check versionless vs versioned URIs.
- **Immediate Containment**: Re-enable previous secret version temporarily if not compromised, or force App Service config refresh.
- **Root Cause**: Pinning versioned Key Vault URIs without automated rotation webhook or overlap window.
- **Recovery**: Use **versionless Key Vault references** (`@Microsoft.KeyVault(SecretUri=https://kv-ebdp-prod-01.vault.azure.net/secrets/ebdp-ops-webhook-url/)`) and restart/sync Logic App config.
- **Prevention**: Standardize versionless references + Event Grid `SecretNewVersionCreated` automated refresh.

### Simulation 7: Deployment Changes Environment Parameter Incorrectly (`PROD` Reads `UAT`)
- **Initial Alert**: UAT synthetic test records appear in `PROD` Power BI report (`SEV-1` data isolation breach!).
- **Primary Failure**: Variable override collision or faulty `adf/parameters/prod.parameters.json` / Power BI Deployment Rule pointed `PROD` ADF or Semantic Model to `sql-ebdp-uat-01`.
- **Downstream Symptom**: Downstream SQL DWH and Power BI show incorrect environment data with zero pipeline errors.
- **Dependency Chain**: `ADO Variable/Parameter Mistake -> ADF / Power BI -> Wrong Upstream DB`.
- **Evidence to Collect**: `ebdp-platform-bundle` artifact (`prod.parameters.json`), `powerbi-deployment-config.json`, `release-manifest.json`.
- **Diagnostic Sequence**: Inspect deployed parameter file in pipeline artifact -> compare live `PROD` ADF Linked Service & Power BI datasource parameters.
- **Immediate Containment**: Stop `PROD` ADF triggers and disable `PROD` Power BI report access immediately.
- **Root Cause**: Manual parameter edit or missing CI validation asserting `prod` configs only contain `-prod-` resource names.
- **Recovery**: Fix parameter JSON via PR, redeploy clean artifact, purge polluted `PROD` rows via PITR or compensating delete.
- **Prevention**: Add automated CI assertions (`job-adf-validation.yml`, `job-powerbi-validation.yml`) rejecting any `prod` config referencing `dev`/`test`/`sit`/`uat` strings!

### Simulation 8: Terraform Changes Network Rule -> Breaks Self-Hosted IR & Private Link
- **Initial Alert**: ADF pipelines fail with `Cannot connect to SQL Server` (`Error 40613 / Network path unreachable`) + Logic App fails reaching Storage.
- **Primary Failure**: Terraform `apply` updated `public_network_access_enabled = false` or modified NSG/Private DNS Zone link without validating private endpoint DNS resolution from SHIR/VNet.
- **Downstream Symptom**: All data movement and workflow jobs fail with connection timeouts.
- **Dependency Chain**: `Terraform Apply -> VNet/NSG/Firewall -> SHIR & Logic App -> SQL & ADLS`.
- **Evidence to Collect**: `terraform plan` / apply log, `AzureActivity`, `nslookup sql-ebdp-prod-01.database.windows.net` from VNet agent.
- **Diagnostic Sequence**: Check recent Terraform run -> test DNS resolution (`10.x.x.x` vs public IP) -> verify Private Endpoint `ConnectionState == Approved`.
- **Immediate Containment**: Halt queued data batches to avoid retry storms.
- **Root Cause**: Network rule tightened in Terraform before Private DNS Zone VNet link was verified in `SIT`/`UAT`.
- **Recovery**: Revert network TF PR and apply clean plan (after inspecting `plan` diff for zero destructive changes).
- **Prevention**: Enforce `SIT`/`UAT` Private Endpoint parity (`enable_private_endpoints = true`) and post-TF smoke connectivity tests.

### Simulation 9: PROD Release Introduces Blocking SQL Lock (`Sch-M`) -> Cascades to ADF & Logic Apps
- **Initial Alert**: Logic Apps HTTP webhook times out (`504`), ADF `StoredProcedure` activity times out after 2 hours.
- **Primary Failure**: `SqlPackage` initiated an unexpected `tmp_ms_xx` table rebuild on a 200M-row `Transactions` table because a column was inserted mid-table in `.sqlproj`.
- **Downstream Symptom**: Everything querying `dbo.Transactions` queues behind `Sch-M` / `LCK_M_S` locks; transaction log fills toward quota.
- **Dependency Chain**: `DACPAC Table Rebuild -> SQL Blocking Chain -> ADF + Logic Apps + Power BI Timeouts`.
- **Evidence to Collect**: `DeployReport-prod.xml` (`TableDataMotion` tag!), `sys.dm_exec_requests` blocking chain, `sys.dm_db_resource_stats`.
- **Diagnostic Sequence**: Query `sys.dm_exec_requests` -> identify `SqlPackage` session blocking readers -> inspect `DeployReport` for `TableDataMotion`.
- **Immediate Containment**: Assess transaction rollback cost before `KILL`ing `SqlPackage` (rollback can take as long as forward rebuild); pause incoming writers.
- **Root Cause**: Appended column in middle of `CREATE TABLE` DDL instead of at end + skipped `DeployReport` `TableDataMotion` check.
- **Recovery**: Complete or cancel rebuild cleanly; verify data integrity; if corrupted/stalled beyond SLA, execute PITR.
- **Prevention**: Automated CI gate failing PRs if `DeployReport` contains `TableDataMotion` on large tables without CAB override.

### Simulation 10: WIF Service Connection Failure Blocks All Emergency Fixes
- **Initial Alert**: Emergency hotfix PR merged to `main`, but `Deploy_Prod` fails on `AzureCLI@2` with `AADSTS700213: No matching federated identity record found`.
- **Primary Failure**: Someone renamed the Azure DevOps Service Connection (`sc-ebdp-wif-prod` -> `sc-ebdp-prod`) or recreated it without updating the Entra UAMI Federated Identity Credential `subject` claim.
- **Downstream Symptom**: Zero deployments (Terraform, DACPAC, ADF, Logic Apps, Power BI) can reach `PROD`, stalling incident recovery!
- **Dependency Chain**: `Entra FIC Subject Mismatch -> ADO Service Connection -> All PROD Deployment Stages`.
- **Evidence to Collect**: Pipeline `AzureCLI@2` error (`iss`, `sub`), `az identity federated-credential list`, Azure DevOps Audit Log (`ServiceConnection.Modified`).
- **Diagnostic Sequence**: Compare JWT `sub`/`iss` expected by ADO Service Connection dialog against `az identity federated-credential list`.
- **Immediate Containment**: Keep `PROD` workloads running; halt non-urgent merges.
- **Root Cause**: Unaudited Service Connection rename in ADO UI broke exact string match on FIC `subject`.
- **Recovery**: Update Entra FIC `--subject` to match `sc://<ORG>/<PROJECT>/<SC_NAME>` (or restore SC name), verify with `AzureCLI@2` smoke run, then deploy hotfix.
- **Prevention**: Manage Service Connections + FICs via Terraform `azuredevops` + `azurerm` providers and stream ADO Audit Logs to Log Analytics alerts!

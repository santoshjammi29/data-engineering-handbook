# Multi-Workload Deep Production Troubleshooting: ADF, SQL/DACPAC, Logic Apps, Databricks & ADO

> **Safety Legend**: Commands are tagged **`[READ-ONLY]`** or **`[MUTATING — REQUIRES APPROVAL & BACKUP]`**. Always replace `<PLACEHOLDER>` values and verify `az account show` before running against `PROD`.

---

## 1. Azure Data Factory (ADF) Production Troubleshooting

### 1.1 Complete Execution Path Verification
Whenever an ADF failure occurs, trace the full dependency chain in order rather than guessing:
```mermaid
flowchart TB
    T["1. ADF Trigger<br/>(Schedule / Tumbling /<br/>Event)"] --> P["2. Pipeline Run<br/>(Parameters + Global<br/>Params)"]
    P --> A["3. Activity Run<br/>(Copy / DataFlow /<br/>Databricks / StoredProc)"]
    A --> LS["4. Linked Service<br/>(Managed Identity / Key<br/>Vault Ref)"]
    LS --> IR["5. Integration Runtime<br/>(Azure / Managed VNet /<br/>SHIR)"]
    IR --> End["6. Source & Sink<br/>(ADLS Gen2 / Azure SQL /<br/>SFTP)"]
```

### 1.2 Timeline Checks & Diagnostic Commands
- **First 5-Minute Checks**:
  1. **Verify PROD triggers were not left `Stopped` after a deployment!** (Most common silent outage post-ARM deploy.)
  2. Open **ADF Studio → Monitor → Pipeline runs & Trigger runs** (filter by `Failed` / `Cancelled` in last 2h).
  3. Inspect **Integration Runtimes** (`Online` vs `Offline` / `NeedsAttention` for Self-Hosted IR).
- **First 15-Minute Checks**:
  1. Correlate failed `PipelineRunId` against recent Azure DevOps ARM deployments (`AzureActivity` / `az deployment group list`).
  2. Test Linked Service connectivity using **Test connection** (or check Key Vault secret versions / ADLS RBAC / SQL firewall).
  3. Inspect `globalParameters` and environment override values (`dev` URLs accidentally deployed to `prod`!).

```bash
# [READ-ONLY] 1. Check ALL PROD trigger states (catch stopped triggers immediately!)
az datafactory trigger list \
  --resource-group "<RG_PROD>" \
  --factory-name "<ADF_PROD>" \
  --query "[].{Name:name, State:properties.runtimeState, Type:properties.type}" -o table

# [READ-ONLY] 2. Check Integration Runtime node health (SHIR / Managed VNet)
az datafactory integration-runtime list \
  --resource-group "<RG_PROD>" \
  --factory-name "<ADF_PROD>" \
  --query "[].{Name:name, Type:properties.type, State:properties.state}" -o table

# [READ-ONLY] 3. Inspect failed pipeline runs in the last 4 hours
az datafactory pipeline-run query-by-factory \
  --resource-group "<RG_PROD>" \
  --factory-name "<ADF_PROD>" \
  --last-updated-after "$(date -u -v-4H +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -d '4 hours ago' +%Y-%m-%dT%H:%M:%SZ)" \
  --last-updated-before "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
  --filters operand="Status" operator="Equals" values="Failed"
```

```powershell
# [READ-ONLY] Inspect Trigger Runs & Activity errors via Az.DataFactory
Get-AzDataFactoryV2TriggerRun `
  -ResourceGroupName "<RG_PROD>" `
  -DataFactoryName "<ADF_PROD>" `
  -TriggerName "<TRIGGER_NAME>" `
  -TriggerRunStartedAfter (Get-Date).AddHours(-6) `
  -TriggerRunStartedBefore (Get-Date) | Select-Object TriggerRunId, Status, Message
```

```kusto
// [READ-ONLY] Log Analytics KQL: ADF Pipeline & Activity Failures with Error Details
ADFPipelineRun
| where TimeGenerated > ago(6h) and Status == "Failed"
| join kind=leftouter (
    ADFActivityRun
    | where TimeGenerated > ago(6h) and Status == "Failed"
    | project PipelineRunId, ActivityName, ActivityType, ErrorCode, ErrorMessage
) on PipelineRunId
| project TimeGenerated, PipelineName, RunId=PipelineRunId, ActivityName, ActivityType, ErrorCode, ErrorMessage
| order by TimeGenerated desc
```

### 1.3 Common ADF Failure Catalog & Recovery

| Failure Area | Root Cause | Containment & Recovery |
|---|---|---|
| **Trigger unexpectedly stopped** | Pre-deploy `Stop` step ran, ARM deploy failed, `Start` step skipped | `[MUTATING]` Re-run `Manage-AdfTriggers.ps1 -Action Start` after validating parameter integrity |
| **Schedule vs. Tumbling Window** | Tumbling Window stuck in `WaitingOnDependency` or concurrency limit (`maxConcurrency`) reached | Inspect upstream window dependency status; `[MUTATING]` rerun failed window slice |
| **SHIR Offline / Managed VNet** | On-prem Windows SHIR service crashed, host patched, or Managed Private Endpoint stuck in `Pending` | Restart SHIR service (`Diahost.exe`), check outbound TCP 443 to `.servicebus.windows.net`, approve Managed PE |
| **Linked Service / Key Vault / ADLS / SQL** | Key Vault secret rotated without new URI/cache refresh, missing `Storage Blob Data Contributor`, or SQL Entra user missing | Verify Managed Identity RBAC (`az role assignment list`) and Key Vault `SecretUri` |
| **Dataset schema mismatch / Data volume spike** | Upstream SQL/CSV column renamed or 10x daily volume caused DIU/memory timeout | Increase Copy DIUs/timeout or Spark cluster SKU; align schema contract; rerun slice |
| **Git collaboration branch / ARM errors** | Unmerged feature JSON, `adf_publish` stale vs `main`, missing `arm-template-parameters-definition.json` rule, global param mismatch | Export ARM deterministically via `@microsoft/azure-data-factory-utilities` from `main` |

---

## 2. SQL Server / Azure SQL DACPAC Production Troubleshooting

### 2.1 Critical Safety Principle
> [!CAUTION]
> **Never blindly "roll back" a failed DACPAC deployment by publishing an older `.dacpac`.** Older `.dacpac` files omit new tables/columns; running `SqlPackage /Action:Publish` either aborts (`SQL72014` with `BlockOnPossibleDataLoss=True`) or permanently **drops production columns and data** (`BlockOnPossibleDataLoss=False`). Use **Forward-Fix PRs**, **Expand-and-Contract**, or **Azure SQL Point-in-Time Restore (PITR)**.

### 2.2 Live SQL Diagnostic Queries (`[READ-ONLY]`)
```sql
-- 1. [READ-ONLY] Inspect Deployment Audit History (Pre/Post scripts)
SELECT TOP (20) AuditId, EnvironmentName, ReleaseVersion, Phase, ExecutedUtc
FROM dbo.DeploymentAuditLog
ORDER BY AuditId DESC;

-- 2. [READ-ONLY] Active Requests & Blocking Chains (identify head blocker)
SELECT
    r.session_id,
    r.blocking_session_id,
    r.status,
    r.wait_type,
    r.wait_time / 1000.0 AS wait_seconds,
    DB_NAME(r.database_id) AS database_name,
    SUBSTRING(qt.text, (r.statement_start_offset/2)+1,
        ((CASE r.statement_end_offset WHEN -1 THEN DATALENGTH(qt.text)
          ELSE r.statement_end_offset END - r.statement_start_offset)/2)+1) AS running_statement
FROM sys.dm_exec_requests r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) qt
WHERE r.session_id <> @@SPID
ORDER BY r.wait_time DESC;

-- 3. [READ-ONLY] Database Resource Saturation (CPU, Data IO, Log IO % in Azure SQL)
SELECT TOP (20)
    end_time,
    avg_cpu_percent,
    avg_data_io_percent,
    avg_log_write_percent,
    max_worker_percent,
    max_session_percent
FROM sys.dm_db_resource_stats
ORDER BY end_time DESC;

-- 4. [READ-ONLY] Transaction Log & Space Utilization
SELECT
    name AS file_name,
    type_desc,
    CAST(size * 8.0 / 1024 AS DECIMAL(10,2)) AS size_mb,
    CAST(FILEPROPERTY(name, 'SpaceUsed') * 8.0 / 1024 AS DECIMAL(10,2)) AS used_mb
FROM sys.database_files;

-- 5. [READ-ONLY] Query Store Regressed Queries (Post-Deploy Performance Drop)
SELECT TOP (10)
    q.query_id,
    OBJECT_NAME(q.object_id) AS object_name,
    rs.avg_duration / 1000.0 AS avg_duration_ms,
    rs.avg_logical_io_reads,
    rs.count_executions
FROM sys.query_store_runtime_stats rs
JOIN sys.query_store_plan p ON rs.plan_id = p.plan_id
JOIN sys.query_store_query q ON p.query_id = q.query_id
ORDER BY rs.avg_duration DESC;

-- 6. [READ-ONLY] Verify Entra ID & Database Permissions
SELECT dp.name, dp.type_desc, r.name AS role_name
FROM sys.database_principals dp
LEFT JOIN sys.database_role_members drm ON dp.principal_id = drm.member_principal_id
LEFT JOIN sys.database_principals r ON drm.role_principal_id = r.principal_id
WHERE dp.type IN ('E', 'X', 'S');
```

### 2.3 Common SQL / DACPAC Failure Scenarios
- **Schema Drift (`SqlPackage /Action:DriftReport`)**: Someone ran manual `ALTER PROCEDURE` in SSMS. Generate `DeployReport` + `Script`, reconcile change back into `.sqlproj` Git branch, and redeploy.
- **Invalid SQL Object / Missing Proc or Column**: Build `.sqlproj` with `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` and `Microsoft.SqlServer.Dacpacs.Azure.Master` so unresolved references fail in CI before `PROD`.
- **Deadlocks / Blocking during `SqlPackage` (`Sch-M` Lock)**: Long-running Power BI DirectQuery or ETL transaction blocks DDL `ALTER TABLE`. Use short `LOCK_TIMEOUT` in deployment windows or schedule DDL during low traffic; inspect deadlocks via Extended Events (`system_health` / `sqlserver.xml_deadlock_report`).
- **Connection Pool Exhaustion / Timeout**: App/Logic App leaks connections or heavy table rebuild (`tmp_ms_xx`) saturates `max_worker_percent`. Catch table rebuilds in `DeployReport` before `PROD`!
- **Failed Pre/Post-Deploy Script**: Must be 100% idempotent (`IF NOT EXISTS`, `MERGE`, batched `WHILE` loops). Note `Script.PostDeployment.sql` runs outside the DACPAC schema transaction unless wrapped carefully.

---

## 3. Azure Logic Apps Production Troubleshooting (Consumption & Standard)

### 3.1 Consumption vs. Standard Diagnostic Matrix

| Failure Mode | Logic Apps Consumption (Multi-Tenant ARM) | Logic Apps Standard (Single-Tenant App Service) |
|---|---|---|
| **Connector Auth / Expired OAuth** | Inspect `Microsoft.Web/connections` status (`Unauthenticated`); re-authorize OAuth consent or migrate to Managed Identity. | Check `connections.json` (`managedApiConnections` vs `serviceProviderConnections`) and verify Logic App `principalId` is in the API Connection `accessPolicies`. |
| **Key Vault Reference Failure** | ARM parameter resolution failed at deploy time (`KeyVaultSecretNotFound`). | App Settings blade (`configreferences/appsettings`) shows `AccessDenied` — grant Logic App MI **`Key Vault Secrets User`**. |
| **HTTP 401 / 403 / 429 / 500** | Check target API rate limit (`Retry-After` header), configure exponential `retryPolicy`, handle 401 token refresh. | Same + check App Service Plan CPU/Memory saturation (`WS1`/`WS2` scale-out) and VNet outbound NAT/Private DNS. |
| **Poison Message / Dead-Letter** | Inspect failed trigger/run inputs; configure Service Bus Dead-Letter Queue (DLQ) & separate replay workflow. | Check `host.json` `Runtime.Backend` concurrency (`maximumWaitingRuns`) and peek-lock timeouts. |
| **Deployment ZIP / Slot / `connections.json`** | `Complete` mode or missing parameters overwrote API connections. | Missing `@appsetting(...)` key on target slot, missing `WEBSITE_CONTENTOVERVNET=1` on VNet-locked storage, or slot-sticky settings swapped accidentally. |

```bash
# [READ-ONLY] Check Logic App Standard Key Vault references & App Settings health
az rest --method get \
  --uri "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_PROD>/providers/Microsoft.Web/sites/<LOGICAPP_NAME>/config/configreferences/appsettings?api-version=2023-12-01" \
  --query "value[].{Setting:name, Status:properties.status, Details:properties.details}" -o table

# [READ-ONLY] List recent Consumption workflow runs (failed)
az rest --method get \
  --uri "https://management.azure.com/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_PROD>/providers/Microsoft.Logic/workflows/<WORKFLOW_NAME>/runs?api-version=2016-06-01&%24filter=status%20eq%20'Failed'" \
  --query "value[0:10].{RunId:name, Status:properties.status, StartTime:properties.startTime, Error:properties.error}" -o table
```

```kusto
// [READ-ONLY] KQL: Logic Apps Standard Errors in Application Insights / AppServiceLogs
AppExceptions
| where TimeGenerated > ago(6h)
| where CloudRoleName contains "logic-ebdp-prod"
| project TimeGenerated, OperationName, ProblemId, OuterMessage, InnermostMessage
| order by TimeGenerated desc
```

---

## 4. Databricks, Fabric, Azure DevOps & Azure Monitor Quick Triage

- **Databricks**: Check Lakeflow Job run output (`run_as` Service Principal Unity Catalog grants), Driver OOM / shuffle spill (`spark_memory_management_spill_diagram`), and `databricks bundle validate -t prod` drift.
- **Microsoft Fabric**: Check Deployment Pipeline history, Deployment Rules binding (`DEV` vs `PROD` SQL/OneLake endpoints), and Capacity Metrics throttling (see [Module 14](../14_powerbi_fabric_cicd_and_production_support/README.md)).
- **Azure DevOps Pipelines**: Check `Hosted` vs `Private VNet` agent pool queue/offline status (`Runbook 08`), WIF `AADSTS700213` service connection errors (`Runbook 09`), and Environment check timeouts (Business Hours / ServiceNow gate).
- **Azure Monitor**: Always check **Azure Service Health** (`Microsoft.ResourceHealth/events`) first when multiple unrelated services fail simultaneously in one region (`Runbook 16`).

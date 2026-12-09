# Power BI & Fabric Production Incident Playbooks (20 Scenarios)

> **Tools Covered**: Power BI Service Refresh History, On-Premises/VNet Gateway Management, Power BI Activity Logs, Microsoft Fabric Capacity Metrics App, DAX Studio, Tabular Editor, Performance Analyzer, XMLA Endpoint, Power BI REST API, and Log Analytics (when workspace Log Analytics integration is configured).

---

## 1. Power BI Production Troubleshooting Decision Tree

```mermaid
flowchart TD
    Start["Report or Dashboard Failure"] --> Q1{"Is the report<br/>accessible?"}
    Q1 -->|"No: 403 / Workspace / Capacity Error"| A1["Check Workspace RBAC, App Audience,<br/>RLS Membership & Capacity State"]
    Q1 -->|"Yes"| Q2{"Is the semantic<br/>model refreshed?"}
    Q2 -->|"No: Refresh Failed / Stale"| Q3{"Is the data source<br/>reachable?"}
    Q2 -->|"Yes: Data Fresh"| A2["Check Visual Filters,<br/>RLS Rules, DAX Measure<br/>Logic & Performance<br/>Analyzer"]
    Q3 -->|"No: Timeout / Firewall / Gateway"| Q4{"Is the gateway<br/>healthy?"}
    Q3 -->|"Yes: Auth / Schema Error"| A3["Check Source<br/>Credentials, M<br/>Parameters, SQL Schema<br/>Drift & Capacity Memory"]
    Q4 -->|"No"| A4["Inspect On-Prem / VNet<br/>Gateway Cluster, Service<br/>Restart & Outbound TCP<br/>443"]
    Q4 -->|"Yes"| A5["Check Refresh History,<br/>Gateway Datasource<br/>Credentials & Capacity<br/>Throttling"]
```

---

## 2. Twenty Power BI Production Incident Playbooks

| # | Incident Scenario | Primary Symptoms | Diagnostic Tool / API Check | Root Cause & Recovery |
|---|---|---|---|---|
| **1** | **Semantic model refresh failure** | Scheduled refresh red `X` (`Column not found`, `Timeout`, `Cancellation`) | `GET /datasets/{id}/refreshes?$top=5` + Refresh History detail | Fix upstream SQL/ADF schema mismatch or M parameter; re-trigger refresh via REST API. |
| **2** | **Report not loading** | Spinner hangs or *"Couldn't load the data for this visual"* | Browser DevTools + Performance Analyzer + Capacity Metrics | Often expired datasource OAuth, SQL firewall block (DirectQuery), or visual DAX timeout. |
| **3** | **Incorrect report data** | Numbers mismatch SQL DWH Gold totals | Run DAX query from Performance Analyzer in **DAX Studio** vs SQL DWH | Check stale partition, incomplete ADF load, M `Table.Buffer` bug, or wrong deployment rule pointing to `UAT`! |
| **4** | **Gateway offline** | *"DM_GWPipeline_Client_GatewayUnreachable"* | Power BI **Manage connections and gateways** + `Get-DataGatewayCluster` | Restart On-Premises Data Gateway Windows service (`PBIEgwService`); fail over to secondary cluster node. |
| **5** | **Gateway authentication failure** | *"Invalid connection credentials"* on gateway datasource | Test connection in Gateway Cluster UI + check Service Account password/Kerberos SPN | Update expired AD/SQL credential or Entra Service Principal secret in Key Vault/Gateway config. |
| **6** | **Data source credential failure** | *"The credentials provided for the SQL source are invalid"* after deployment | `GET /datasets/{id}/datasources` | Deployment created new model binding without credentials; rebind OAuth/SP credentials via Portal or REST `UpdateDatasources`. |
| **7** | **RLS returning incorrect results** | Users see empty visuals (`0` rows) or see **other regions' data**! | Power BI Service **Test as role** + DAX Studio `EffectiveUserName` | User assigned `Member`/`Contributor` in workspace (bypasses RLS—must be **`Viewer`** only!), or wrong bidirectional cross-filter on RLS bridge table. |
| **8** | **Workspace deployment failure** | Deployment Pipeline `deployAll` fails mid-promotion | `GET /pipelines/{id}/operations/{opId}` | Broken dependency order, missing capacity assignment on target workspace, or unmanaged manual edit conflict. |
| **9** | **Service principal authentication failure** | `401 Unauthorized` in Azure DevOps `PowerBI_*` stage | Check Entra App / UAMI sign-in logs (`SigninLogs`) & token `aud` | Confirm Entra Security Group is enabled in Tenant Settings and token uses resource `https://analysis.windows.net/powerbi/api`. |
| **10** | **API permission error (`403`)** | `403 Forbidden` on `deployAll` or `refreshes` | Check Pipeline Admins + Workspace Access + Tenant Settings | Grant SP **Admin** on Deployment Pipeline AND **Admin/Member** on both source & target workspaces. |
| **11** | **XMLA connection failure** | Tabular Editor / SSMS fails connecting to `powerbi://...` | Capacity Settings → **XMLA Endpoint** (`Read Write`) | Enable XMLA Read/Write on Fabric/Premium capacity; verify workspace is actually assigned to Premium/Fabric capacity (not Pro Shared!). |
| **12** | **Capacity throttling / Interactive delay** | All workspace reports slow down (`429` / `CapacityExceeded`) | **Microsoft Fabric Capacity Metrics App** (Overload / Throttling tab) | Identify top offending semantic model/DAX query; pause heavy ad-hoc refreshes, optimize DAX, or autoscale/upgrade SKU (`F16 -> F32`). |
| **13** | **Memory exhaustion (`CommandCanceled`)** | *"There's not enough memory to complete this operation"* | DAX Studio **VertiPaq Analyzer** (column cardinality & dictionary size) | Drop high-cardinality unused GUID/timestamp columns, split `DateTime` into `Date` + `Time`, disable Auto Date/Time, switch large tables to Incremental Refresh or Direct Lake. |
| **14** | **Long-running DAX query** | Visual spins 45+ seconds or times out (>225s interactive limit) | **DAX Studio Server Timings** (Storage Engine `SE` vs Formula Engine `FE` + `CallbackDataID`) | Rewrite `FILTER(AllTable, ...)` to `CALCULATETABLE` / column predicates; eliminate `FE` row-by-row callbacks. |
| **15** | **Slow visuals** | Report page takes >15s to render despite fast DAX | Power BI **Performance Analyzer** (`DAX Query` vs `Visual Display` vs `Other`) | Reduce visuals per page (<8), remove high-row matrix unaggregated tables, disable unused visual cross-filtering. |
| **16** | **DirectQuery performance issues** | DirectQuery visuals saturate Azure SQL CPU (`100%`) | Azure SQL `sys.dm_exec_requests` + Query Store + Performance Analyzer | Add SQL columnstore/covering indexes, enable **Query Reduction** ("Apply" buttons on slicers), or move to Import/Direct Lake/Aggregations. |
| **17** | **Incremental refresh problems** | Full table refreshes instead of partitions, or recent days missing | Connect SSMS/Tabular Editor via XMLA -> inspect `Partitions` & `RangeStart`/`RangeEnd` | Ensure `RangeStart`/`RangeEnd` are folded natively (`View Native Query`); verify `Deployment Rules` didn't corrupt partition policy; refresh specific partitions via XMLA. |
| **18** | **Data model mismatch** | Report visuals break with *"Field not found"* after model deploy | Diff `.tmdl` model vs `Report/*.json` in Git PR | Coordinate `.SemanticModel` + `.Report` deployments; never rename published measure/column names without updating dependent thin reports. |
| **19** | **Deployment pipeline parameter mismatch** | `PROD` semantic model refreshes from `UAT` SQL database! | Inspect `SqlServerFqdn` parameter via `GET /datasets/{id}/parameters` | Fix **Deployment Rules** in Deployment Pipeline and add CI validation check in `job-powerbi-validation.yml`. |
| **20** | **Fabric workspace deployment failure** | Lakehouse shortcut / Notebook / Semantic Model fails promoting in Fabric | Fabric Deployment History + `POST /v1/deploymentPipelines/{id}/deploy` response | Verify OneLake Shortcut target ADLS permissions, capacity availability, and item dependency order (Lakehouse before Direct Lake Semantic Model). |

---

## 3. Diagnostic REST & Log Analytics Snippets

```bash
# [READ-ONLY] Check Power BI Semantic Model Refresh History & Failure Details
PBI_TOKEN=$(az account get-access-token --resource https://analysis.windows.net/powerbi/api --query accessToken -o tsv)
curl -fsS -H "Authorization: Bearer ${PBI_TOKEN}" \
  "https://api.powerbi.com/v1.0/myorg/groups/<WORKSPACE_ID>/datasets/<DATASET_ID>/refreshes?%24top=5" | jq .
```

```kusto
// [READ-ONLY] Log Analytics KQL (when Power BI / Analysis Services Diagnostic Settings are enabled)
PowerBIDatasetsWorkspace
| where TimeGenerated > ago(6h)
| where OperationName in ("QueryEnd", "Error") and DurationMs > 10000
| project TimeGenerated, WorkspaceName, DatasetName, OperationName, DurationMs, StatusCode, EventText
| order by DurationMs desc
```

---

## 4. Power BI Deployment & Production Support Interview Questions

1. **Q: A Power BI report in `PROD` shows `UAT` test figures right after a release, even though Azure DevOps reported green. How do you triage and prevent this?**
   - *Model Answer*: Query `GET /datasets/{id}/parameters` to inspect live `SqlServerFqdn` / `SqlDatabaseName`. Check Deployment Rules in the Deployment Pipeline (rules only apply when configured *before* deployment or via post-deploy `UpdateParameters` API). Contain by disabling `PROD` report access, fix parameter rule, trigger full refresh, and add an automated post-deploy smoke assertion verifying `ServerName` metadata equals `prod`.
2. **Q: Why do Workspace `Members` or `Contributors` bypass Power BI Row-Level Security (RLS), and how do you enforce RLS safely in production?**
   - *Model Answer*: In Power BI, RLS restricts **only** users with the **`Viewer`** workspace role (or Power BI App audiences). Anyone with `Admin`, `Member`, or `Contributor` workspace permissions can edit datasets and inherently sees all rows. Production workspaces restrict engineers to `Viewer` (or zero workspace access via Power BI App distribution), leaving `Admin` strictly for the CI/CD Service Principal / break-glass PIM group.
3. **Q: How do you deploy a new DAX measure to a 10 GB Incremental Refresh semantic model in `PROD` without wiping 5 years of historical partitions?**
   - *Model Answer*: Do **not** overwrite via `.pbix` upload (`POST /imports`). Deploy metadata-only via **XMLA Endpoint** (Tabular Editor CLI omitting `-P` partition overwrite, or `ALM Toolkit` / `fabric-cicd` metadata sync), then run a targeted partition refresh only on the impacted table/partition via REST Enhanced Refresh API (`objects: [{ table, partition }]`).
4. **Q: Your Power BI Service Principal `deployAll` call fails with `401`/`403` after working last week. What are your first 4 checks?**
   - *Model Answer*: (1) Verify Entra Security Group membership (`grp-ebdp-fabric-pbi-spns`) and Tenant Setting *"Service principals can use Fabric/Power BI APIs"*; (2) Check Service Principal **Admin** role on the Deployment Pipeline AND **Admin/Member** on both source & target workspaces; (3) Confirm WIF/App credential hasn't expired (`AADSTS7000215` / `AADSTS700213`); (4) Verify target workspace is assigned to an active Premium/Fabric capacity.

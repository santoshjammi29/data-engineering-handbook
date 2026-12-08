# DORA Metrics & Cloud FinOps Engineering Playbook

## 1. Measuring Engineering Delivery with DORA Metrics

Platform Engineering leaders track the four **DORA (DevOps Research and Assessment)** metrics across all Azure DevOps pipelines to balance **delivery velocity** with **production stability**:

| Metric | Definition | Elite Target | High Target | Azure DevOps / Monitor Signal |
|---|---|---|---|---|
| **Deployment Frequency (DF)** | How often `PROD` deployments succeed | On-demand (multiple per day) | Weekly to monthly | Count of successful `Deploy_PROD` stage runs per week |
| **Lead Time for Changes (LTFC)** | Commit timestamp -> successful `PROD` deployment | Under 1 hour | 1 day to 1 week | `PROD stage finishTime - PR merge commit timestamp` |
| **Change Failure Rate (CFR)** | % of `PROD` deployments causing a SEV-1/SEV-2 incident or rollback | `0% – 5%` | `5% – 10%` | Rollback / hotfix releases divided by total `PROD` deployments |
| **Time to Restore Service (MTTR)** | Incident detection -> `PROD` service restored | Under 1 hour | Under 1 day | `Incident ResolvedAt - Incident DetectedAt` (Azure Monitor / ITSM) |

### Sample KQL Query (Azure Monitor / Log Analytics — Pipeline Failure & Duration Telemetry)

```kql
// Track Azure DevOps / Data Platform pipeline reliability and duration p95 over 30 days
AzureDiagnostics
| where TimeGenerated > ago(30d)
| where ResourceProvider == "MICROSOFT.DATAFACTORY" or Category == "PipelineRuns"
| summarize
    TotalRuns = count(),
    FailedRuns = countif(status_s == "Failed"),
    SuccessRatePct = round(100.0 * countif(status_s == "Succeeded") / count(), 2),
    P95DurationMinutes = percentile(datetime_diff('minute', end_t, start_t), 95)
    by bin(TimeGenerated, 1d), factoryName_s
| order by TimeGenerated desc
```

---

## 2. Cloud FinOps Governance & Chargeback Architecture

### 2.1 Mandatory Azure Policy Tagging Standard
Every Terraform module, Bicep template, and Databricks cluster must carry four immutable governance tags enforced via **Azure Policy (`Require a tag on resources`)**:
- `CostCenter`: Financial allocation code (e.g., `CC-4102-DATA`)
- `Domain`: Business domain (`retail`, `payments`, `risk`)
- `Environment`: `dev` | `test` | `sit` | `uat` | `prod`
- `Owner`: Owning squad distribution email

### 2.2 Databricks System Tables FinOps Query (`system.billing.usage`)
Track DBU consumption by environment, SKU, and owning tag directly inside Unity Catalog:

```sql
-- Daily DBU & Estimated Cost Attribution by Environment and Job Tag (Last 30 Days)
SELECT
    DATE(usage_date) AS usage_day,
    COALESCE(custom_tags['Environment'], 'untagged') AS environment,
    COALESCE(custom_tags['Domain'], 'untagged') AS domain,
    sku_name,
    ROUND(SUM(usage_quantity), 2) AS total_dbus
FROM system.billing.usage
WHERE usage_date >= DATE_SUB(CURRENT_DATE(), 30)
GROUP BY 1, 2, 3, 4
ORDER BY usage_day DESC, total_dbus DESC;
```

### 2.3 High-ROI Azure Data Platform FinOps Levers
1. **Non-Prod Auto-Pause & Schedule Scaling**: Shut down `DEV`/`TEST`/`SIT` Fabric Capacities (`F-SKUs`), Azure SQL Serverless databases, and Databricks SQL Warehouses outside business hours (saves ~65% compute hours).
2. **AKS Spot Pools + Cluster Autoscaler**: Run stateless ingestion workers and Spark executors on Spot VM node pools with PodDisruptionBudgets and graceful decommissioning.
3. **ADLS Gen2 Lifecycle Policies**: Transition Bronze raw landing files to `Cool` after 30 days and `Archive` after 180 days; enforce `VACUUM` retention policies on Delta Lake tables.
4. **Log Analytics Ingestion Caps & Transformation**: Filter verbose debug logs at the Data Collection Rule (DCR) ingestion stage to avoid runaway SIEM/monitoring bills.

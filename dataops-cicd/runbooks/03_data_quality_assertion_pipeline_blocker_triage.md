# 🚨 Production Runbook 03: Data Quality Assertion Pipeline Blocker & Circuit Breaker Triage

> **Incident Severity**: `SEV-2`  
> **Domain**: Data Quality Observability & Pipeline Orchestration  
> **Target Systems**: Azure Data Factory (ADF), Databricks Lakeflow / DLT, Great Expectations, Soda Core, Apache Airflow  
> **Objective**: Triage halted data pipelines triggered by quality assertion circuit breakers without allowing corrupted records to pollute curated Gold tables or Power BI semantic models.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert: Pipeline Halted by<br/>Quality Assertion Circuit Breaker"] --> InspectGate["Step 1: Inspect Failed Expectation<br/>and Quarantine Metrics"]
    InspectGate --> FailureScope{"Violation Type?"}

    FailureScope -->|"Primary Key Duplicate or Null Spike"| Quarantine["Route Bad Batch to Quarantine Table<br/>Keep Gold Untouched"]
    FailureScope -->|"Schema Contract Break"| CheckUpstream["Check Upstream Source<br/>DDL / API Change"]
    FailureScope -->|"Benign Volume / Seasonality Variance"| TuneThreshold["Evaluate 14-Day IQR<br/>Baseline and Override Safely"]

    Quarantine --> NotifyOwner["Notify Data Product<br/>Owner and Upstream Team"]
    CheckUpstream --> FixContract["Coordinate Upstream<br/>Contract Fix or Adapter"]
    TuneThreshold --> ResumePipeline["Re-Run Pipeline After<br/>Gate Calibration"]
```

---

## 1. Incident Description

Modern Medallion pipelines enforce **Write-Audit-Publish (WAP)** or **Circuit Breaker** quality gates between Silver staging and Gold publishing. When an automated assertion (e.g., Great Expectations, Soda Core, DLT `@dlt.expect_or_fail`, or an ADF validation stored procedure) detects a contract breach—such as `NULL` primary keys, duplicate business keys, broken foreign keys, or sudden metric collapse—the pipeline intentionally **fails closed**.

While failing closed prevents silent dashboard corruption, it stalls downstream SLA delivery for Finance, Risk, or Regulatory reporting until engineers diagnose whether the failure stems from genuine upstream corruption, a breaking schema change, or an overly rigid static threshold.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Regulatory or Tier-1 customer-facing Gold dataset missed SLA window OR corrupted records bypassed the gate into Production Gold / Power BI. | 15 minutes | PagerDuty + Data Steward + `#platform-incidents` |
| **`SEV-2` (High)** | Circuit breaker cleanly isolated bad data in staging/quarantine, blocking daily Gold refresh SLA. | 30 minutes | `#dataops-alerts` + Domain Data Owner |
| **`SEV-3` (Medium)** | Non-critical warning assertion (`expect_or_drop` / soft warning) logged elevated quarantine percentage (< 1%). | 4 hours | Automated Teams/Slack digest |

---

## 3. Symptoms

- Azure Data Factory pipeline activity (`DatabricksNotebook`, `SqlServerStoredProcedure`, or `Web` validation check) terminates with `QualityAssertionError` or `CircuitBreakerTripped`.
- Databricks DLT / Lakeflow Jobs show status `FAILED` on `@dlt.expect_or_fail("valid_order_id", "order_id IS NOT NULL")`.
- Airflow task logs report `AirflowFailException: Quality Assertion Failed`.
- Power BI Direct Lake / Semantic Model refresh stays at yesterday's snapshot frame because the publish step was skipped.

---

## 4. Immediate Containment

1. **Do NOT Bypass Quality Gates Blindly**: Never disable `expect_or_fail` or force-promote staging tables to Gold just to clear an SLA alert.
2. **Verify Gold Isolation**: Confirm the target Gold Delta/SQL table timestamp and transaction version (`DESCRIBE HISTORY`) have **not** been updated with the failing batch.
3. **Quarantine Corrupt Rows (If Partial Batch Is Valid)**: Confirm invalid rows are captured in `quarantine.*` with `batch_id`, `failed_rule`, and `ingested_at` metadata for replay after repair.
4. **Communicate SLA Delay**: Post an early status update to downstream BI/reporting consumers indicating Gold data remains consistent as of the previous valid batch.

---

## 5. Diagnostic Commands

### Bash (Inspect Airflow / Great Expectations / Soda Logs)
```bash
# Query Airflow task logs for assertion failure details
airflow tasks logs <DAG_ID> <TASK_ID> <EXECUTION_DATE> | grep -E "QualityAssertionError|Validation Failed|CircuitBreaker"

# Inspect Soda Core scan JSON report
jq '.checks[] | select(.outcome != "pass") | {name: .name, outcome: .outcome, metrics: .metrics}' ./artifacts/soda_scan_result.json
```

### Azure CLI (Inspect ADF Failed Activity & Databricks Job Run Output)
```bash
# 1. Inspect failed ADF pipeline activity run error message
az datafactory activity-run query-by-pipeline-run \
  --resource-group "<RG_NAME>" \
  --factory-name "<ADF_NAME>" \
  --run-id "<ADF_PIPELINE_RUN_ID>" \
  --last-updated-after "2026-11-30T00:00:00Z" \
  --last-updated-before "2026-12-01T23:59:59Z" \
  --query "value[?status=='Failed'].{Activity:activityName, Error:error.message}" \
  -o table

# 2. Fetch Databricks job run error via Databricks CLI
databricks jobs get-run-output --run-id "<DATABRICKS_RUN_ID>" -o json
```

### SQL (Inspect Quarantine Table & Verify Gold Table Version)
```sql
-- 1. Check quarantine counts by failure reason for the latest batch (Databricks SQL / T-SQL)
SELECT
    batch_id,
    failed_rule,
    COUNT(*) AS rejected_rows,
    MIN(ingested_at) AS first_seen,
    MAX(ingested_at) AS last_seen
FROM prod_catalog.quarantine.orders_rejected
WHERE ingested_at >= DATEADD(hour, -24, GETUTCDATE())
GROUP BY batch_id, failed_rule
ORDER BY rejected_rows DESC;

-- 2. Verify Production Gold Delta table was NOT polluted (Databricks SQL)
DESCRIBE HISTORY prod_catalog.gold.fact_orders LIMIT 5;
```

### PowerShell (Check ADF Triggered Validation Runs)
```powershell
Get-AzDataFactoryV2ActivityRun `
  -ResourceGroupName "<RG_NAME>" `
  -DataFactoryName "<ADF_NAME>" `
  -PipelineRunId "<ADF_PIPELINE_RUN_ID>" `
  -RunStartedAfter (Get-Date).AddHours(-12) `
  -RunStartedBefore (Get-Date) |
  Where-Object { $_.Status -eq "Failed" } |
  Select-Object ActivityName, Error
```

---

## 6. Logs and Telemetry to Inspect

- **Databricks Lakehouse Monitoring / DLT Event Log**:
  ```sql
  SELECT timestamp, details:flow_progress.data_quality.expectations
  FROM event_log("<DLT_PIPELINE_ID>")
  WHERE event_type = 'flow_progress'
  ORDER BY timestamp DESC
  LIMIT 20;
  ```
- **Log Analytics (`ADFActivityRun` / `DatabricksJobs`)**: Correlate upstream ingestion job completion times with the failing quality assertion to check for truncated or partial upstream extraction.
- **OpenLineage / Purview Lineage Graph**: Trace which upstream table or Kafka topic emitted the malformed schema or null key.

---

## 7. Root Cause Possibilities

1. **Upstream Partial Extract / Truncated File**: Upstream ERP/API export timed out mid-batch, causing a 90% row-count drop that tripped a volume circuit breaker.
2. **Upstream Schema Evolution Without Contract Notice**: A source column was renamed or changed type (e.g., `DECIMAL` to `STRING` with currency symbols), failing Silver cast/null checks.
3. **Duplicate CDC / Replay Ingestion**: Upstream Kafka/Debezium or ADF watermark reset re-ingested yesterday's partition without idempotent `MERGE` deduplication, tripping uniqueness assertions.
4. **Holiday / Weekend False Positive**: Static minimum row-count check failed during a bank holiday when legitimate transaction volume dropped.

---

## 8. Recovery Steps

### Case A: Upstream Partial File or Broken Source Data
1. Confirm with the upstream producer whether a clean re-extract has landed in Bronze/ADLS Gen2.
2. Clean or isolate the corrupt staging batch (`prod_catalog.staging.orders_branch` or quarantine table).
3. Re-trigger the pipeline idempotently for the affected `batch_id` / `business_date`.

### Case B: Localized Poison-Pill Records (< 0.5% Non-Critical or Approved Quarantine)
1. Route failing records to `prod_catalog.quarantine.orders_rejected` with full audit metadata:
   ```python
   # PySpark circuit-breaker split: isolate bad rows, pass valid rows only if threshold permits
   from pyspark.sql import functions as F

   bad_rows = df.filter(F.col("order_id").isNull())
   good_rows = df.filter(F.col("order_id").isNotNull())

   bad_ratio = bad_rows.count() / max(df.count(), 1)
   if bad_ratio > 0.005:  # Hard ceiling: 0.5% bad rows trips circuit breaker
       bad_rows.write.mode("append").saveAsTable("prod_catalog.quarantine.orders_rejected")
       raise ValueError(f"Circuit Breaker Tripped: {bad_ratio:.2%} null order_id")
   ```
2. Once upstream fixes the source records, run the quarantine replay notebook to merge corrected rows into Silver and Gold.

### Case C: Benign Volume / Seasonality False Positive
1. Verify source system confirms zero operational outages and low volume is expected (e.g., bank holiday).
2. Update the expectation rule in Git to use a 14-day IQR or day-of-week-aware statistical baseline, deploy via CI/CD, and re-run the pipeline.

---

## 9. Validation Steps

- [ ] Confirm `prod_catalog.gold.*` or SQL target table passes 100% of Great Expectations / Soda / DLT constraints.
- [ ] Verify quarantined records are logged with `batch_id` and `failed_rule` and zero poison-pill rows exist in Gold.
- [ ] Confirm downstream Power BI Direct Lake / Semantic Model refresh succeeds and reflects current `business_date`.

---

## 10. Prevention Measures

- **Shift-Left Data Contracts**: Enforce schema contracts (JSON Schema / Avro / Protobuf / SQL constraints) at ingestion boundaries before Silver transformations.
- **Idempotent Watermark & `MERGE INTO`**: Guarantee re-runs cannot create duplicate primary keys on replay.
- **Quarantine Replay Automation**: Maintain an automated replay job that re-validates corrected quarantine records once upstream patches arrive.
- **Statistical Baselines**: Replace hardcoded `row_count > N` checks with day-of-week IQR / 3-sigma detectors.

---

## 11. Escalation Criteria

- Escalate to **Data Governance Lead & Incident Commander (`SEV-1`)** if:
  - Corrupt or duplicate financial/regulatory data reached Production Gold tables.
  - Upstream source team cannot provide a clean re-extract within 2 hours of SLA breach.
  - More than 5% of daily transactions fail validation checks simultaneously.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Data Quality Circuit Breaker Incident
- **Incident ID**: INC-YYYY-XXXX
- **Pipeline / Dataset**: `<pipeline_name> / <table_name>`
- **Failed Rule**: `<expectation_name>`
- **Quarantined Row Count**: `<count> (<percentage>%)`
- **Root Cause**: [Upstream corruption / Unannounced schema change / Duplicate replay / Static threshold]
- **Gold Impact**: [Zero leak (contained in staging) / Remediated via Time Travel]
- **Action Items**:
  1. [ ] Register formal data contract alert with upstream producer.
  2. [ ] Add automated quarantine replay test for this failure mode.
```

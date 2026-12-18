# Step 04 (`L3–L4` Senior → SRE Lead): Production Deployments, Rollbacks & SEV-1 Incident Triage

> **Mastery Level**: `L3–L4` Senior DataOps / Platform Reliability Engineer | **Estimated Time**: 120 mins  
> **Prerequisites**: [Step 03: CI/CD Delivery — GitHub Actions, DABs & dbt](03-cicd-github-actions-dabs-and-dbt.md)  
> **Navigation**: [← Step 03](03-cicd-github-actions-dabs-and-dbt.md) · [Guide Index](README.md) · [Next: Step 05 DevSecOps & Security →](05-devsecops-and-lakehouse-security.md)

---

## 1. Mental Model: Deployments Are Controlled Risk, Not Faith

Deploying a web app and deploying a **stateful data platform** are fundamentally different:
- Rolling back a stateless container takes 30 seconds.
- Rolling back a **corrupted Gold financial table**, a **partially applied SQL `ALTER TABLE`**, or a **poisoned downstream Power BI semantic model** requires intentional release architecture built **before** an outage ever happens.

Production reliability rests on three pillars:
1. **Safe Release Patterns** (5-environment gates, Write-Audit-Publish, Expand-Contract schema evolution).
2. **Disciplined 12-Step Incident Triage** (`[READ-ONLY]` diagnosis before `[MUTATING]` recovery).
3. **Pre-Rehearsed Rollback Playbooks** (Delta Time Travel, DACPAC forward-fix/PITR, GitOps revert).

---

## 2. Production Release Safety Patterns

### 2.1 The Write-Audit-Publish (WAP) Pattern for Lakehouse Tables
Never write untested transformation output directly into a live `prod_catalog.gold` table:
1. **Write**: Compute new batch into an isolated staging table or Iceberg/Delta branch (`gold.fct_orders__staging_run_482`).
2. **Audit**: Run automated data quality gates (row-count anomaly check within ±20% of 14-day baseline, zero null primary keys, financial balance reconciliation `SUM(debits) == SUM(credits)`).
3. **Publish (or Quarantine)**:
   - If all assertions pass → atomically swap / `MERGE` / fast-forward into `prod_catalog.gold.fct_orders`.
   - If any assertion fails → route bad records to a quarantine table, halt downstream BI refresh, and page on-call.

### 2.2 Zero-Downtime Database Schema Changes (Expand-and-Contract)
Never drop or rename a column in a single release while live Spark jobs or BI queries still read it:
1. **Expand (Release 1)**: Add the new column (`customer_segment_v2`), backfill data, and dual-write both old and new columns.
2. **Migrate (Release 2)**: Update all downstream pipelines, dbt models, and dashboards to read `customer_segment_v2`.
3. **Contract (Release 3)**: Verify zero reads against the old column in `system.access.audit` / Query Store, then drop the legacy column.

### 2.3 Mandatory Pre-PROD Release Checklist
- [ ] **Branch Control**: Artifact was built exclusively from protected `main` or `release/*`.
- [ ] **Artifact Integrity**: `sha256sum -c` and Cosign signature verified against build provenance.
- [ ] **Exclusive Lock**: Concurrency lock enabled so no two releases mutate `PROD` simultaneously.
- [ ] **CAB / Peer Approval**: Approver is different from the PR author (Separation of Duties).
- [ ] **Rollback Verified**: Exact rollback target (`Delta version`, `Docker @sha256`, `Git commit SHA`, or `SQL PITR timestamp`) recorded in the release ticket.

> **Repo Deep Dive**: See [Module 07: Release Management & WAP](../../modules/07_release_management_and_production_ops/README.md) and [Lab 14: Approvals, Locks & ServiceNow](../../exercises/lab_14_approvals_locks_servicenow.md).

---

## 3. The 12-Step Production Incident Response Methodology

When a `SEV-1` or `SEV-2` alert fires, follow this exact sequence so you never make an outage worse under pressure:

```mermaid
flowchart TD
    S1["1. Detect & Acknowledge<br/>(PagerDuty / Azure Monitor)"] --> S2["2. Classify Severity<br/>(SEV-1 vs SEV-2 vs SEV-3)"]
    S2 --> S3["3. Identify Blast Radius<br/>(Workload + Env + Downstream BI)"]
    S3 --> S4["4. Correlate Recent Changes<br/>(Last Deploy, PR SHA, Infra Diff)"]
    S4 --> S5["5. Isolate Failed Layer<br/>(Auth, Network, Schema, Skew, Quota)"]
    S5 --> S6["6. Collect Forensic Evidence<br/>(RunId, CorrelationId, UTC Window)"]
    S6 --> S7["7. Contain Impact<br/>(Pause Triggers / Halt Downstream)"]
    S7 --> S8["8. Confirm Root Cause<br/>(Separate Symptom from Cause)"]
    S8 --> S9["9. Execute Recovery / Rollback<br/>(Delta Restore, Revert, Forward-Fix)"]
    S9 --> S10["10. Validate End-to-End<br/>(Row Counts + Smoke Tests + BI)"]
    S10 --> S11["11. Monitor Stability<br/>(KQL Watchdog + SLA Burn Rate)"]
    S11 --> S12["12. Blameless Post-Mortem<br/>(48h RCA + Automated CI Guardrail)"]
```

### Mandatory Production Safety Rule: `[READ-ONLY]` vs. `[MUTATING]`
> [!CAUTION]
> - **`[READ-ONLY]` commands** inspect logs, metrics, and table history safely without altering state. Always run these first.
> - **`[MUTATING]` commands** pause triggers, restore Delta tables, force-unlock state, or fail over databases. **Never** run a `[MUTATING]` command in `PROD` without: (1) verifying exact `subscription` / `catalog` / `environment`, (2) confirming rollback/backup state, and (3) logging Incident Commander approval.

---

## 4. Production Incident Triage Matrix (Symptom → Root Cause → Recovery)

| Symptom / Failure Mode | `[READ-ONLY]` First Diagnostic Check | Safe `[MUTATING]` Recovery Action | Full Repo Runbook |
| :--- | :--- | :--- | :--- |
| **Spark / Databricks OOM (`Exit 137`) or Skew Stall** | Inspect Spark UI Tasks (max vs median task duration, shuffle spill bytes) & `system.billing.usage` | Enable AQE (`skewJoin.enabled=true`), salt hot key, or scale worker memory SKU; re-run idempotent task | [Runbook 04: OOM & Eviction](../../reference/runbooks/04_kubernetes_node_memory_eviction_and_oom_triage.md) |
| **Bad Data Published to Gold Delta Table** | `DESCRIBE HISTORY prod_catalog.gold.fct_orders;` to locate last known-good version & timestamp | `RESTORE TABLE prod_catalog.gold.fct_orders TO VERSION AS OF <N>;` then pause downstream BI refresh | [Security Runbook 05: Lakehouse DR](../../security/runbooks/05_ransomware_and_tampered_lakehouse_disaster_recovery.md) |
| **SQL DACPAC Deployment Blocked / Schema Drift** | Inspect `DeployReport.xml` and `sys.dm_exec_requests` for blocking `LCK_M_SCH_M` sessions | Never force `DropObjectsNotInSource=true`; resolve drift via forward-fix migration or kill idle blocker | [Runbook 10: DACPAC Conflicts](../../reference/runbooks/10_dacpac_deployment_failures_and_schema_conflicts.md) |
| **Pipeline Auth Failure (`401` / `403` / `AADSTS`)** | Check Entra ID Audit Logs, WIF federated subject claim (`sub`), and Key Vault RBAC role assignments | Fix federated subject claim or RBAC scope in Terraform (never bypass with a personal PAT) | [Runbook 09: Service Connection Auth](../../reference/runbooks/09_service_connection_authentication_failures.md) |
| **Kubernetes Pod `CrashLoopBackOff` / `OOMKilled`** | `kubectl describe pod <pod> -n data-prod` and `kubectl logs <pod> --previous` | Tune `resources.limits.memory`, verify Key Vault CSI secret mount, or revert GitOps image digest commit | [Runbook 04: K8s OOM Triage](../../reference/runbooks/04_kubernetes_node_memory_eviction_and_oom_triage.md) |
| **ADF / Orchestrator Pipeline Cascade Failure** | Query `ADFPipelineRun` & `ADFActivityRun` in Log Analytics by `CorrelationId` | Pause upstream schedule triggers, fix failed linked service / SHIR node, backfill missed logical window | [Runbook 12: ADF Failures](../../reference/runbooks/12_adf_deployment_failures_and_missing_linked_services.md) |

---

## 5. Copy-Pasteable Production Diagnostic & Recovery Snippets

### 5.1 `[READ-ONLY]` Azure Monitor KQL — Correlate Failed Runs with Recent Deployments
```kql
// Find all failed ADF pipeline runs in the last 4 hours grouped by error category
ADFPipelineRun
| where TimeGenerated > ago(4h)
| where Status == "Failed"
| project TimeGenerated, PipelineName, RunId, CorrelationId, FailureType, Message
| order by TimeGenerated desc
| take 25
```

### 5.2 `[READ-ONLY]` Databricks Unity Catalog — Inspect Table History & Recent Access
```sql
-- 1. Identify exact Delta version before bad write
DESCRIBE HISTORY prod_catalog.gold.fct_daily_ledger LIMIT 10;

-- 2. Audit who or which job modified the table in the last 24 hours
SELECT event_time, user_identity.email, action_name, request_params
FROM system.access.audit
WHERE event_date >= current_date() - INTERVAL 1 DAY
  AND request_params.full_name_arg = 'prod_catalog.gold.fct_daily_ledger'
ORDER BY event_time DESC;
```

### 5.3 `[MUTATING]` Safe Delta Lake Rollback (Requires Incident Commander Approval)
```sql
-- Verify target version row count BEFORE restoring
SELECT COUNT(*) AS row_count_before_incident
FROM prod_catalog.gold.fct_daily_ledger VERSION AS OF 42;

-- Atomic point-in-time rollback (preserves full audit trail in _delta_log)
RESTORE TABLE prod_catalog.gold.fct_daily_ledger TO VERSION AS OF 42;
```

### 5.4 `[READ-ONLY]` Kubernetes Production Pod Diagnostics
```bash
# Check pod restart count, exit code (137 = OOMKilled), and scheduling events
kubectl get pods -n data-prod -o wide
kubectl describe pod <POD_NAME> -n data-prod
kubectl logs <POD_NAME> -n data-prod --previous --tail=100
```

---

## 6. Blameless Post-Mortem Contract (Within 48 Hours of Resolution)

Every `SEV-1` or `SEV-2` incident must produce a short, blameless RCA containing:
1. **Timeline (UTC)**: Detection → Acknowledgment → Containment → Full Recovery (MTTR).
2. **Root Cause (5 Whys)**: Focus on missing systems/guardrails, never individual blame.
3. **Preventive Engineering Action**: At least one automated guardrail added to CI/CD (e.g., a new `dbt` schema contract, a `Checkov` rule, an exclusive lock, or a KQL alert threshold) with an owner and due date.

> **Repo Deep Dive**: Practice 10 cross-service banking incident simulations in [Module 13: Production Support & KQL Observability](../../modules/13_enterprise_data_platform_production_support/README.md) and [Runbook 15: Multi-Workload Rollback Orchestration](../../reference/runbooks/15_production_deployment_rollback.md).

---

## 7. Continue Your Path

- **Next Chapter**: [Step 05: DevSecOps, Supply-Chain & Lakehouse Security →](05-devsecops-and-lakehouse-security.md)
- **Related Hands-On Labs**: [Lab 20: End-to-End Deploy & Rollback Drill](../../exercises/lab_20_end_to_end_deploy_and_rollback.md) · [Lab 21: SEV-1 Incident Leadership & RCA](../../exercises/lab_21_production_incident_leadership_rca.md)

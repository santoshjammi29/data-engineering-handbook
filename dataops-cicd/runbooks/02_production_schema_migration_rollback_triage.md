# 🚨 Production Runbook 02: Production Schema Migration Rollback & Lock Triage

> **Incident Severity**: `SEV-1`  
> **Domain**: Database DevOps & Relational Schema Governance  
> **Target Systems**: Azure SQL Database / SQL Server (DACPAC & `SqlPackage`), PostgreSQL / MySQL (Flyway / Liquibase)  
> **Objective**: Clear blocked DDL locks, recover safely from failed DACPAC or Flyway deployments, and execute forward-only Expand-and-Contract remediation without data loss.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Production<br/>Schema Deployment Failed<br/>or Blocking Queries"] --> Engine{"Database Deployment<br/>Toolchain?"}

    Engine -->|"Azure SQL / SQL Server (DACPAC)"| CheckDacSessions["Inspect sys.dm_exec_requests<br/>and Lock Waits"]
    Engine -->|"PostgreSQL / MySQL (Flyway)"| CheckFlyway["Inspect flyway_schema_history<br/>and pg_locks"]

    CheckDacSessions --> IsDacBlocked{"DDL Blocked by<br/>Active App Sessions?"}
    IsDacBlocked -->|"Yes: Lock Timeout / Sch-M Wait"| TerminateOrDrain["Identify Blocker SPID<br/>and Schedule Drain / Kill"]
    IsDacBlocked -->|"No: Partial Failure or Drift"| DacNote["Remember: DACPAC Is NOT<br/>Automatically Reversible"]

    DacNote --> ForwardFix["Execute Forward-Only<br/>Expand-Contract Fix or<br/>Point-in-Time Restore<br/>(PITR)"]
    CheckFlyway --> IsFlywayLocked{"Failed Entry in<br/>flyway_schema_history?"}
    IsFlywayLocked -->|"Yes"| FlywayRepair["Resolve Partial DDL<br/>and Run flyway repair"]
    IsFlywayLocked -->|"No"| ForwardFix
    TerminateOrDrain --> ForwardFix
```

---

## 1. Incident Description

Schema deployments in production fail in two primary ways:
1. **Metadata Lock Contention (`LCK_M_SCH_M` / `AccessExclusiveLock`)**: A DDL statement (`ALTER TABLE`, `CREATE INDEX` without `ONLINE = ON`) waits behind long-running read/write queries and in turn queues all subsequent application queries behind itself, triggering application timeouts.
2. **Partial / Non-Reversible Migration Failure**:
   - **Azure SQL DACPAC (`SqlPackage`)**: `SqlPackage /Action:Publish` generates an incremental diff script against the target database. **DACPAC deployments are NOT automatically reversible**: if a deployment fails partway through (outside a single transaction) or drops/truncates a column with `/p:BlockOnPossibleDataLoss=False`, re-deploying the previous DACPAC **cannot** restore dropped data and may fail on newly added constraints.
   - **Flyway / Liquibase**: A non-transactional migration fails mid-script, leaving `flyway_schema_history` marked `success = 0` and blocking future migrations.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production application queries timing out due to `Sch-M` DDL lock chain, OR destructive schema change caused data loss / broken stored procedures. | 15 minutes | PagerDuty + DBA On-Call + `#platform-incidents` |
| **`SEV-2` (High)** | Production DACPAC/Flyway pipeline failed cleanly without blocking live traffic; hotfix deployment blocked. | 30 minutes | `#dataops-alerts` + Database Owner |
| **`SEV-3` (Medium)** | Non-production (Dev/Test/UAT) schema drift or failed migration blocking feature branch testing. | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- Azure Pipelines `SqlAzureDacpacDeployment@1` or `SqlPackage` fails with:
  - `SQL72014: .Net SqlClient Data Provider: Msg 1222, Level 16, State 51: Lock request time out period exceeded.`
  - `SQL72014: Execution Timeout Expired.`
  - `*** Error deploying database: Rows were detected. The schema update is terminating because data loss might occur.`
- Application logs report connection pool exhaustion and `Execution Timeout Expired` across `dbo.Orders` or `fact.*` tables.
- Flyway reports: `Validate failed: Detected failed migration to version X.Y`.

---

## 4. Immediate Containment

1. **Stop Retrying Blindly**: Disable automatic pipeline retries on the failed release stage immediately so `SqlPackage` does not repeatedly acquire schema locks.
2. **Break Lock Chains First**: If `LCK_M_SCH_M` is stalling live customer traffic, identify and terminate the blocked migration SPID (`KILL <spid>` in SQL Server, `pg_terminate_backend` in PostgreSQL) before investigating root cause.
3. **Never Flip `BlockOnPossibleDataLoss=False` in Production**: Do not override data-loss protection during an outage; doing so can silently drop columns or rebuild tables destructively.
4. **Verify Backup / PITR Window**: Confirm the latest Azure SQL automated backup timestamp (`earliestRestoreDate`) in case a Point-in-Time Restore (PITR) to a side-by-side database is required.

---

## 5. Diagnostic Commands

### SQL (Azure SQL / SQL Server Lock & Migration Inspection)
```sql
-- 1. Identify blocking chains and Schema Modification (LCK_M_SCH_M) waits
SELECT
    r.session_id,
    r.blocking_session_id,
    r.status,
    r.wait_type,
    r.wait_time / 1000.0 AS wait_seconds,
    DB_NAME(r.database_id) AS database_name,
    t.text AS running_sql
FROM sys.dm_exec_requests r
CROSS APPLY sys.dm_exec_sql_text(r.sql_handle) t
WHERE r.blocking_session_id <> 0 OR r.wait_type LIKE 'LCK_M_SCH%';

-- 2. Inspect DACPAC deployment history (if registered via /p:RegisterDataTierApplication=True)
SELECT instance_name, type_version, create_date
FROM msdb.dbo.sysdac_instances;
```

### SQL (PostgreSQL / Flyway Inspection)
```sql
-- Inspect latest Flyway migration status
SELECT installed_rank, version, description, type, script, installed_by, installed_on, execution_time, success
FROM flyway_schema_history
ORDER BY installed_rank DESC
LIMIT 5;

-- Inspect active PostgreSQL DDL locks
SELECT pid, state, wait_event_type, wait_event, left(query, 120) AS query
FROM pg_stat_activity
WHERE state <> 'idle' AND query ~* '(alter|drop|create|index)';
```

### Azure CLI (Check Azure SQL PITR Restore Window & Generate Diff Script)
```bash
# Check Azure SQL Database earliest/latest PITR restore point
az sql db show \
  --resource-group "<RG_NAME>" \
  --server "<SQL_SERVER_NAME>" \
  --name "<DB_NAME>" \
  --query "{name:name, status:status, earliestRestoreDate:earliestRestoreDate, currentSku:currentServiceObjectiveName}" \
  -o table
```

### Bash (`SqlPackage` Read-Only Script Generation & Flyway Info)
```bash
# Generate exact T-SQL script from DACPAC WITHOUT applying changes
sqlpackage /Action:Script \
  /SourceFile:"./artifacts/EnterpriseDW.dacpac" \
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" \
  /OutputPath:"./triage_deploy_diff.sql" \
  /p:BlockOnPossibleDataLoss=true

# Flyway cross-cloud status check
flyway -url="jdbc:postgresql://<PG_HOST>:5432/<DB_NAME>" info
```

### PowerShell (Check Active SQL Connections & DACPAC Drift Report)
```powershell
# Generate XML deployment drift report without mutating target database
sqlpackage /Action:DeployReport `
  /SourceFile:".\artifacts\EnterpriseDW.dacpac" `
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" `
  /OutputPath:".\triage_deploy_report.xml"
```

---

## 6. Logs and Telemetry to Inspect

- **Azure Pipelines Deployment Logs**: Inspect `SqlPackage` output (`DeployReport` XML and step stdout) to see the exact `SQL72xxx` error code and batch number that failed.
- **Azure SQL Auditing & Query Store (`sys.query_store_runtime_stats`)**: Identify long-running analytics queries holding shared schema stability (`Sch-S`) locks that blocked the DDL `Sch-M` lock.
- **Azure Monitor `SQLInsights` / `AzureDiagnostics`**: Review DTU/vCore spikes, deadlock graphs, and connection failure counts during the migration window.

---

## 7. Root Cause Possibilities

1. **Table Rebuild / Data Loss Block**: Adding a `NOT NULL` column without a default, changing column data type (`INT` to `VARCHAR`), or reordering columns caused `SqlPackage` to attempt a table rebuild or fail `BlockOnPossibleDataLoss=true`.
2. **Missing `ONLINE = ON` or Lock Timeout**: Creating/rebuilding a large clustered index without `ONLINE = ON` or `WAIT_AT_LOW_PRIORITY` triggered a `Sch-M` lock chain.
3. **Uncommitted Pre/Post-Deployment Script**: A `Script.PostDeployment.sql` reference data `MERGE` failed mid-way without `SET XACT_ABORT ON` / explicit transaction handling.
4. **Out-of-Band Hotfix Drift**: An emergency manual hotfix created an object in Prod that does not exist in `.sqlproj`, causing DACPAC drift errors.

---

## 8. Recovery Steps

### Step 1: Clear Blocking Session (If Live Traffic Is Stalled)
```sql
-- Terminate only the hung migration SPID (never blindly kill app pools)
KILL <MIGRATION_SPID>;
```

### Step 2: Execute Forward-Only Expand-and-Contract Recovery (Preferred)
Because DACPAC and applied schema changes are forward-only in production, revert broken behavior with a **new forward commit** rather than destructive rollbacks:

```sql
-- Phase 1: Expand (Add new nullable column safely, keeping old column intact)
ALTER TABLE dbo.Customers ADD PhoneE164 NVARCHAR(32) NULL;
GO

-- Phase 2: Dual-Write & Backfill in small lock-safe batches
WHILE 1 = 1
BEGIN
    UPDATE TOP (5000) dbo.Customers
    SET PhoneE164 = Phone
    WHERE PhoneE164 IS NULL AND Phone IS NOT NULL;
    IF @@ROWCOUNT = 0 BREAK;
END
GO

-- Phase 3: Contract only in a later release after all readers/writers migrate
-- ALTER TABLE dbo.Customers DROP COLUMN Phone;
```

### Step 3: Side-by-Side PITR Recovery (Only If Data Was Dropped or Corrupted)
```bash
# Restore target DB to a timestamp 2 minutes BEFORE the broken deployment
az sql db restore \
  --resource-group "<RG_NAME>" \
  --server "<SQL_SERVER_NAME>" \
  --name "<DB_NAME>" \
  --dest-name "<DB_NAME>_pitr_recovery" \
  --time "2026-11-30T14:18:00Z"
```
Verify row counts and extract lost rows back into the primary table (or rename databases after validation).

### Step 4: Flyway Repair (Cross-Cloud PostgreSQL/MySQL)
```bash
# After manually reverting partial non-transactional DDL, repair schema history checksums
flyway -url="jdbc:postgresql://<PG_HOST>:5432/<DB_NAME>" repair
```

---

## 9. Validation Steps

- [ ] `sys.dm_exec_requests` shows zero `LCK_M_SCH_M` waits and normal query latency.
- [ ] Re-running `sqlpackage /Action:DeployReport` shows zero pending drift or only expected forward-only changes.
- [ ] Application health checks, smoke queries, and ADF/Databricks downstream ingestion pipelines execute cleanly.
- [ ] Row counts and primary key uniqueness on modified tables match pre-incident baselines.

---

## 10. Prevention Measures

- **Pre-Prod `DeployReport` Gate**: Every Azure DevOps PR and staging pipeline MUST generate `SqlPackage /Action:DeployReport` and fail if `<Operation Name="TableRebuild">` or `<Operation Name="Drop">` appears unexpectedly.
- **Enforce `BlockOnPossibleDataLoss=true`**: Hardcode `/p:BlockOnPossibleDataLoss=true` and `/p:DropObjectsNotInSource=false` in production `publish.xml` profiles.
- **Lock Safety in DDL**: Require `WAIT_AT_LOW_PRIORITY (MAX_DURATION = 2 MINUTES, ABORT_AFTER_WAIT = SELF)` and `ONLINE = ON` for production index operations.
- **Pre-Deploy Snapshot / BACPAC**: Automate a pre-migration restore point check or copy before major schema releases.

---

## 11. Escalation Criteria

- Escalate to **Lead Database Architect & Incident Commander (`SEV-1`)** if:
  - Production data was truncated or dropped and PITR restoration is required.
  - A table rebuild on a >100M-row fact table has locked the database for >10 minutes.
  - Application errors remain elevated 15 minutes after killing the blocking DDL session.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Schema Migration Failure / Lock Outage
- **Incident ID**: INC-YYYY-XXXX
- **Database / Target**: `<server>/<database>`
- **Deployment Artifact**: `<dacpac_build_id or flyway_version>`
- **Root Cause**: [Lock contention / Non-expand-contract DDL / Drift / Post-deploy failure]
- **Data Impact**: [None / Rows restored via PITR]
- **Action Items**:
  1. [ ] Add DeployReport XML gate for TableRebuild / Drop detection.
  2. [ ] Refactor breaking change into Expand-and-Contract PRs.
  3. [ ] Backport any out-of-band hotfix into `.sqlproj` source control.
```

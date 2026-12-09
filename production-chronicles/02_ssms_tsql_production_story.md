# Chapter 02 — SSMS & T-SQL Production Lifecycle Story

> **Canonical Spine:** [`00_platform_spine_and_architecture.md`](00_platform_spine_and_architecture.md) · **Parent Index:** [`README.md`](README.md)  
> **Architecture Visual:** [SQL Server Query Engine Optimization](../assets/whiteboards/sql_server_query_engine_optimization.webp)  
> **FinScale Scope:** Core relational OLTP & Operational Data Store (`sql-finscale-pay-{env}-uks.database.windows.net` / `sqldb-finscale-ods-{env}` + on-premises settlement nodes) processing **18M–25M daily settled transactions** across `500M+`-row ledger tables (`dbo.payment_ledger`, `dbo.merchant_settlement`, `dbo.etl_watermark`), exposed cleanly to **Azure Data Factory** ([`01_adf_production_story.md`](01_adf_production_story.md)) and governed via **`.dacpac` OIDC CI/CD**.

---

## Interview Story Framing (60-Second & 3-Minute Walkthroughs)

### 60-Second Executive Pitch

> "At FinScale, our Azure SQL and SQL Server Operational Data Store (`sqldb-finscale-ods-prod`) is the authoritative source of truth for **18M–25M daily payment settlements** and `500M+`-row double-entry ledger tables feeding Azure Data Factory and Databricks. Rather than letting BI or ETL teams run `WITH (NOLOCK)` queries that caused dirty reads and tempdb spills, we enabled **`READ_COMMITTED_SNAPSHOT` (`RCSI`)**, standardized incremental extraction on **SQL Server Change Tracking (`CHANGETABLE(CHANGES ...)`)** paired with `dbo.etl_watermark` and `dbo.usp_commit_etl_watermark`, and locked down schema evolution inside an SDK-style `.sqlproj` deployed via **`SqlPackage` + Azure DevOps OIDC Workload Identity Federation** using **Expand-and-Contract** migrations. In production, we use **Query Store**, Extended Events, and covering/filtered indexes to keep P95 query latency predictable, and during a Monday-morning `SEV-1` parameter-sniffing storm (`99%` CPU and `41.2M` logical reads on `dbo.sp_reconcile_daily_settlements`), we restored stability in under two minutes by forcing the last-known-good hash-join plan in Query Store before refactoring the skewed procedure."

### 3-Minute Principal Architecture Walkthrough

1. **Engine & Diagnostic Baseline:** Every OLTP/ODS database runs with **Query Store** in `READ_WRITE` mode (`QUERY_CAPTURE_MODE = AUTO`, `WAIT_STATS_CAPTURE_MODE = ON`), `MAXDOP = 8`, `cost threshold for parallelism = 50`, multi-file `tempdb` (on IaaS/on-prem nodes) sized equally to eliminate allocation-page contention, and lightweight Extended Events tracking deadlocks and `> 5 s` queries. Engineers debug plans in SSMS 20+ using `Actual Execution Plan` (`Ctrl+M`), `Live Query Statistics`, and `SET STATISTICS IO, TIME ON`.
2. **Set-Based Engineering & ADF Seam Contract:** We enforce strict set-based T-SQL: SARGable `DATETIME2(3)` UTC predicates, `#temp` tables instead of `@table` variables for sets over `100` rows, `XACT_ABORT ON` inside `TRY...CATCH`, deterministic `UPDATE` + `INSERT` (or `MERGE ... WITH (HOLDLOCK)`) to prevent concurrency race conditions, and `CROSS APPLY` top-N patterns. On the seam into [`01_adf_production_story.md`](01_adf_production_story.md), `mi-finscale-adf-prod` reads incremental changes via `CHANGETABLE(CHANGES ...)` under `RCSI` (zero shared read locks) and commits high-water marks atomically via `dbo.usp_commit_etl_watermark` only after Databricks confirms Silver commit.
3. **Testing, CI/CD & Zero-Downtime Rollouts:** All DDL lives in Git (`Microsoft.Build.Sql` `.sqlproj`) and compiles once into an immutable `.dacpac`. `tSQLt` unit tests (`FakeTable`, `AssertEqualsTable`), `ostress` concurrency tests, and `SqlPackage /Action:Script` drift checks run pre-merge. `PROD` deploys via OIDC WIF with `/p:BlockOnPossibleDataLoss=True`, `/p:GenerateSmartDefaults=False`, `/p:DropObjectsNotInSource=False`, and `/p:DatabaseLockTimeout=10`. Breaking column changes follow **Expand-and-Contract**—we never roll back a `.dacpac` by redeploying an older `N-1.dacpac` because destructive drops would erase post-release production rows.
4. **Security, FinOps & `SEV-1` Resilience:** SQL auth is disabled; ADF and engineers authenticate via Entra ID (`Contained Database Users`), `db_owner` is banned in `PROD`, sensitive columns use **Always Encrypted** (Azure Key Vault CMK) + **Dynamic Data Masking** + **Row-Level Security**, and dynamic SQL is restricted to typed `sp_executesql`. Combining `RCSI`, covering/filtered indexes, and Clustered Columnstore Indexes (`CCI`) on archive fact tables cut Azure SQL vCore spend by **~51%** (**\$1,400/mo** down to **\$680/mo**) while surviving Monday-morning settlement spikes.

### SQL Server & Azure SQL Query Engine & Seam Architecture

```mermaid
flowchart LR
    subgraph OLTP["Operational Tier (sql-finscale-pay-prod-uks / sqldb-finscale-ods-prod)"]
        TXN["Payment Auth & Settlement Apps (Entra ID + Always Encrypted CMK)"]
        TBL["dbo.payment_ledger & dbo.merchant_settlement (RCSI + Change Tracking)"]
        CCI["dbo.payment_ledger_archive (Clustered Columnstore Index)"]
        QS["Query Store (Plan Regression Lock) & Extended Events"]
    end

    subgraph SEAM["ADF Incremental Seam (mi-finscale-adf-prod)"]
        WM["dbo.etl_watermark & dbo.usp_commit_etl_watermark"]
        SHIR["ADF SHIR / Managed VNet IR (Zero Shared Read Locks)"]
    end

    subgraph CICD["Immutable Schema Delivery (Azure DevOps OIDC WIF)"]
        PROJ["SDK .sqlproj + tSQLt Unit Tests"]
        DAC["Compiled .dacpac + SqlPackage Script Diff"]
        ADO["OIDC Deploy (BlockOnPossibleDataLoss=True + DatabaseLockTimeout=10)"]
    end

    TXN -->|"Typed sp_executesql + TRY/CATCH"| TBL
    TBL -->|"Nightly Partition Switch"| CCI
    TBL -->|"Runtime Plans & Wait Stats"| QS
    TBL -->|"CHANGETABLE Keyset Read (RCSI)"| SHIR
    WM -->|"Atomic High-Water Mark Commit"| SHIR
    PROJ -->|"Build Once"| DAC
    DAC -->|"Expand-and-Contract Publish"| TBL
    ADO --> DAC
```

---

## Stage 1 — Provisioning & Configuration

### SSMS 20+, Modern `sqlcmd`, & Developer Diagnostic Baseline

FinScale engineers connect to `DEV` and `UAT` via **SSMS 20+** (or Azure Data Studio / VS Code `mssql` extension) exclusively with **Microsoft Entra MFA** (`Authentication=ActiveDirectoryInteractive`), while automated scripts use the Go-based modern **`sqlcmd`** (`sqlcmd --authentication-method=ActiveDirectoryDefault`) so zero SQL passwords exist on developer laptops.

Every performance investigation in SSMS starts with four mandatory diagnostic toggles before touching a single index or hint:

1. **Actual Execution Plan (`Ctrl+M`):** Never rely solely on the Estimated Plan (`Ctrl+L`) when diagnosing slow queries—only the Actual Plan exposes **Actual Rows vs. Estimated Rows**, **Memory Grant**, **`tempdb` spill warnings**, and **Actual I/O Statistics** per operator.
2. **Live Query Statistics:** Enabled for long-running settlement batches to observe exactly which operator (e.g., an unindexed Nested Loops probe or blocking Hash Match) is stalling in real time.
3. **`SET STATISTICS IO, TIME ON`:** Captures exact **logical reads** (8 KB pages read from buffer pool—the gold-standard, CPU-independent metric for query efficiency), physical reads, read-ahead reads, CPU time, and wall-clock elapsed time.
4. **Query Store & Extended Events:** Enabled at database provisioning so historical plan regressions and deadlocks are recorded automatically without attaching heavy legacy SQL Profiler traces.

### Database Engine, Query Store, `tempdb`, and `.sqlproj` Configuration

```sql
/* ============================================================================
   Database Provisioning & Telemetry Baseline: sqldb-finscale-ods-{env}
   Executed declaratively via SSDT / Pre-Post scripts or IaC provisioning
   ============================================================================ */

-- 1. Enable RCSI (eliminates reader-writer shared locks without NOLOCK dirty reads)
--    and Change Tracking (7-day retention for ADF SHIR incremental extraction)
ALTER DATABASE [sqldb-finscale-ods-prod]
SET READ_COMMITTED_SNAPSHOT ON WITH ROLLBACK IMMEDIATE;
GO

ALTER DATABASE [sqldb-finscale-ods-prod]
SET CHANGE_TRACKING = ON
(
    CHANGE_RETENTION = 7 DAYS,
    AUTO_CLEANUP = ON
);
GO

-- 2. Enable Query Store with Wait Stats & Auto Capture (flight recorder for plans)
ALTER DATABASE [sqldb-finscale-ods-prod]
SET QUERY_STORE = ON
(
    OPERATION_MODE = READ_WRITE,
    CLEANUP_POLICY = (STALE_QUERY_THRESHOLD_DAYS = 30),
    DATA_FLUSH_INTERVAL_SECONDS = 900,
    INTERVAL_LENGTH_MINUTES = 60,
    MAX_STORAGE_SIZE_MB = 2048,
    QUERY_CAPTURE_MODE = AUTO,
    SIZE_BASED_CLEANUP_MODE = AUTO,
    MAX_PLANS_PER_QUERY = 200,
    WAIT_STATS_CAPTURE_MODE = ON
);
GO

-- 3. Database-Scoped Configuration: cap OLTP parallelism & avoid trivial parallel plans
ALTER DATABASE SCOPED CONFIGURATION SET MAXDOP = 8;
ALTER DATABASE SCOPED CONFIGURATION SET PARAMETER_SNIFFING = ON;
ALTER DATABASE SCOPED CONFIGURATION SET QUERY_OPTIMIZER_HOTFIXES = ON;
GO

-- On IaaS / On-Prem SQL Server instances (sp_configure): raise Cost Threshold from default 5 to 50
-- EXEC sys.sp_configure N'show advanced options', 1; RECONFIGURE;
-- EXEC sys.sp_configure N'cost threshold for parallelism', 50; RECONFIGURE;
-- EXEC sys.sp_configure N'max degree of parallelism', 8; RECONFIGURE;
```

#### `tempdb` Multi-File Layout & Extended Events Telemetry

On FinScale's on-premises and IaaS SQL Server nodes feeding ADF `SHIR` (Azure SQL Database abstracts `tempdb` automatically per vCore tier), `tempdb` is provisioned with **8 equal-sized data files** (1 per logical core up to 8, all initialized to `4096 MB` with identical `1024 MB` autogrowth) on dedicated NVMe ephemeral storage to eliminate **PFS/GAM/SGAM allocation page latch contention** (`PAGELATCH_UP` on `2:1:1`, `2:1:2`, `2:1:3`) during `#temp` table bursts.

We replace legacy SQL Trace/Profiler with a lightweight **Extended Events (`XE`)** session capturing deadlocks and queries exceeding `5 seconds` (`5,000,000` microseconds) with negligible overhead:

```sql
CREATE EVENT SESSION [xe_finscale_perf_and_deadlocks]
ON SERVER -- Use ON DATABASE in Azure SQL Database (scoped to ring_buffer / Blob target)
ADD EVENT sqlserver.rpc_completed (
    ACTION (sqlserver.client_app_name, sqlserver.database_name, sqlserver.session_id, sqlserver.sql_text)
    WHERE ([duration] > 5000000) -- > 5 seconds
),
ADD EVENT sqlserver.sql_batch_completed (
    ACTION (sqlserver.client_app_name, sqlserver.database_name, sqlserver.session_id)
    WHERE ([duration] > 5000000)
),
ADD EVENT sqlserver.xml_deadlock_report (
    ACTION (sqlserver.database_name)
)
ADD TARGET package0.ring_buffer (SET max_memory = 8192) -- 8 MB circular buffer
WITH (
    MAX_MEMORY = 16384 KB,
    EVENT_RETENTION_MODE = ALLOW_SINGLE_EVENT_LOSS,
    MAX_DISPATCH_LATENCY = 10 SECONDS,
    STARTUP_STATE = ON
);
GO
ALTER EVENT SESSION [xe_finscale_perf_and_deadlocks] ON SERVER STATE = START;
GO
```

#### SDK-Style Database Project (`.sqlproj`) Structure

FinScale uses Microsoft's SDK-style `Microsoft.Build.Sql` `.sqlproj` format so builds run cross-platform on Linux Azure DevOps agents (`dotnet build`) without requiring Visual Studio Windows build agents:

```xml
<!-- database/FinScale.ODS.sqlproj -->
<Project Sdk="Microsoft.Build.Sql/0.2.0-preview">
  <PropertyGroup>
    <Name>FinScale.ODS</Name>
    <DSP>Microsoft.Data.Tools.Schema.Sql.SqlAzureV12DatabaseSchemaProvider</DSP>
    <ModelCollation>1033,CI</ModelCollation>
    <DefaultSchema>dbo</DefaultSchema>
    <TreatWarningsAsErrors>true</TreatWarningsAsErrors>
  </PropertyGroup>
  <ItemGroup>
    <PreDeploy Include="Scripts\PreDeployment.sql" />
    <PostDeploy Include="Scripts\PostDeployment.sql" />
  </ItemGroup>
</Project>
```

---

## Stage 2 — Development & Core Engineering Patterns

### Core Relational & Seam Patterns

FinScale enforces five non-negotiable T-SQL engineering patterns across all stored procedures and ETL seam contracts:

1. **Deterministic `TRY...CATCH` with `SET XACT_ABORT ON`:** T-SQL does **not** automatically roll back an entire open transaction on every runtime error (for example, a PK violation or conversion error inside a multi-statement proc leaves an unrolled transaction open unless `XACT_ABORT ON` is set!). Every mutating procedure sets `SET NOCOUNT ON; SET XACT_ABORT ON;`, inspects `XACT_STATE()` inside `CATCH` (`-1` doomed, `1` committable—roll back in both cases on procedure failure), and re-raises via `THROW;` (preserving original error number, state, severity, and line number).
2. **Safe Upserts (`UPDATE` + `INSERT` or `MERGE ... WITH (HOLDLOCK)`):** A bare `MERGE` statement without `HOLDLOCK` (or `SERIALIZABLE`) checks target existence under Read Committed *before* acquiring exclusive locks, causing **`2627` Primary Key violations** or duplicate inserts under concurrent threads. We prefer either `MERGE ... WITH (HOLDLOCK)` or an explicit transaction with `UPDLOCK, HOLDLOCK` `UPDATE` followed by `INSERT WHERE NOT EXISTS`.
3. **Window Frame Precision (`ROWS` vs. `RANGE`):** Whenever computing running ledger balances (`SUM(net_amount_gbp) OVER (...)`), FinScale mandates `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`. Without an explicit `ROWS` frame, SQL Server defaults to `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`—which writes an **on-disk `tempdb` worktable spool** and groups ties together!
4. **Top-N-Per-Group via `CROSS APPLY`:** Instead of scanning and sorting `500M` rows with `ROW_NUMBER()` just to fetch the latest 3 settlements per merchant, `CROSS APPLY` pairs an outer merchant list with an inner `SELECT TOP (3) ... ORDER BY settled_at_utc DESC` driven by a covering index seek.
5. **UTC Temporal Precision (`DATETIME2(3)` vs. `DATETIMEOFFSET`):** Legacy `DATETIME` (3.33ms rounding) is banned. Internal settlement timestamps and `dbo.etl_watermark.last_committed_at_utc` use **`DATETIME2(3)`** normalized to UTC (`SYSUTCDATETIME()`), while raw gateway webhook payloads preserve **`DATETIMEOFFSET(3)`** before UTC normalization so timezone offsets (`+01:00` BST vs `UTC`) are never lost.

### Bad vs. Good Engineering Pattern

#### Bad Pattern: RBAR Cursor + Non-SARGable Predicate + `NOLOCK` + `@table` Variable

* **Anti-Pattern:** Iterating merchant settlements row-by-row with a `CURSOR`, filtering dates via `YEAR(settled_at_utc) = 2026`, appending `WITH (NOLOCK)` to "stop blocking", and staging `200K` rows into a `@table` variable before joining.
* **Why It Fails in Production:**
  1. `CURSOR` (Row-By-Agonizing-Row) executes thousands of separate transaction-log flushes and context switches, taking **42 minutes** for a batch that completes in **4 seconds** set-based.
  2. `YEAR(settled_at_utc) = 2026` wraps the indexed column in a function, destroying SARGability and forcing a **full Clustered Index Scan** across `500M` rows.
  3. `WITH (NOLOCK)` (`READ UNCOMMITTED`) reads uncommitted dirty rollbacks and can **skip committed rows or read the same row twice** when an insert triggers a B-Tree page split—corrupting financial ledger totals!
  4. `@table` variables lack column distribution histograms (and pre-2019 estimate `1` row), forcing a catastrophic Nested Loops join against `dbo.payment_ledger` and spilling to `tempdb`.

```sql
-- BAD: RBAR cursor, non-sargable YEAR(), dirty NOLOCK, and unindexed @table variable
CREATE OR ALTER PROCEDURE dbo.usp_bad_merchant_rollup
    @target_year INT
AS
BEGIN
    DECLARE @merchant_id BIGINT, @total_amt DECIMAL(18,4);
    DECLARE @stage TABLE (merchant_id BIGINT, total_amt DECIMAL(18,4));

    DECLARE cur_merchants CURSOR FOR
        SELECT DISTINCT merchant_id
        FROM dbo.payment_ledger WITH (NOLOCK)
        WHERE YEAR(settled_at_utc) = @target_year; -- Non-SARGable! Forces full table scan

    OPEN cur_merchants;
    FETCH NEXT FROM cur_merchants INTO @merchant_id;

    WHILE @@FETCH_STATUS = 0
    BEGIN
        SELECT @total_amt = SUM(net_amount_gbp)
        FROM dbo.payment_ledger WITH (NOLOCK) -- Dirty reads / page-split double counts!
        WHERE merchant_id = @merchant_id
          AND YEAR(settled_at_utc) = @target_year;

        INSERT INTO @stage (merchant_id, total_amt) VALUES (@merchant_id, @total_amt);
        FETCH NEXT FROM cur_merchants INTO @merchant_id;
    END;

    CLOSE cur_merchants;
    DEALLOCATE cur_merchants;

    SELECT s.merchant_id, s.total_amt, m.risk_tier
    FROM @stage AS s
    INNER JOIN dbo.merchant_settlement AS m WITH (NOLOCK) ON m.merchant_id = s.merchant_id;
END;
GO
```

#### Good Pattern: Set-Based SARGable Range + `#temp` Table with Stats + `XACT_ABORT` + `CROSS APPLY` + Change Tracking Seam

* **Engineering Fix:** Replace the cursor with a single set-based aggregation over a SARGable half-open UTC range (`>= @start_utc AND < @end_utc`), stage intermediate keys in an indexed `#temp` table (creating full column histograms), rely on `RCSI` instead of `NOLOCK`, and use `XACT_ABORT ON` + `TRY...CATCH` + `UPDLOCK, HOLDLOCK` for concurrency-safe upserts.

```sql
-- GOOD: Set-based, SARGable UTC range, #temp table with stats, XACT_ABORT, and safe upsert
CREATE OR ALTER PROCEDURE dbo.usp_good_merchant_rollup
    @period_start_utc DATETIME2(3),
    @period_end_utc   DATETIME2(3)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;

    IF @period_start_utc >= @period_end_utc
        THROW 50001, 'Invalid UTC window: @period_start_utc must precede @period_end_utc.', 1;

    -- #temp table supports indexes and full column distribution statistics
    CREATE TABLE #merchant_totals (
        merchant_id     BIGINT        NOT NULL PRIMARY KEY CLUSTERED,
        settled_txn_cnt INT           NOT NULL,
        total_net_gbp   DECIMAL(18,4) NOT NULL
    );

    -- SARGable half-open range seek under RCSI (zero NOLOCK needed, zero dirty reads)
    INSERT INTO #merchant_totals (merchant_id, settled_txn_cnt, total_net_gbp)
    SELECT
        pl.merchant_id,
        COUNT_BIG(*)        AS settled_txn_cnt,
        SUM(pl.net_amount_gbp) AS total_net_gbp
    FROM dbo.payment_ledger AS pl
    WHERE pl.settled_at_utc >= @period_start_utc
      AND pl.settled_at_utc <  @period_end_utc
      AND pl.settlement_status = 'SETTLED'
    GROUP BY pl.merchant_id;

    BEGIN TRY
        BEGIN TRANSACTION;

        -- Deterministic concurrency-safe upsert: UPDATE with UPDLOCK/HOLDLOCK then INSERT
        UPDATE tgt
        SET
            tgt.settled_txn_cnt = src.settled_txn_cnt,
            tgt.total_net_gbp   = src.total_net_gbp,
            tgt.updated_at_utc  = SYSUTCDATETIME()
        FROM dbo.merchant_daily_summary AS tgt WITH (UPDLOCK, HOLDLOCK)
        INNER JOIN #merchant_totals AS src
            ON src.merchant_id = tgt.merchant_id
        WHERE tgt.summary_date_utc = CAST(@period_start_utc AS DATE);

        INSERT INTO dbo.merchant_daily_summary (
            merchant_id, summary_date_utc, settled_txn_cnt, total_net_gbp, updated_at_utc
        )
        SELECT
            src.merchant_id,
            CAST(@period_start_utc AS DATE),
            src.settled_txn_cnt,
            src.total_net_gbp,
            SYSUTCDATETIME()
        FROM #merchant_totals AS src
        WHERE NOT EXISTS (
            SELECT 1
            FROM dbo.merchant_daily_summary AS tgt WITH (HOLDLOCK)
            WHERE tgt.merchant_id = src.merchant_id
              AND tgt.summary_date_utc = CAST(@period_start_utc AS DATE)
        );

        COMMIT TRANSACTION;
    END TRY
    BEGIN CATCH
        IF XACT_STATE() <> 0
            ROLLBACK TRANSACTION;
        THROW; -- Re-throws original error number, line, and severity
    END CATCH;
END;
GO

-- GOOD: Window function with explicit ROWS frame + CROSS APPLY Top-3 per merchant
SELECT
    m.merchant_id,
    recent.ledger_id,
    recent.settled_at_utc,
    recent.net_amount_gbp,
    SUM(recent.net_amount_gbp) OVER (
        PARTITION BY m.merchant_id
        ORDER BY recent.settled_at_utc ASC, recent.ledger_id ASC
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW -- Avoids default RANGE tempdb spool!
    ) AS running_merchant_balance_gbp
FROM dbo.merchant_accounts AS m
CROSS APPLY (
    SELECT TOP (3)
        pl.ledger_id,
        pl.settled_at_utc,
        pl.net_amount_gbp
    FROM dbo.payment_ledger AS pl
    WHERE pl.merchant_id = m.merchant_id
    ORDER BY pl.settled_at_utc DESC, pl.ledger_id DESC
) AS recent;
GO
```

#### Change Tracking Seam Contract for Azure Data Factory (`CHANGETABLE`)

To ensure [`01_adf_production_story.md`](01_adf_production_story.md) extracts inserts, updates, and hard deletes deterministically without missing rows during long-running transactions, FinScale captures `CHANGE_TRACKING_CURRENT_VERSION()` before ADF `Copy` begins and joins `CHANGETABLE(CHANGES ...)` via `LEFT OUTER JOIN` (so deleted primary keys still emit `SYS_CHANGE_OPERATION = 'D'` with `NULL` base columns):

```sql
-- Executed by ADF SHIR (mi-finscale-adf-prod) under READ COMMITTED SNAPSHOT
CREATE OR ALTER PROCEDURE dbo.usp_extract_payment_ledger_ct
    @last_ct_version  BIGINT,
    @upper_ct_version BIGINT
AS
BEGIN
    SET NOCOUNT ON;

    -- Validate retention window has not expired (prevents silent missed deletes!)
    DECLARE @min_valid_version BIGINT = CHANGE_TRACKING_MIN_VALID_VERSION(OBJECT_ID('dbo.payment_ledger'));
    IF @last_ct_version < @min_valid_version
        THROW 50010, 'Change Tracking retention expired: full resync required before incremental copy.', 1;

    SELECT
        ct.SYS_CHANGE_VERSION,
        ct.SYS_CHANGE_OPERATION,
        ct.ledger_id AS ct_ledger_id,
        t.merchant_id,
        t.net_amount_gbp,
        t.currency_code,
        t.settlement_status,
        t.settled_at_utc
    FROM CHANGETABLE(CHANGES dbo.payment_ledger, @last_ct_version) AS ct
    LEFT OUTER JOIN dbo.payment_ledger AS t
        ON t.ledger_id = ct.ledger_id
    WHERE ct.SYS_CHANGE_VERSION <= @upper_ct_version
    ORDER BY ct.SYS_CHANGE_VERSION ASC, ct.ledger_id ASC;
END;
GO
```

---

## Stage 3 — Testing & Quality Verification

FinScale treats T-SQL with the same rigor as application code—stored procedures cannot merge to `main` without passing **unit tests (`tSQLt`)**, **schema drift diffs (`SqlPackage /Action:Script`)**, **logical-read plan regressions**, and **concurrency deadlock probes**.

### 1. `tSQLt` Automated Unit Tests (`FakeTable` & `AssertEqualsTable`)

`tSQLt` executes every test inside an isolated transaction that automatically rolls back on completion, allowing CI agents to run deterministic tests against an ephemeral `LocalDB` / SQL Server container (`mcr.microsoft.com/mssql/server:2022-latest`):

```sql
-- tests/tsql/test_usp_good_merchant_rollup.sql
EXEC tSQLt.NewTestClass 'TestMerchantRollup';
GO

CREATE OR ALTER PROCEDURE TestMerchantRollup.[test aggregates only settled rows within half-open UTC window]
AS
BEGIN
    -- Arrange: isolate dependencies with FakeTable
    EXEC tSQLt.FakeTable @TableName = 'dbo.payment_ledger';
    EXEC tSQLt.FakeTable @TableName = 'dbo.merchant_daily_summary';

    INSERT INTO dbo.payment_ledger (ledger_id, merchant_id, net_amount_gbp, settlement_status, settled_at_utc)
    VALUES
        (1, 1001, 120.5000, 'SETTLED', '2026-12-08T00:00:00.000'), -- Included (inclusive start)
        (2, 1001,  79.5000, 'SETTLED', '2026-12-08T23:59:59.997'), -- Included
        (3, 1001, 500.0000, 'PENDING', '2026-12-08T12:00:00.000'), -- Excluded (status)
        (4, 1001, 999.0000, 'SETTLED', '2026-12-09T00:00:00.000'); -- Excluded (exclusive end)

    CREATE TABLE #Expected (
        merchant_id     BIGINT        NOT NULL,
        summary_date_utc DATE         NOT NULL,
        settled_txn_cnt INT           NOT NULL,
        total_net_gbp   DECIMAL(18,4) NOT NULL
    );
    INSERT INTO #Expected VALUES (1001, '2026-12-08', 2, 200.0000);

    -- Act
    EXEC dbo.usp_good_merchant_rollup
        @period_start_utc = '2026-12-08T00:00:00.000',
        @period_end_utc   = '2026-12-09T00:00:00.000';

    -- Assert
    SELECT merchant_id, summary_date_utc, settled_txn_cnt, total_net_gbp
    INTO #Actual
    FROM dbo.merchant_daily_summary;

    EXEC tSQLt.AssertEqualsTable @Expected = '#Expected', @Actual = '#Actual';
END;
GO

CREATE OR ALTER PROCEDURE TestMerchantRollup.[test rejects invalid inverted UTC window]
AS
BEGIN
    EXEC tSQLt.ExpectException @ExpectedErrorNumber = 50001;

    EXEC dbo.usp_good_merchant_rollup
        @period_start_utc = '2026-12-09T00:00:00.000',
        @period_end_utc   = '2026-12-08T00:00:00.000';
END;
GO
```

### 2. `SqlPackage /Action:Script` Drift Diff & Logical-Read Regression Gate

Before any `.dacpac` touches `UAT` or `PROD`, the CI pipeline generates the exact T-SQL deployment diff script (`DeployReport.xml` + `deployment.sql`) using `SqlPackage /Action:Script` against the target environment and asserts zero accidental table rebuilds (`sp_rename` data-motion), zero `DROP COLUMN` statements outside explicit Contract PRs, and zero `Clustered Index` drops.

In parallel, our `UAT` verification script executes critical queries against a synthetic `10M`-row partition and queries `sys.dm_exec_query_stats` / `STATISTICS IO` to verify logical reads do not breach the established threshold:

```bash
# 1. Generate deployment diff script & XML report without mutating PROD
sqlpackage /Action:Script \
  /SourceFile:./artifacts/FinScale.ODS.dacpac \
  /TargetConnectionString:"Server=sql-finscale-pay-prod-uks.database.windows.net;Database=sqldb-finscale-ods-prod;Authentication=Active Directory Default;" \
  /OutputPath:./artifacts/prod_preview_deploy.sql \
  /DeployReportPath:./artifacts/prod_deploy_report.xml \
  /p:BlockOnPossibleDataLoss=True \
  /p:DropObjectsNotInSource=False \
  /p:GenerateSmartDefaults=False

# 2. Fail PR if SqlPackage plans an unapproved table rebuild (sp_rename) or data-motion alert
python3 scripts/check_dacpac_report.py \
  --report ./artifacts/prod_deploy_report.xml \
  --sql ./artifacts/prod_preview_deploy.sql
```

### 3. Negative Concurrency & Deadlock Verification (`ostress`)

To verify that `usp_good_merchant_rollup` and Change Tracking extraction never deadlock or throw `2627` PK violations under concurrent workers, CI runs a 16-thread `ostress` stress loop in `UAT` (`-n16 -r25`) driving simultaneous upserts on the same `merchant_id` keys alongside continuous `CHANGETABLE` reads, asserting `0` failed batches and `0` events in `xe_finscale_perf_and_deadlocks`.

---

## Stage 4 — CI/CD & Production Deployment

### Build-Once `.dacpac` Pipeline (Azure DevOps YAML + OIDC WIF)

FinScale compiles `FinScale.ODS.sqlproj` once in CI into an immutable `.dacpac` artifact, runs `sqlfluff` and `tSQLt` tests in a container, deploys automatically to `DEV`/`UAT`, generates a human-readable `prod_deploy_report.xml` for CAB review, and deploys to `PROD` using **OIDC Workload Identity Federation (`AzureCLI@2` issuing an Entra ID token for `SqlPackage`)**—zero static SQL logins or passwords in pipeline variables.

```yaml
# .azuredevops/pipelines/sql-dacpac-cicd.yml
trigger:
  branches:
    include: [main]
  paths:
    include: [database/**]

stages:
  - stage: Build_And_Test
    displayName: 'Build .dacpac & Run tSQLt Unit Tests'
    jobs:
      - job: BuildSqlProj
        pool:
          vmImage: 'ubuntu-latest'
        steps:
          - task: UseDotNet@2
            inputs:
              packageType: 'sdk'
              version: '8.0.x'

          - script: |
              dotnet build database/FinScale.ODS.sqlproj -c Release -o $(Build.ArtifactStagingDirectory)/dacpac
              sqlfluff lint database/ --dialect tsql
            displayName: 'Compile .dacpac & Lint T-SQL'

          - script: |
              docker compose -f tests/tsql/docker-compose.yml up -d sqlserver
              ./tests/tsql/run_tsqlt_suite.sh "$(Build.ArtifactStagingDirectory)/dacpac/FinScale.ODS.dacpac"
            displayName: 'Execute tSQLt Suite in Ephemeral SQL Server 2022 Container'

          - publish: '$(Build.ArtifactStagingDirectory)/dacpac'
            artifact: 'finscale-ods-dacpac'

  - stage: Deploy_PROD
    displayName: 'Deploy .dacpac to PROD (OIDC WIF + Zero-Downtime Flags)'
    dependsOn: Build_And_Test
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: PublishProdDacpac
        environment: 'finscale-prod-sql' # CAB / Staff Engineer manual approval gate
        pool:
          vmImage: 'ubuntu-latest'
        strategy:
          runOnce:
            deploy:
              steps:
                - download: current
                  artifact: 'finscale-ods-dacpac'

                - task: AzureCLI@2
                  displayName: 'Publish .dacpac via Entra OIDC Token & SqlPackage'
                  inputs:
                    azureSubscription: 'sc-ado-wif-finscale-prod' # OIDC WIF (zero client secret)
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    inlineScript: |
                      set -euo pipefail
                      ACCESS_TOKEN=$(az account get-access-token --resource https://database.windows.net/ --query accessToken -o tsv)

                      sqlpackage /Action:Publish \
                        /SourceFile:"$(Pipeline.Workspace)/finscale-ods-dacpac/FinScale.ODS.dacpac" \
                        /TargetServerName:"sql-finscale-pay-prod-uks.database.windows.net" \
                        /TargetDatabaseName:"sqldb-finscale-ods-prod" \
                        /AccessToken:"${ACCESS_TOKEN}" \
                        /p:BlockOnPossibleDataLoss=True \
                        /p:DropObjectsNotInSource=False \
                        /p:GenerateSmartDefaults=False \
                        /p:CommandTimeout=120 \
                        /p:DatabaseLockTimeout=10 \
                        /p:ExcludeObjectTypes="Users;RoleMembership;Logins"
```

### Critical `SqlPackage` Flags & Pre/Post-Deployment Hygiene

* **`/p:BlockOnPossibleDataLoss=True`:** Aborts any deployment that would silently drop a column, narrow a `VARCHAR(100)` to `VARCHAR(50)`, or rebuild a table in a way that risks data truncation.
* **`/p:GenerateSmartDefaults=False`:** Prevents `SqlPackage` from inventing silent `''` or `0` defaults when adding a `NOT NULL` column—forcing engineers to write explicit defaults or follow Expand-and-Contract.
* **`/p:DropObjectsNotInSource=False`:** Protects environment-specific objects (DBA diagnostic procedures, temporary Query Store helper procs) from accidental deletion during incremental releases.
* **`/p:DatabaseLockTimeout=10` (`10 s`, default `60 s`) & `/p:ExcludeObjectTypes="Users;RoleMembership;Logins"`:** Prevents an `ALTER TABLE` schema-modification (`Sch-M`) lock from queuing behind an active OLTP transaction for the full 60-second default and causing a **lock-chain pileup** that exhausts app connection pools; excludes environment-specific Entra ID users (`mi-finscale-adf-dev` vs `mi-finscale-adf-prod`) managed via idempotent `PostDeployment.sql`.

### Expand-and-Contract Zero-Downtime Migration & Rollback Rule

Renaming or changing a column type on a `500M`-row table in one release breaks running app nodes and blocks traffic. FinScale executes breaking schema changes across **three separate deployments**:

1. **Expand (Release N):** Add the new nullable column (e.g., `settlement_channel_v2 VARCHAR(32) NULL`) and deploy dual-write logic in the stored procedure (`UPDATE` writes both old and new columns) plus an idempotent chunked backfill (`TOP (25000)` loop with `WAITFOR DELAY '00:00:00.100'` to avoid transaction log saturation and ADF replication lag).
2. **Switch Readers (Release N+1):** Once 100% backfilled and verified, update ADF (`dbo.usp_extract_payment_ledger_ct`), Databricks contracts, and application readers to consume `settlement_channel_v2`, and enforce `NOT NULL` via `WITH NOCHECK` + `ALTER TABLE ... CHECK CONSTRAINT` (minimizing `Sch-M` lock hold time).
3. **Contract (Release N+2):** Only after zero callers reference the legacy column (confirmed via `sys.dm_sql_referencing_entities` and Query Store) is the old column dropped via an explicit forward migration script.

> **Why You Never Roll Back a `.dacpac` by Redeploying `N-1.dacpac`:** If Release `N` added a new table or column that production traffic immediately started writing to, redeploying the older `N-1.dacpac` with `DropObjectsNotInSource=True` (or `BlockOnPossibleDataLoss=False`) would **DROP the new column/table and permanently destroy live financial records** written since Release `N`. In SQL state management, schemas **roll forward** via an emergency forward-fix `.dacpac` (or reverting stored procedure logic while preserving additive table columns).

---

## Stage 5 — Security & Governance Hardening

FinScale operates under PCI-DSS and UK financial audit controls; `sql-finscale-pay-prod-uks` disables public network access (`Private Endpoint` only) and disables SQL Server authentication (`azuread_only_authentication`).

### 1. Entra ID Contained Users & Least-Privilege Role Separation

Human engineers and `db_owner` service accounts are **banned** from `PROD`. Access is granted strictly through Entra ID Managed Identities and Entra Security Groups mapped to custom database roles:

```sql
-- Idempotent environment-aware PostDeployment.sql security provisioning
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_etl_reader')
    CREATE ROLE [role_etl_reader];

IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'role_bi_reader')
    CREATE ROLE [role_bi_reader];
GO

-- ADF Managed Identity: minimum rights for Change Tracking + Watermark commit only
IF NOT EXISTS (SELECT 1 FROM sys.database_principals WHERE name = N'mi-finscale-adf-prod')
    CREATE USER [mi-finscale-adf-prod] FROM EXTERNAL PROVIDER;
GO

ALTER ROLE [role_etl_reader] ADD MEMBER [mi-finscale-adf-prod];

GRANT SELECT ON OBJECT::dbo.payment_ledger TO [role_etl_reader];
GRANT VIEW CHANGE TRACKING ON OBJECT::dbo.payment_ledger TO [role_etl_reader];
GRANT SELECT ON OBJECT::dbo.etl_watermark TO [role_etl_reader];
GRANT EXECUTE ON OBJECT::dbo.usp_extract_payment_ledger_ct TO [role_etl_reader];
GRANT EXECUTE ON OBJECT::dbo.usp_commit_etl_watermark TO [role_etl_reader];
GO
```

### 2. Dynamic Data Masking (DDM), Row-Level Security (RLS), and Always Encrypted (CMK)

FinScale layers three complementary controls depending on the threat model:

* **Always Encrypted with Azure Key Vault CMK:** Protects regulated PII (`iban_encrypted`, `tax_id_encrypted`) end-to-end. The Column Master Key (`CMK`) resides in `kv-finscale-pay-prod-uks` protected by Entra ID RBAC; even a DBA running `SELECT` in SSMS without Key Vault `Key Vault Crypto User` permission sees raw ciphertext (`0x01...`). Equality-indexed columns (`tax_id_hash` / `iban_encrypted`) use **`DETERMINISTIC`** encryption, while non-searched freeform fields use **`RANDOMIZED`** encryption.
* **Row-Level Security (`CREATE SECURITY POLICY`):** Enforces multi-region/tenant isolation directly in the database engine so BI users querying `dbo.merchant_settlement` automatically see only their authorized `region_code`.
* **Dynamic Data Masking (`MASKED WITH`):** Obfuscates partial card/contact metadata for non-privileged support roles (`role_bi_reader` without `UNMASK`). *Important Governance Caveat:* DDM is presentation-layer obfuscation—users with `SELECT` can still infer masked values via `WHERE` predicates unless paired with RLS or Always Encrypted.

```sql
-- Always Encrypted CMK metadata pointing to Azure Key Vault
CREATE COLUMN MASTER KEY [CMK_FinScale_AKV_Prod]
WITH (
    KEY_STORE_PROVIDER_NAME = N'AZURE_KEY_VAULT',
    KEY_PATH = N'https://kv-finscale-pay-prod-uks.vault.azure.net/keys/cmk-finscale-sql-prod/1a2b3c4d5e6f'
);
GO

-- Dynamic Data Masking on display-masked columns
ALTER TABLE dbo.merchant_contacts
    ALTER COLUMN contact_email ADD MASKED WITH (FUNCTION = 'email()');
ALTER TABLE dbo.merchant_contacts
    ALTER COLUMN payout_acct_last4 ADD MASKED WITH (FUNCTION = 'partial(0,"XXXX-XXXX-",4)');
GO

-- Row-Level Security (RLS) predicate + binding with SCHEMABINDING
CREATE SCHEMA [sec];
GO

CREATE OR ALTER FUNCTION sec.fn_region_isolation_predicate(@region_code VARCHAR(10))
RETURNS TABLE
WITH SCHEMABINDING
AS
RETURN (
    SELECT 1 AS fn_access_result
    WHERE @region_code = CAST(SESSION_CONTEXT(N'allowed_region') AS VARCHAR(10))
       OR IS_ROLEMEMBER('role_etl_reader') = 1
       OR IS_MEMBER('grp-finscale-compliance-auditors') = 1
);
GO

CREATE SECURITY POLICY sec.MerchantRegionPolicy
ADD FILTER PREDICATE sec.fn_region_isolation_predicate(region_code)
    ON dbo.merchant_settlement
WITH (STATE = ON, SCHEMABINDING = ON);
GO
```

### 3. SQL Injection Defense (`sp_executesql`)

Dynamic SQL (`EXEC('SELECT ... ' + @input)`) is prohibited by `sqlfluff` and PR policy. Whenever dynamic sorting or partition routing is unavoidable, identifiers are validated via `QUOTENAME()` against `sys.columns` and all runtime values are passed strictly as typed parameters to **`sys.sp_executesql`**:

```sql
DECLARE @sql NVARCHAR(MAX) = N'
    SELECT ledger_id, merchant_id, net_amount_gbp, settled_at_utc
    FROM dbo.payment_ledger
    WHERE merchant_id = @p_merchant_id
      AND settled_at_utc >= @p_start_utc;';

EXEC sys.sp_executesql
    @stmt = @sql,
    @params = N'@p_merchant_id BIGINT, @p_start_utc DATETIME2(3)',
    @p_merchant_id = @merchant_id,
    @p_start_utc = @start_utc;
```

---

## Stage 6 — Performance, Scale & FinOps Tuning

### Indexing Architecture: Covering, Filtered, and Clustered Columnstore (`CCI`)

FinScale separates transactional hot-path indexing from historical analytical scans:

```sql
-- 1. Covering Non-Clustered Index: eliminates 100% of Key Lookups on hot settlement queries
CREATE NONCLUSTERED INDEX IX_payment_ledger_merchant_settled_cover
ON dbo.payment_ledger (merchant_id ASC, settled_at_utc DESC, ledger_id DESC)
INCLUDE (net_amount_gbp, currency_code, settlement_status)
WITH (ONLINE = ON, DATA_COMPRESSION = PAGE);
GO

-- 2. Filtered Index: 96% smaller footprint for high-frequency PENDING payout worker polling
CREATE NONCLUSTERED INDEX IX_payment_ledger_pending_queue
ON dbo.payment_ledger (settled_at_utc ASC, merchant_id)
INCLUDE (net_amount_gbp)
WHERE settlement_status = 'PENDING'
WITH (ONLINE = ON);
GO

-- 3. Clustered Columnstore Index (CCI): 9x compression + batch-mode on 500M+ archive table
CREATE CLUSTERED COLUMNSTORE INDEX CCI_payment_ledger_archive
ON dbo.payment_ledger_archive
WITH (DATA_COMPRESSION = COLUMNSTORE, MAXDOP = 8);
GO
```

### Parameter Sniffing, `tempdb` Spills, and FinOps Cost Matrix

| Tuning Dimension | Naive / Default Behavior | FinScale Production Pattern | Measured Impact & FinOps Savings |
| :--- | :--- | :--- | :--- |
| **Concurrency Isolation** | Default `READ COMMITTED` + `WITH (NOLOCK)` workarounds | **`READ_COMMITTED_SNAPSHOT ON`** (`RCSI`) | Eliminated `LCK_M_S` reader-writer blocking during ADF extraction with zero dirty reads |
| **Hot Covering Access** | Narrow index `(merchant_id)` forcing `RID`/`Key Lookup` | Composite `(merchant_id, settled_at_utc DESC)` + **`INCLUDE`** | Cut `STATISTICS IO` logical reads from `41.2M` to `1,840` pages (`-99.99%`) |
| **Skewed Parameters** | Single cached plan reused across `12`-row & `4.8M`-row keys | **Query Store plan forcing**, branch-split procs, or `OPTION (RECOMPILE)` | Prevented `99%` CPU storms without turning off global parameter sniffing |
| **`tempdb` Spill Control** | `@table` variables (`1`-row estimate) causing `Sort/Hash Warning` | **`#temp` tables** with composite indexes + `FULLSCAN` stats on skewed cols | Eliminated `890 MB` `tempdb` spills and `RESOURCE_SEMAPHORE` memory wait queues |
| **Historical Analytics** | `1.8 TB` rowstore archive with `PAGE` compression | **Clustered Columnstore Index (`CCI`)** (`~1M` rows/rowgroup) | `9.2x` compression (`1.8 TB` → `195 GB`), segment elimination, batch-mode scans |
| **Azure SQL Compute SKU** | `16 vCore` Business Critical provisioned for lock/scan peaks | Right-sized **`8 vCore` General Purpose + `1-yr` RI** post-index tuning | Cut monthly Azure SQL spend from **\$1,400/mo** to **\$680/mo** (**-51%**) |

#### Parameter Sniffing Mitigation: `OPTION (RECOMPILE)` vs. `OPTIMIZE FOR UNKNOWN`

When Query Store surfaces parameter-sniffing plan instability, FinScale chooses between three targeted fixes based on call frequency and data skew:

* **`OPTION (RECOMPILE)` (Skewed Batch / Reporting Queries):** Forces SQL Server to compile a fresh plan on every execution using the exact runtime parameter values (and enables parameter embedding / constant folding). Ideal for low-frequency, high-skew reconciliation batches (`12` rows vs `4.8M` rows) where a `3 ms` compile cost avoids a `68 s` bad plan; **avoid** on `1,000+ QPS` OLTP endpoints where CPU compile overhead spikes `SOS_SCHEDULER_YIELD`.
* **`OPTION (OPTIMIZE FOR UNKNOWN)` (Uniform / Low-Skew Distributions):** Instructs the optimizer to ignore the sniffed runtime literal and compile using the column's **average density vector** (`All density * total_rows`). Useful when keys are relatively uniform and you want one stable cached plan across callers—but **dangerous for extreme bimodal skew** (`12` rows vs `4.8M` rows), because an "average" estimate (e.g., `~250K` rows) can select a plan that is suboptimal for *both* small point lookups and massive enterprise scans.
* **Branch-Splitting + Query Store Pinning (High-QPS Skewed OLTP):** Route `'MICRO'` vs `'ENTERPRISE'` tiers into separate child procedures so each caches its own optimal plan with zero per-call compile tax.

```sql
-- Skewed batch reconciliation: compile per call for exact cardinality (12 vs 4.8M rows)
SELECT merchant_id, SUM(net_amount_gbp) AS total_net_gbp
FROM dbo.payment_ledger
WHERE merchant_tier = @merchant_tier
  AND settled_at_utc >= @start_utc
GROUP BY merchant_id
OPTION (RECOMPILE);

-- Uniform distribution query: avoid sniffing rare outlier literals via average density vector
SELECT ledger_id, settled_at_utc, net_amount_gbp
FROM dbo.payment_ledger
WHERE currency_code = @currency_code
  AND settled_at_utc >= @start_utc
OPTION (OPTIMIZE FOR UNKNOWN);
```

#### Diagnosing `tempdb` Spills & Wait Stats via Query Store

Instead of guessing why a database feels slow, engineers inspect Query Store's wait-category view and spill metrics directly:

```sql
-- Top 10 resource-consuming queries with tempdb spills and wait categories (last 4 hours)
SELECT TOP (10)
    q.query_id,
    OBJECT_NAME(q.object_id) AS proc_name,
    p.plan_id,
    rs.count_executions,
    CAST(rs.avg_duration / 1000.0 AS DECIMAL(12,2)) AS avg_duration_ms,
    CAST(rs.avg_logical_io_reads AS BIGINT)         AS avg_logical_reads,
    CAST(rs.avg_tempdb_space_used * 8.0 / 1024.0 AS DECIMAL(12,2)) AS avg_tempdb_mb,
    ws.wait_category_desc,
    ws.total_query_wait_time_ms
FROM sys.query_store_query AS q
INNER JOIN sys.query_store_plan AS p
    ON p.query_id = q.query_id
INNER JOIN sys.query_store_runtime_stats AS rs
    ON rs.plan_id = p.plan_id
INNER JOIN sys.query_store_runtime_stats_interval AS rsi
    ON rsi.runtime_stats_interval_id = rs.runtime_stats_interval_id
LEFT OUTER JOIN sys.query_store_wait_stats AS ws
    ON ws.plan_id = p.plan_id
   AND ws.runtime_stats_interval_id = rs.runtime_stats_interval_id
WHERE rsi.start_time >= DATEADD(HOUR, -4, SYSUTCDATETIME())
ORDER BY (rs.avg_logical_io_reads * rs.count_executions) DESC;
GO
```

---

## Stage 7 — Production SEV-1 War Story (Incident & Recovery)

### Incident Timeline: Monday Morning `sp_reconcile_daily_settlements` Parameter-Sniffing Storm

* **Context:** Every Monday at `06:00 UTC`, `dbo.sp_reconcile_daily_settlements` reconciles weekend settlement batches before the `07:00 UTC` institutional merchant payout window and overlaps with ADF's intraday Change Tracking extraction (`01_adf_production_story.md`).
* **Alert (`06:07 UTC`):** Azure Monitor fired **`SEV-1: sqldb-finscale-ods-prod CPU >= 98% for 5m`** alongside PagerDuty alerts for application connection timeouts (`Execution Timeout Expired`) and ADF `Copy` latency spiking past its `15-minute` SLO.

```mermaid
sequenceDiagram
    autonumber
    participant Sun as Sunday Maintenance Job (Micro Tier)
    participant SQL as sqldb-finscale-ods-prod Optimizer & Plan Cache
    participant Mon as Monday 06:00 UTC Batch (Enterprise Tier)
    participant QS as Query Store (sqldb-finscale-ods-prod)
    participant OnCall as Staff Data Engineer (SSMS)

    Sun->>SQL: Execute sp_reconcile_daily_settlements (@merchant_tier='MICRO', 12 rows)
    SQL->>SQL: Compile & cache plan_id 412 (Nested Loops + Key Lookup, 1 MB grant)
    Mon->>SQL: Execute 48 concurrent calls (@merchant_tier='ENTERPRISE', 4.8M rows)
    SQL-->Mon: Reuse cached plan_id 412 causing 41.2M logical reads and 890 MB tempdb spill
    Note over SQL,Mon: CPU saturates at 99 percent and payout workers stall
    OnCall->>SQL: Query sys.dm_exec_requests & Query Store Top Resource Consumers
    QS-->OnCall: Reveal plan_id 412 regression vs historical plan_id 389 (Hash Match)
    OnCall->>QS: Run sp_query_store_force_plan(query_id=1842, plan_id=389)
    QS-->SQL: Pin Hash Match plan and CPU drops to 18 percent in 45 seconds
```

### Triage Sequence (Exact Checks Executed in SSMS)

1. **Live Session & Wait Inspection (`06:09 UTC`):** Running `sys.dm_exec_requests` joined to `sys.dm_exec_sql_text` (and `sp_WhoIsActive` on IaaS nodes) revealed **48 active sessions** all executing `dbo.sp_reconcile_daily_settlements` (`query_id = 1842`) with `wait_type` cycling between `PAGEIOLATCH_SH`, `CXPACKET`, and `SOS_SCHEDULER_YIELD`.
2. **Query Store Regression Diff (`06:12 UTC`):** Opening **Query Store → Regressed Queries** in SSMS (and running `sys.query_store_runtime_stats`) immediately exposed the inflection point:
   * **Historical Baseline (`plan_id = 389`):** `Hash Match` join + Index Scan, `avg_duration = 420 ms`, `avg_logical_reads = 1,840`, `0 MB` `tempdb` spill.
   * **Active Plan (`plan_id = 412`, compiled Sunday `23:14 UTC`):** `Nested Loops` + `Clustered Index Key Lookup` with a `1 MB` memory grant, `avg_duration = 68,400 ms`, **`41.2M` logical reads per execution**, and **`890 MB` `tempdb` spill**.
3. **Root Cause Analysis (`06:15 UTC`):** Sunday night's low-volume maintenance job had called `sp_reconcile_daily_settlements` with `@merchant_tier = 'MICRO'` (`12` qualifying rows) right after a routine statistics update evicted the prior plan. SQL Server compiled and cached the optimal plan for 12 rows (`Nested Loops` + `Key Lookup`). Monday morning's `06:00 UTC` institutional run passed `@merchant_tier = 'ENTERPRISE'` (`4.8M` rows) and **reused `plan_id = 412`**, multiplying `4.8M` random key lookups by `8–9` pages each (`~41.2M` logical reads) and overflowing the `1 MB` sort grant into `tempdb`.

### Immediate Mitigation (`06:16 UTC` – `06:34 UTC`)

1. **Pinned Last-Known-Good Plan in Query Store (`06:16 UTC`):** Rather than running `DBCC FREEPROCCACHE` (which wipes *every* healthy plan across the database and creates a secondary compile storm) or blindly running `sp_recompile` (which risks re-sniffing another `'MICRO'` call), the on-call engineer forced the verified Hash Match plan in Query Store:
   ```sql
   EXEC sys.sp_query_store_force_plan
       @query_id = 1842,
       @plan_id  = 389;
   GO
   ```
2. **Recovery Verification (`06:17 UTC` – `06:34 UTC`):** Within **`45 seconds`**, active `SOS_SCHEDULER_YIELD` waits cleared, Azure SQL CPU dropped from **`99%` to `18%`**, queued ADF Change Tracking extracts caught up, and the `07:00 UTC` merchant payout batch cleared cleanly at **`06:34 UTC`** (`26 minutes` ahead of SLA breach).

### Permanent Fix & Institutionalized Guardrails

* **Covering Index Elimination:** Added `INCLUDE (net_amount_gbp, currency_code, settlement_status)` to `IX_payment_ledger_merchant_settled_cover` so *neither* the `MICRO` nor `ENTERPRISE` branch ever performs a `Key Lookup`.
* **Cardinality Branch Splitting (`sp_reconcile_enterprise` vs `sp_reconcile_micro`):** Refactored `sp_reconcile_daily_settlements` into a lightweight dispatcher calling two dedicated child procedures (and applied `OPTION (RECOMPILE)` on the remaining dynamic-filter statement) so `12`-row and `4.8M`-row workloads never share one cached plan; unforced the temporary Query Store pin afterward.
* **Automatic Plan Correction & Proactive Alerting:** Enabled `ALTER DATABASE CURRENT SET AUTOMATIC_TUNING (FORCE_LAST_GOOD_PLAN = ON);` and configured an Azure Monitor alert on Query Store plan regressions (`> 5x` logical read spike over 15 minutes).

---

## Stage 8 — Best Practices Checklist & Tough Interview Follow-Up Traps

### Production Readiness Checklist

* [ ] **Engine & Diagnostics:** `READ_COMMITTED_SNAPSHOT ON` + `CHANGE_TRACKING = ON` (`7 DAYS`); Query Store `READ_WRITE` with `WAIT_STATS_CAPTURE_MODE = ON`; `MAXDOP = 8`, `cost threshold = 50`, equal multi-file `tempdb` (IaaS/on-prem); Extended Events replacing Profiler.
* [ ] **T-SQL Patterns:** Zero `NOLOCK`, zero RBAR cursors on bulk sets, zero non-sargable `WHERE` functions; `#temp` tables for `> 100` rows; `SET XACT_ABORT ON` in `TRY...CATCH`; `ROWS BETWEEN` explicit window frames; `UPDLOCK, HOLDLOCK` `UPDATE`+`INSERT` upserts.
* [ ] **Testing & CI/CD:** `tSQLt` tests (`FakeTable`, `AssertEqualsTable`) passing in containerized CI; `SqlPackage /Action:Script` drift diff checked; OIDC WIF `.dacpac` publish with `BlockOnPossibleDataLoss=True`, `GenerateSmartDefaults=False`, `DropObjectsNotInSource=False`, `DatabaseLockTimeout=10`; Expand-and-Contract for breaking DDL.
* [ ] **Security & FinOps:** Entra ID auth only (`db_owner` banned in `PROD`); Always Encrypted (AKV CMK) + RLS + DDM; typed `sp_executesql`; covering/filtered indexes + `CCI` on historical archives.

### Tough Interview Follow-Up Traps

1. **What is the real difference between a `#temp` table, a `@table` variable, and a CTE—and why do `@table` variables still cause bad plans even in SQL Server 2019+/2022?**
   * *Trap:* Claiming "`#temp` tables live on disk in `tempdb`, `@table` variables live only in memory, and CTEs materialize an in-memory cache."
   * *Answer:* **All three myths are wrong.** Both `#temp` tables and `@table` variables are backed by `tempdb` (both stay in buffer pool memory unless spilled/large). A CTE is merely an inline **syntax alias**—it is re-evaluated every time it is referenced! Crucially, `#temp` tables maintain full **column distribution histograms (statistics)** and support explicit indexes, whereas `@table` variables have **no column statistics**. Even with SQL Server 2019+ *Table Variable Deferred Compilation* (which fixes the initial row-count estimate from `1` to `N`), `@table` variables still lack histogram skew data and trigger fixed-row-count estimation on recompiles/subsequent predicates—so FinScale bans `@table` variables for anything over `100` rows.

2. **Why did `SUM(net_amount_gbp) OVER (ORDER BY settled_at_utc)` run 10x slower and spill to `tempdb` when you omitted `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`?**
   * *Trap:* Assuming `ROWS` and `RANGE` are interchangeable aliases for running totals.
   * *Answer:* When `ORDER BY` is present without an explicit frame, ANSI SQL and T-SQL default to **`RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`**. `RANGE` performs logical tie-grouping (all rows with identical `settled_at_utc` get the same cumulative sum), which forces SQL Server's **Window Spool** operator to use an **on-disk `tempdb` worktable** instead of a lightweight in-memory spool! Adding `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` (with a unique tie-breaker like `ledger_id`) switches to an **in-memory spool** and eliminates `tempdb` I/O.

3. **Why can a standard T-SQL `MERGE` statement fail with Primary Key violation `2627` or silently insert duplicate rows under concurrent load?**
   * *Trap:* Believing `MERGE` executes as a single atomic lock across its `MATCHED` and `NOT MATCHED` branches.
   * *Answer:* Under default `READ COMMITTED` (and even `RCSI`), `MERGE` checks whether a row exists *before* acquiring exclusive write locks. Two concurrent sessions checking the same missing `merchant_id` both evaluate `WHEN NOT MATCHED` as true and both attempt `INSERT`, crashing with `2627` (or creating duplicate rows if there is no unique constraint). Fix it by adding `WITH (HOLDLOCK)` on the target table (`MERGE dbo.target WITH (HOLDLOCK) AS tgt`) or using FinScale's `BEGIN TRAN` + `UPDATE ... WITH (UPDLOCK, HOLDLOCK)` + `INSERT ... WHERE NOT EXISTS` pattern.

4. **Why is `WITH (NOLOCK)` banned in financial pipelines, and how does `READ_COMMITTED_SNAPSHOT` (`RCSI`) solve blocking without data corruption?**
   * *Trap:* Saying "`NOLOCK` only risks reading uncommitted rows that might roll back, which doesn't matter for already-settled ledger rows."
   * *Answer:* Even if *zero* transactions roll back, `WITH (NOLOCK)` (`READ UNCOMMITTED`) performs an allocation-order scan while writers are inserting into B-Tree indexes. When an insert triggers a **B-Tree page split**, rows move from page A to a new page B—causing a `NOLOCK` scan to either **skip committed rows completely** or **double-count the same row twice**! Enabling `READ_COMMITTED_SNAPSHOT ON` keeps writers from blocking readers via **row versioning** (readers read the exact committed snapshot as of statement start) with zero dirty reads and zero skipped/duplicated rows.

5. **Your `PROD` `.dacpac` deployment succeeded 20 minutes ago, and now an app bug surfaces. Why shouldn't you roll back by redeploying yesterday's `N-1.dacpac`?**
   * *Trap:* Treating `.dacpac` state-based deployment like a stateless Docker container rollback.
   * *Answer:* `SqlPackage` computes a **state diff** between the `.dacpac` model and the live `PROD` database. If Release `N` added a new table or column that production transactions have already populated, redeploying `N-1.dacpac` with `DropObjectsNotInSource=True` or `BlockOnPossibleDataLoss=False` will **DROP the new column/table and permanently destroy 20 minutes of live financial data** (or fail safely if `BlockOnPossibleDataLoss=True`). Always use **Expand-and-Contract** so `N-1` code remains compatible with `N` schema, and roll **forward** via a hotfix `.dacpac`!

6. **When should you pick a Clustered B-Tree, a Non-Clustered Covering/Filtered Index, or a Clustered Columnstore Index (`CCI`) on `500M`-row financial tables?**
   * *Trap:* Putting a `CCI` on an active OLTP transaction table or adding 12 wide `INCLUDE` indexes on a write-heavy table.
   * *Answer:* Active OLTP tables (`dbo.payment_ledger`) need a narrow, monotonic **Clustered B-Tree** (`BIGINT IDENTITY` / sequential key) for fast point lookups and minimal page splits, paired with selective **Covering (`INCLUDE`)** and **Filtered** (`WHERE status = 'PENDING'`) non-clustered indexes. Never put a `CCI` on high-churn OLTP row-by-row updates (delta-store fragmentation and delete-bitmap bloat kill latency). Reserve **`CCI`** for append/bulk-loaded analytical/archive tables (`dbo.payment_ledger_archive`, `> 1M` rows per partition) where batch-mode execution, `~10x` compression, and rowgroup `minmax` segment elimination shine.

7. **How do you tell the difference between Parameter Sniffing and Stale Statistics in an execution plan, and why does `UPDATE STATISTICS` fix one but not the other?**
   * *Trap:* Running `UPDATE STATISTICS` whenever any query slows down, or slapping `OPTION (RECOMPILE)` on every proc.
   * *Answer:* Inspect **Estimated Number of Rows vs. Actual Number of Rows** in the Actual Execution Plan and **Query Store**:
     * **Stale Statistics:** The `Estimated` rows are wildly wrong *for the current parameter value itself* (e.g., stats haven't updated since `100K` new rows arrived today, so SQL estimates `5` rows for a key that actually has `100K` rows). **Fix:** `UPDATE STATISTICS ... WITH FULLSCAN` (or async auto-update stats).
     * **Parameter Sniffing:** The `Estimated` rows were *accurate for the first caller's parameter* (`12` rows for `'MICRO'`), and the *cached plan* was simply reused for a wildly skewed later parameter (`4.8M` rows for `'ENTERPRISE'`). `UPDATE STATISTICS` only triggers a recompile—if the next caller happens to be `'MICRO'` again, the bad plan comes right back! **Fix:** Covering index eliminating the tipping point, cardinality branch-splitting, Query Store plan forcing (`sp_query_store_force_plan`), targeted `OPTION (RECOMPILE)` for extreme skew, or `OPTION (OPTIMIZE FOR UNKNOWN)` *only* when key density is uniform enough that an average plan fits all callers.

# Module 02: SQL Server Database DevOps (`.sqlproj`, DACPAC & `SqlPackage`)

![SQL Server DACPAC & SqlPackage Lifecycle](../../assets/azure-devops-diagrams/sql_dacpac_sqlpackage_lifecycle.webp)
> *Visual Reference: [SQL Server DACPAC & SqlPackage Lifecycle](../../assets/azure-devops-diagrams/sql_dacpac_sqlpackage_lifecycle.webp) — State-based schema compilation from `.sqlproj` to `.dacpac`, drift/deployment report generation, gated `SqlPackage` execution, and Expand-and-Contract recovery.*

> **Module Scope & Versions**: Targets **Azure SQL Database / SQL Server 2022**, **SDK-style `Microsoft.Build.Sql` (`2.4.0`)** on **.NET 8 SDK**, **`SqlPackage` `170.6.60`**, and **Azure DevOps `ubuntu-24.04` / `windows-2022`** agents (aligned with [`versions.json`](../../versions.json)).  
> **Code Classification**: Pipeline YAML (`azure-pipelines-dacpac.yml`), `.sqlproj`, `.publish.xml`, and SQL files in this directory are **executable project/pipeline artifacts** (with `<PLACEHOLDER>` server/database targets). Inline conceptual snippets in this README are marked `[Conceptual]`.  
> **Canonical Runnable Home**: Production multi-environment `.sqlproj`, Expand-and-Contract scripts, and gated `dacpac-deploy.yml` live in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md).

---

## 1. State-Based vs. Migration-Based Database DevOps

Enterprise data platforms commonly encounter two database delivery models:

| Dimension | State-Based (`.sqlproj` + DACPAC / `SqlPackage`) | Migration-Based (Flyway / Liquibase / DbUp) |
|---|---|---|
| **Source of Truth** | Desired end-state DDL in `.sqlproj` | Ordered, immutable `V001__*.sql`, `V002__*.sql` scripts |
| **Diff Calculation** | Computed dynamically at deploy time (`model.xml` vs live target schema) | Recorded in tracking table (`flyway_schema_history`); runs only unapplied scripts |
| **Idempotency** | Native for declarative DDL; Pre/Post scripts must be authored idempotently | Dependent on developer discipline and tracking table integrity |
| **Schema Drift Detection** | Built-in via `SqlPackage /Action:DriftReport` and `/Action:DeployReport` | Limited unless external drift checks are added |
| **Data Motion / Backfills** | Requires explicit `Script.PreDeployment.sql` / `Script.PostDeployment.sql` + Expand-and-Contract | Handled naturally inline within versioned SQL scripts |

---

## 2. Architecture & Build-Once-Deploy-Many Flow

```mermaid
flowchart TB
    Code["SQL Server Project<br/>.sqlproj + Tables +<br/>Procs"] -->|"dotnet build"| Dacpac["Immutable .dacpac<br/>(model.xml + Pre/Post<br/>SQL)"]
    Dacpac -->|"SqlPackage<br/>/Action:Script and<br/>DeployReport"| Preview["Deployment Plan<br/>deploy-script.sql +<br/>report.xml"]
    Preview -->|"DEV Auto-Apply"| DevDB[("Azure SQL DEV")]
    Preview -->|"DBA / Change Gate"| ProdApproval{"Manual Approval<br/>Review DROP / Rebuild"}
    ProdApproval -->|"Approved"| ProdDB[("Azure SQL PROD")]
```

### Core `SqlPackage` Actions

- **`/Action:Build` (via `dotnet build`)**: Compiles all `.sql` objects, validates cross-object references (views, procs, foreign keys), and bundles `Script.PreDeployment.sql` + `Script.PostDeployment.sql` into a single `.dacpac` zip archive.
- **`/Action:DriftReport`**: Compares the live target database against the schema registered when the last DACPAC was deployed (`msdb` / `sysdac_instances_internal`). Alerts if manual hotfixes occurred in PROD.
- **`/Action:DeployReport`**: Produces an XML summary of every `Create`, `Alter`, `Drop`, and `TableDataMotion` operation *before* touching the database.
- **`/Action:Script`**: Generates the exact T-SQL script `SqlPackage` would execute—essential for DBA change-advisory-board (CAB) review.
- **`/Action:Publish`**: Computes the diff against the live target and executes Pre-Deployment -> Schema Diff -> Post-Deployment.

---

## 3. CRITICAL: Why DACPAC Deployments Are NOT Automatically Reversible

A common and dangerous misconception is: *"If deployment `v1.4` breaks production, we can just re-run the pipeline for `v1.3` DACPAC to roll back."* **This is false.**

### Why Re-Publishing an Older DACPAC Fails or Destroys Data

1. **No Undo Log or Reverse-Diff Artifact**: A `.dacpac` only contains the *desired end-state schema* of that build (`model.xml`), not an ordered down-migration script. `SqlPackage` computes a forward diff from the **current live schema** to the target `.dacpac`.
2. **`BlockOnPossibleDataLoss=True` Blocks Rollback**: Suppose `v1.4` added `COLUMN RiskScore` (and backfilled rows), and you try to "roll back" by deploying `v1.3` (which lacks `RiskScore`). Because `v1.3` does not define `RiskScore`, `SqlPackage` treats `RiskScore` as an object to **DROP**. With the production safety default `BlockOnPossibleDataLoss=True`, `SqlPackage` **aborts with error `SQL72014` / `Block on possible data loss`**.
3. **`BlockOnPossibleDataLoss=False` Permanently Destroys Data**: If someone forces `BlockOnPossibleDataLoss=False` (or `DropObjectsNotInSource=True`), `SqlPackage` executes `ALTER TABLE ... DROP COLUMN RiskScore` or `DROP TABLE ...`, permanently erasing production data written after `v1.4` went live.
4. **Irreversible Pre/Post-Deployment DML & Type Narrowing**: `TRUNCATE`, `DELETE`, `UPDATE` backfill logic, or column narrowing (`VARCHAR(200) -> VARCHAR(50)`) cannot be undone by comparing DDL metadata.
5. **Table Rebuild / Data Motion Locks**: Changing column order or identity properties forces `SqlPackage` to create `tmp_ms_xx_TableName`, copy all rows, drop the original table, and rename—causing massive transaction-log growth and blocking locks if not caught in `/Action:DeployReport`.

---

## 4. Safe Expand-and-Contract & Rollback Patterns

To achieve **zero-downtime, genuinely reversible** schema changes in Azure SQL / SQL Server, apply the **Expand-and-Contract** pattern across multiple releases (see executable T-SQL in [`examples/expand_contract_migration.sql`](examples/expand_contract_migration.sql)):

1. **Release N — EXPAND (Backward-Compatible)**:
   - Add new nullable column(s) or new tables without removing or altering existing columns.
   - Optionally add a synchronization trigger or computed/view abstraction so legacy writers and new readers stay consistent.
   - Backfill historical rows in **small throttled batches** (`TOP (10000)` inside a loop) to avoid transaction-log exhaustion.
   - *Rollback safety*: If Release N app code fails, redeploying Release N-1 app code works immediately because old columns are untouched.
2. **Release N+1 — CUTOVER (Application & ETL Switch)**:
   - Update stored procedures, ADF pipelines, and APIs to read from and write to the new schema structure.
   - Maintain a soak period (e.g., 7–14 days) where old columns are still populated or retained as fallback.
3. **Release N+2 — CONTRACT (Cleanup After Rollback Window Closes)**:
   - Remove synchronization triggers/views and drop deprecated columns **only after** telemetry confirms zero legacy readers and PITR backup retention covers the soak window.

### Approved Production Rollback Strategies

| Scenario | Safe Recovery Action | Why It Works |
|---|---|---|
| **Breaking Stored Proc / View logic** | Deploy **Forward-Fix DACPAC** (`v1.4.1`) reverting only the proc/view DDL | `CREATE OR ALTER PROCEDURE` / `ALTER VIEW` does not cause table data loss |
| **Table / Column Drop or Corrupt Backfill** | **Azure SQL Point-in-Time Restore (PITR)** to pre-deployment timestamp + delta replay | Restores intact data state without relying on `SqlPackage` diff reversal |
| **Pre-Apply Prevention** | Mandatory `/Action:Script` + `/Action:DeployReport` inspection gate in PROD | Blocks unexpected `TableDataMotion` or `Drop` operations *before* execution |
| **Post-Deploy Data Regression Check** | *(Migrated from legacy Module 03)* Execute automated row-count, null-rate, and aggregate parity checks (`SUM`/`COUNT` diff) after DEV/UAT publish | Catches silent semantic regressions before PROD promotion |

---

## 5. Module Files Walkthrough

- **[`azure-pipelines-dacpac.yml`](azure-pipelines-dacpac.yml)**: Multi-stage Azure Pipelines YAML using `.NET 8`, `dotnet build` on `EnterpriseAnalyticsDb.sqlproj`, `SqlPackage` script/report generation, and environment-gated deployment.
- **[`sqlproj/EnterpriseAnalyticsDb.sqlproj`](sqlproj/EnterpriseAnalyticsDb.sqlproj)**: Modern SDK-style `Microsoft.Build.Sql` project targeting `SqlAzureV12DatabaseSchemaProvider` (compiles cross-platform on Linux `ubuntu-22.04` agents—no Windows Visual Studio build server required!).
- **[`sqlproj/dbo/Tables/CustomerTransactions.sql`](sqlproj/dbo/Tables/CustomerTransactions.sql)**: Sample partitioned/indexed ledger table DDL.
- **[`sqlproj/Scripts/Script.PreDeployment.sql`](sqlproj/Scripts/Script.PreDeployment.sql)** & **[`sqlproj/Scripts/Script.PostDeployment.sql`](sqlproj/Scripts/Script.PostDeployment.sql)**: Idempotent SQLCMD-variable-aware pre/post-deployment scripts (`MERGE` seed data, environment guards).
- **[`sqlproj/PublishProfiles/dev.publish.xml`](sqlproj/PublishProfiles/dev.publish.xml)** & **[`sqlproj/PublishProfiles/prod.publish.xml`](sqlproj/PublishProfiles/prod.publish.xml)**: Environment-specific publish profiles (`BlockOnPossibleDataLoss=True` in both; `DropObjectsNotInSource=False` in PROD).
- **[`examples/expand_contract_migration.sql`](examples/expand_contract_migration.sql)**: Complete 3-phase Expand, Batched Backfill, and Contract T-SQL script.

---

## 6. Production Anti-Patterns vs Standards

| Area | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Data Loss Guard** | Setting `BlockOnPossibleDataLoss=False` and `DropObjectsNotInSource=True` globally in PROD | Keep `BlockOnPossibleDataLoss=True` and `DropObjectsNotInSource=False`; drop legacy objects via controlled `PreDeployment` / Contract releases | Prevents accidental wiping of ad-hoc tables, audit schemas, or renamed columns |
| **Pre/Post Scripts** | Writing bare `INSERT INTO dbo.Lookup VALUES (...)` in `Script.PostDeployment.sql` | Use idempotent `MERGE` or `IF NOT EXISTS` + `$(Environment)` SQLCMD variable guards | Prevents PK violation failures on every subsequent DACPAC deployment |
| **Schema Review** | Blindly running `/Action:Publish` in PROD without previewing DDL | Generate `/Action:DeployReport` + `/Action:Script` in CI, publish as artifact, and require DBA/Lead approval | Prevents multi-hour `tmp_ms_xx` table rebuilds during peak trading hours |
| **Build Toolchain** | Requiring legacy Visual Studio 2019 Windows agents for `.sqlproj` builds | Adopt SDK-style `Microsoft.Build.Sql` + `ubuntu-22.04` agents with `SqlPackage` Linux CLI | Cuts agent startup cost and aligns database CI with standard Linux pipelines |

---

## 7. Common Failure Scenarios & Troubleshooting

1. **Error `SQL72014`: `.Net SqlClient Data Provider: Msg 50000, Level 16... Rows were detected. The schema update is terminating because data loss might occur.`**
   - *Cause*: Target table has rows and the DACPAC attempts to drop a column, narrow a type, or drop a table while `BlockOnPossibleDataLoss=True`.
   - *Fix*: Inspect `/Action:DeployReport` to locate the destructive `Alter`/`Drop`. Refactor into an **Expand-and-Contract** release rather than disabling `BlockOnPossibleDataLoss`.
2. **Error `SQL71501`: Unresolved reference to object `[other_db].[dbo].[Table]` or `master` system views**
   - *Cause*: Cross-database or system references lack `<DatabaseSqlCmdVariable>` or `<ArtifactReference>` (`SystemDacpacs`) in `.sqlproj`.
   - *Fix*: Add `<PackageReference Include="Microsoft.SqlServer.Dacpacs.Azure.Master" Version="160.2.1" />` (for Azure SQL) or reference sibling `.dacpac` artifacts cleanly.
3. **Post-Deployment `Timeout expired` on Large Reference Table `MERGE`**
   - *Cause*: `Script.PostDeployment.sql` performs unindexed `MERGE` or updates millions of rows in a single transaction.
   - *Fix*: Keep `Script.PostDeployment.sql` strictly for small metadata/lookup tables (<10k rows); run large data migrations in batched asynchronous jobs or throttled `WHILE` loops.

---

## 8. Official Documentation References

- [Microsoft.Build.Sql SDK-Style SQL Projects](https://learn.microsoft.com/en-us/sql/tools/sql-database-projects/concepts/sdk-style-projects)
- [SqlPackage CLI Reference (Publish, Script, DeployReport, DriftReport)](https://learn.microsoft.com/en-us/sql/tools/sqlpackage/sqlpackage)
- [SqlPackage Publish Parameters & Properties](https://learn.microsoft.com/en-us/sql/tools/sqlpackage/sqlpackage-publish)
- [Azure SQL Database Point-in-Time Restore (PITR)](https://learn.microsoft.com/en-us/azure/azure-sql/database/recovery-using-backups)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*

# 🚨 Production Runbook 10: DACPAC Deployment Failures, Schema Conflicts & Drift Triage

> **Incident Severity**: `SEV-2`  
> **Domain**: SQL Server / Azure SQL Database DevOps  
> **Target Systems**: `SqlPackage` CLI, `.sqlproj` (`Microsoft.Build.Sql` / SSDT), `SqlAzureDacpacDeployment@1`, Azure SQL Database / SQL Managed Instance  
> **Objective**: Resolve `SqlPackage` deployment blocks (`BlockOnPossibleDataLoss`, `DropObjectsNotInSource`, unresolved references, and out-of-band drift) safely without corrupting production tables or dropping live data.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert:<br/>SqlPackage<br/>/ DACPAC Publish<br/>Failed on Target<br/>Database"] --> ErrorClass{"SqlPackage Error<br/>Category?"}

    ErrorClass -->|"Data Loss / Table<br/>Rebuild Blocked"| CheckDiff["Step 1: Run<br/>SqlPackage<br/>/Action:Script and<br/>/Action:DeployReport"]
    ErrorClass -->|"Drift Detected /<br/>Extra Target<br/>Objects"| DriftAudit["Step 1: Run<br/>SqlPackage<br/>/Action:DriftReport<br/>or Compare Schema"]
    ErrorClass -->|"SQL71501<br/>Unresolved<br/>Reference"| FixSqlProj["Step 1: Check<br/>Database<br/>References<br/>master.dacpac /<br/>Cross-DB<br/>Variables"]
    ErrorClass -->|"Pre /<br/>Post-Deployment<br/>Script Failure"| CheckIdempotency["Step 1: Inspect<br/>PostDeployment SQL<br/>Idempotency and<br/>XACT_ABORT"]

    CheckDiff --> RefactorEC["Refactor Breaking DDL<br/>into Expand-and-Contract<br/>Pattern"]
    DriftAudit --> BackportGit["Backport Approved Prod<br/>Objects into Git<br/>.sqlproj (Do Not<br/>Auto-Drop)"]
    FixSqlProj --> RebuildDacpac["Add Missing<br/>DacpacPackageRef and<br/>Rebuild"]
    CheckIdempotency --> FixMerge["Wrap Script in<br/>Idempotent Guard /<br/>MERGE"]
```

---

## 1. Incident Description

`SqlPackage` compares a compiled `.dacpac` schema model against a live target database (`sys.*` catalog metadata) and generates an incremental T-SQL deployment plan. Unlike migration-based tools (Flyway/Liquibase), **state-based DACPAC deployments fail immediately** if:
- A column change forces a table rebuild or potential truncation (`BlockOnPossibleDataLoss=true`).
- An operations engineer added an index, user, or hotfix view directly in Production (`Drift` / `DropObjectsNotInSource`).
- A `.sqlproj` build or publish lacks cross-database `.dacpac` references (`SQL71501`) or SQLCMD variable bindings.
- A non-idempotent `Script.PostDeployment.sql` script fails on second execution (`Violation of PRIMARY KEY constraint`).

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production DACPAC failed mid-execution leaving views/procedures invalid or blocking an emergency schema hotfix. | 15 minutes | PagerDuty + DBA On-Call |
| **`SEV-2` (High)** | Production DACPAC blocked cleanly at pre-deployment validation (`DeployReport` / data-loss check), halting scheduled release. | 30 minutes | `#dataops-alerts` + Database Developer |
| **`SEV-3` (Medium)** | Dev/Test `.sqlproj` build failure (`SQL71501`) or non-prod drift warning. | 4 hours | PR comment / Team chat |

---

## 3. Symptoms

- `SqlPackage` or `SqlAzureDacpacDeployment@1` exits non-zero with errors such as:
  - `*** The column [dbo].[Orders].[LegacyCode] is being dropped, data loss could occur.`
  - `SQL72014: Column 'Amount' cannot be modified because it is not nullable and no default exists.`
  - `SQL71501: Procedure: [dbo].[usp_LoadFact] has an unresolved reference to object [SalesRef].[dbo].[DimCurrency].`
  - `SQL72035: Target database has drifted from its registered DACPAC version.`
  - `Violation of PRIMARY KEY constraint 'PK_DimStatus'. Cannot insert duplicate key in object 'dbo.DimStatus'.`

---

## 4. Immediate Containment

1. **Never Bypass `BlockOnPossibleDataLoss`**: Keep `/p:BlockOnPossibleDataLoss=true` and `/p:DropObjectsNotInSource=false` enforced on all production publish profiles.
2. **Generate Read-Only Script & DeployReport First**: Before making any manual change, run `SqlPackage /Action:Script` and `/Action:DeployReport` to see every `DROP`, `ALTER`, and `TableRebuild` `SqlPackage` plans to execute.
3. **Preserve Target Objects During Drift**: Never enable `/p:DropObjectsNotInSource=true` to clear drift; it can silently drop production Entra database users, ad-hoc performance indexes, or Query Store/audit objects.

---

## 5. Diagnostic Commands

### Bash (`SqlPackage` Script, DeployReport, and DriftReport)
```bash
# 1. Generate human-readable T-SQL diff script without modifying target DB
sqlpackage /Action:Script \
  /SourceFile:"./build/EnterpriseDW.dacpac" \
  /Profile:"./profiles/prod.publish.xml" \
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" \
  /OutputPath:"./diagnostics/deploy_preview.sql"

# 2. Generate XML DeployReport to inspect Operations (Alter, Drop, TableRebuild)
sqlpackage /Action:DeployReport \
  /SourceFile:"./build/EnterpriseDW.dacpac" \
  /Profile:"./profiles/prod.publish.xml" \
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" \
  /OutputPath:"./diagnostics/deploy_report.xml"

# 3. Generate DriftReport (requires RegisterDataTierApplication=True on prior deployments)
sqlpackage /Action:DriftReport \
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" \
  /OutputPath:"./diagnostics/drift_report.xml"
```

### PowerShell (Parse `DeployReport.xml` for Risky Operations & Extract Live Schema)
```powershell
# Parse DeployReport.xml for any Drop, TableRebuild, or PotentialDataLoss warnings
[xml]$report = Get-Content ".\diagnostics\deploy_report.xml"
$report.DeploymentReport.Operations.Operation |
  Where-Object { $_.Name -in @("Drop", "TableRebuild", "DataLoss") } |
  Select-Object Name, @{n="Object";e={$_.Item.Value}}

# Extract live target schema into a diagnostic DACPAC for offline Schema Compare
sqlpackage /Action:Extract `
  /TargetConnectionString:"Server=tcp:<SQL_SERVER>.database.windows.net,1433;Database=<DB_NAME>;Authentication=Active Directory Default;" \
  /TargetFile:".\diagnostics\prod_live_snapshot.dacpac"
```

### SQL (Inspect Drift Candidates & Registered DAC Metadata)
```sql
-- Check registered DACPAC version in target SQL Server / Azure SQL
SELECT instance_name, type_version, create_date
FROM msdb.dbo.sysdac_instances
WHERE instance_name = DB_NAME();

-- Find recently modified database objects (last 7 days) causing unexpected drift
SELECT s.name AS schema_name, o.name AS object_name, o.type_desc, o.modify_date
FROM sys.objects o
JOIN sys.schemas s ON o.schema_id = s.schema_id
WHERE o.is_ms_shipped = 0
  AND o.modify_date >= DATEADD(day, -7, GETUTCDATE())
ORDER BY o.modify_date DESC;
```

### Azure CLI (Verify Azure SQL Deployment Connectivity & Firewall Access)
```bash
# Confirm target Azure SQL server status and allow-service-access settings
az sql server show \
  --resource-group "<RG_NAME>" \
  --name "<SQL_SERVER_NAME>" \
  --query "{fqdn:fullyQualifiedDomainName, state:state, publicNetworkAccess:publicNetworkAccess}" \
  -o table
```

---

## 6. Logs and Telemetry to Inspect

- **Azure Pipelines Build & Deploy Artifact (`deploy_report.xml` / `deploy_preview.sql`)**: Inspect exact `Alter` vs `TableRebuild` statements generated by `SqlPackage`.
- **SQL Server Error Log / Azure SQL Auditing**: Check `Audit` logs for `SCHEMA_OBJECT_CHANGE_GROUP` events showing who performed an out-of-band `CREATE`/`ALTER` in Azure Portal or SSMS.
- **MSBuild Diagnostic Output (`dotnet build -v detailed`)**: Shows unresolved `.dacpac` reference paths or mismatched `<DSP>` target platform (`SqlAzureV12DatabaseSchemaProvider` vs `Sql160DatabaseSchemaProvider`).

---

## 7. Root Cause Possibilities

1. **Table Column Ordering or Narrowing Type Change**: Changing column position in `CREATE TABLE` or narrowing `NVARCHAR(200)` -> `NVARCHAR(50)` causes `SqlPackage` to trigger a full table rebuild (`tmp_ms_xx_*`) or halt on potential truncation.
2. **Adding `NOT NULL` Column Without `DEFAULT`**: Target table already contains rows; adding `NOT NULL` without a default constraint fails deployment.
3. **Out-of-Band Emergency Index or Hotfix**: An index or Entra user created directly in Prod causes `SqlPackage` to report drift or attempt to drop it if `DropObjectsNotInSource=true` is misconfigured.
4. **Non-Idempotent Post-Deployment Seed Data**: `Script.PostDeployment.sql` uses bare `INSERT INTO` instead of `MERGE` or `IF NOT EXISTS`.

---

## 8. Recovery Steps

### Step 1: Fix Breaking Schema Changes with Expand-and-Contract
Instead of changing column order or dropping/narrowing in place:
```sql
-- In .sqlproj table definition: append new column at the end as NULL (or NOT NULL WITH DEFAULT)
CREATE TABLE [dbo].[FactPayments]
(
    [PaymentId]      BIGINT NOT NULL PRIMARY KEY,
    [Amount]         DECIMAL(18, 2) NOT NULL,
    [CurrencyCode]   CHAR(3) NOT NULL CONSTRAINT [DF_FactPayments_Currency] DEFAULT ('EUR'),
    [CorrelationId]  UNIQUEIDENTIFIER NULL  -- Safe additive expand
);
```

### Step 2: Reconcile Out-of-Band Drift Back into `.sqlproj`
1. Run `SqlPackage /Action:Extract` on Production (or Visual Studio / Azure Data Studio Schema Compare) to inspect the out-of-band object.
2. Commit the approved index/object into `.sqlproj` via PR—**or** if it was temporary debug debris, remove it cleanly via a controlled migration script.
3. Configure `prod.publish.xml` to exclude external runtime-managed objects:
   ```xml
   <ExcludeObjectTypes>Users;Logins;RoleMembership;Permissions</ExcludeObjectTypes>
   ```
   (when database users/roles are managed by a separate IaC/Entra provisioning step).

### Step 3: Make `Script.PostDeployment.sql` Strictly Idempotent
```sql
-- Safe idempotent seed table MERGE
SET XACT_ABORT ON;
MERGE INTO [dbo].[DimStatus] AS target
USING (VALUES
    (1, N'PENDING'),
    (2, N'SETTLED'),
    (3, N'FAILED')
) AS source ([StatusId], [StatusName])
ON target.[StatusId] = source.[StatusId]
WHEN MATCHED AND target.[StatusName] <> source.[StatusName] THEN
    UPDATE SET target.[StatusName] = source.[StatusName]
WHEN NOT MATCHED BY TARGET THEN
    INSERT ([StatusId], [StatusName]) VALUES (source.[StatusId], source.[StatusName]);
```

---

## 9. Validation Steps

- [ ] `dotnet build MyDb.sqlproj -c Release` compiles cleanly with zero `SQL71501` warnings.
- [ ] `SqlPackage /Action:DeployReport` against Staging/Pre-Prod shows zero unexpected `Drop` or `TableRebuild` operations.
- [ ] `SqlPackage /Action:Publish` executes cleanly twice in a row (verifying idempotency of pre/post-deployment scripts).

---

## 10. Prevention Measures

- **Automated PR `DeployReport` Gate**: Run `SqlPackage /Action:DeployReport` against an ephemeral/staging shadow DB on every PR and block merge if `TableRebuild` or `Drop` appears without an explicit architectural waiver tag.
- **Keep `BlockOnPossibleDataLoss=true`**: Enforce inside `prod.publish.xml` and pipeline parameters.
- **Database Permissions Separation**: Either manage Entra users via declarative post-deployment scripts with `IF DATABASE_PRINCIPAL_ID(...) IS NULL` or exclude `Users;RoleMembership` in `publish.xml` so DACPAC never drops runtime Managed Identities.

---

## 11. Escalation Criteria

- Escalate to **Database DevOps Lead & Principal DBA (`SEV-1`)** if:
  - Production `SqlPackage` failed mid-script leaving database objects in an inconsistent state.
  - A multi-terabyte fact table requires an unavoidable column type change that needs an online shadow-table swap strategy.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: DACPAC Deployment Failure / Schema Conflict
- **Incident ID**: INC-YYYY-XXXX
- **Database / `.sqlproj`**: `<db_name> / <sqlproj_name>`
- **SqlPackage Error Code**: `<SQL72xxx / SQL71501>`
- **Root Cause**: [TableRebuild blocked / Out-of-band drift / Unresolved reference / Non-idempotent PostDeploy]
- **Action Items**:
  1. [ ] Refactor breaking DDL into multi-release Expand-and-Contract.
  2. [ ] Backport any legitimate Prod drift into Git `.sqlproj`.
  3. [ ] Add `DeployReport` automated check to PR validation pipeline.
```

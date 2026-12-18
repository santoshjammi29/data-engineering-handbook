# Lab 03: SQL Server Database Projects (`.sqlproj`), DACPAC Build, `SqlPackage` & Expand-Contract

> **Level**: `L2 (Practitioner)` | **Estimated Time**: 90 minutes  
> **Prerequisites**: .NET 8 SDK (`dotnet`), `Microsoft.SqlPackage` CLI (`dotnet tool install -g microsoft.sqlpackage`)  
> **Flagship Reference**: [`sql/EnterpriseBankingDwh/`](../projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh/)

---

## Learning Objectives
1. Compile an SDK-style **`Microsoft.Build.Sql`** `.sqlproj` into an immutable `.dacpac` artifact.
2. Generate a `SqlPackage /Action:DeployReport` XML and `/Action:Script` dry-run prior to production execution.
3. Understand why DACPAC deployments are **not automatically reversible** and implement an **Expand-and-Contract** zero-downtime migration.

---

## Exercises

### Exercise 3.1 — Build the Flagship `.sqlproj` into a DACPAC
Navigate to the flagship SQL project and build the release DACPAC:
```bash
cd projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh
dotnet build EnterpriseBankingDwh.sqlproj --configuration Release --output /tmp/lab03-dacpac
ls -lh /tmp/lab03-dacpac/
```

### Exercise 3.2 — Inspect Production Publish Profile Safety Guards
Open [`PublishProfiles/prod.publish.xml`](../projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh/PublishProfiles/prod.publish.xml) and verify:
- `<BlockOnPossibleDataLoss>True</BlockOnPossibleDataLoss>`
- `<DropObjectsNotInSource>False</DropObjectsNotInSource>`
- `<DoNotAlterChangeDataCaptureObjects>True</DoNotAlterChangeDataCaptureObjects>`

### Exercise 3.3 — Design an Expand-and-Contract Column Rename
Suppose `[dbo].[Transactions].[SourceSystem]` must be renamed to `[SourceChannel]` without breaking active ADF/Databricks readers:
1. **Release N (Expand)**: Add `[SourceChannel] VARCHAR(32) NULL`, deploy a trigger or backfill job copying `SourceSystem -> SourceChannel`, update stored procedures to dual-write both columns.
2. **Release N+1 (Migrate Consumers)**: Point all downstream readers (`usp_UpsertDailyLedger`, Databricks jobs) to `[SourceChannel]`.
3. **Release N+2 (Contract)**: Enforce `NOT NULL` on `[SourceChannel]` and drop `[SourceSystem]` in a dedicated cleanup release after confirming zero reads.

---

## Verification Commands

```bash
# 1. Verify XML validity of .sqlproj and publish profiles
python3 -c "
import xml.etree.ElementTree as ET, pathlib
root = pathlib.Path('projects/enterprise-azure-data-platform-devops/sql/EnterpriseBankingDwh')
for f in [root / 'EnterpriseBankingDwh.sqlproj', *(root / 'PublishProfiles').glob('*.xml')]:
    ET.parse(f)
    print('PASS XML:', f)
"

# 2. Verify SqlPackage CLI availability and test DeployReport syntax (against a test Azure SQL DB)
sqlpackage /Version
# Example dry-run command (replace <TOKEN> with az account get-access-token output in test subscription):
# sqlpackage /Action:DeployReport /SourceFile:/tmp/lab03-dacpac/EnterpriseBankingDwh.dacpac \
#   /TargetServerName:sql-ebdp-dev-01.database.windows.net /TargetDatabaseName:EnterpriseBankingDwh \
#   /AccessToken:"$ACCESS_TOKEN" /Profile:PublishProfiles/dev.publish.xml /OutputPath:/tmp/DeployReport.xml
```

---

## Deliverables
- [ ] `EnterpriseBankingDwh.dacpac` compiled cleanly with zero build warnings (`TreatWarningsAsErrors=true`).
- [ ] Verified `BlockOnPossibleDataLoss=True` and `DropObjectsNotInSource=False` in `prod.publish.xml`.
- [ ] Written 3-phase Expand-and-Contract migration plan avoiding `SqlPackage` data-loss blocks.

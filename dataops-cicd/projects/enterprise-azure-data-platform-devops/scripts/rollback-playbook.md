# Enterprise Banking Data Platform (EBDP) — Production Rollback Playbook

> **Scope**: Coordinated recovery across Terraform IaC, Azure SQL DACPAC (`EnterpriseBankingDwh`), Azure Data Factory (ARM), Logic Apps (Standard & Consumption), and Databricks/Fabric artifacts.  
> **Critical Invariant**: SQL DACPAC deployments are **forward-only** (not automatically reversible). Never assume a previous `.dacpac` can cleanly downgrade a table or drop a new column without data loss.

---

## 1. Rollback Decision Matrix

| Workload Layer | Automatically Reversible? | Primary Safe Rollback Mechanism | Estimated Recovery Time |
|---|---|---|---|
| **Azure Data Factory (ARM)** | Yes (re-deploy previous tag) | Stop triggers -> deploy last-known-good `ARMTemplateForFactory.json` artifact -> restart triggers | 5–10 min |
| **Logic Apps Standard** | Yes (previous zip artifact) | Redeploy previous build's `logicapp-standard-<env>.zip` (or swap staging slot) | 3–5 min |
| **Logic Apps Consumption** | Yes (ARM template) | Redeploy previous Git-tagged `template.json` + parameter file | 3–5 min |
| **Databricks DABs / Fabric** | Yes (code + job config) | `git checkout <last-good-sha>` -> `databricks bundle deploy -t <env>` | 5 min |
| **Terraform Infrastructure** | Partial (stateful!) | Revert PR in Git -> `terraform plan` (verify zero destructive storage/DB replacement!) -> `terraform apply` | 10–20 min |
| **SQL Server DACPAC** | **No** (forward-only) | **Option A**: Forward-fix hotfix PR (revert stored proc / view, keep additive columns). **Option B**: Azure SQL Point-in-Time Restore (PITR) to pre-deploy UTC timestamp | 10–45 min |

---

## 2. Step-by-Step Rollback Procedures

### 2.1 Azure SQL DACPAC Rollback (Forward-Fix vs PITR)

> [!CAUTION]
> Never set `BlockOnPossibleDataLoss=False` or `DropObjectsNotInSource=True` during an emergency rollback. Doing so can truncate columns or drop tables added in the failed release.

1. **Assess Blast Radius** using `DeployReport-<env>.xml` and `[dbo].[DeploymentAuditLog]`:
   ```sql
   SELECT TOP (20)
       AuditId, EnvironmentName, ReleaseVersion, Phase, ExecutedUtc
   FROM [dbo].[DeploymentAuditLog]
   ORDER BY AuditId DESC;
   ```
2. **If failure is in a Stored Procedure / View / Non-Destructive Object (Preferred)**:
   - Execute `git revert <bad-commit-sha>` on a `hotfix/sql-revert` branch.
   - Merge via emergency PR so CI builds a **new forward `.dacpac`** restoring the prior procedure definition.
3. **If data corruption or destructive table alteration occurred (PITR)**:
   - Identify exact `PRE_DEPLOY` UTC timestamp from `DeploymentAuditLog`.
   - Restore to a new side-by-side database first, verify row counts, then rename:
   ```bash
   az sql db restore \
     --resource-group rg-ebdp-prod-uksouth \
     --server sql-ebdp-prod-01 \
     --name EnterpriseBankingDwh \
     --dest-name EnterpriseBankingDwh_Recovery \
     --time "2026-12-01T14:10:00Z"
   ```

### 2.2 Azure Data Factory & Logic Apps Rollback

```powershell
# 1. Stop triggers before rolling back ADF ARM template
./adf/scripts/Manage-AdfTriggers.ps1 `
  -ResourceGroupName "rg-ebdp-prod-uksouth" `
  -DataFactoryName "adf-ebdp-prod-01" `
  -Action Stop

# 2. Redeploy last-known-good Logic App Standard package from previous pipeline artifact
az logicapp deployment source config-zip `
  --resource-group rg-ebdp-prod-uksouth `
  --name logic-ebdp-prod-alerts-01 `
  --src ./artifacts/last-known-good/logicapp-standard-prod.zip
```

### 2.3 Terraform Rollback Guardrail

1. **Never** run `terraform destroy` on a stateful environment (`uat`/`prod`).
2. Revert the infrastructure commit in Git (`git revert <commit>`), trigger `PR_Validation`, and inspect `terraform plan` output carefully for any `-/+ destroy and then create replacement` diff on `azurerm_storage_account` or `azurerm_mssql_database`.
3. Only proceed with `terraform apply` once destructive diffs are verified safe or moved via `terraform state mv`.

### 2.4 Post-Rollback Verification

```powershell
./scripts/verify-deployment.ps1 -Environment prod -ResourceGroupName rg-ebdp-prod-uksouth
```

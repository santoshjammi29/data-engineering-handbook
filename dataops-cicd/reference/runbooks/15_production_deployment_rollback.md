# 🚨 Production Runbook 15: Multi-Workload Production Deployment Rollback Orchestration

> **Incident Severity**: `SEV-1`  
> **Domain**: Release Management & Coordinated Rollback Engineering  
> **Target Systems**: Azure DevOps Multi-Stage Pipelines, Terraform (`azurerm`), Azure SQL DACPAC (`SqlPackage`), Azure Data Factory (ADF), Azure Logic Apps (Consumption/Standard), Databricks Asset Bundles (DABs)  
> **Objective**: Execute an orderly, dependency-safe rollback (or forward-only recovery) across coupled infrastructure, database schema, integration, and orchestration layers during a failed production release.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert:<br/>Production Release<br/>Caused Outage or<br/>Failed Post-Deploy<br/>Smoke Tests"] --> Freeze["Step 1: Freeze All<br/>Pending Pipelines and<br/>Acquire Incident<br/>Commander Lead"]
    Freeze --> AssessScope{"Which Layers Were<br/>Mutated?"}

    AssessScope -->|"Compute / Logic<br/>Apps / DABs / ADF"| AppRollback["Re-Deploy Last Known<br/>Good Git Tag /<br/>Artifact or Swap<br/>Deployment Slot"]
    AssessScope -->|"Azure SQL DACPAC<br/>(Schema Mutated)"| SchemaCheck{"Was Data Dropped or<br/>Breaking DDL Applied?"}
    AssessScope -->|"Terraform IaC<br/>(Infra Mutated)"| InfraCheck{"Were Stateful<br/>Resources Destroyed or<br/>Config Changed?"}

    SchemaCheck -->|"No Data Loss: Additive /<br/>Proc Bug"| ForwardSQL["Execute Forward-Only<br/>Fix Commit (Never<br/>Blindly Re-Deploy Old<br/>DACPAC)"]
    SchemaCheck -->|"Data Loss /<br/>Corrupt Table"| PITR["Execute Azure SQL PITR<br/>Side-by-Side Restore<br/>and Swap"]

    InfraCheck -->|"Config / RBAC /<br/>Firewall Change"| RevertTF["Git Revert HCL Commit<br/>and Run Reviewed<br/>Terraform Plan + Apply"]
    InfraCheck -->|"Stateful Resource<br/>Deleted"| RestoreBackup["Recover Soft-Deleted<br/>KV / Storage Blob /<br/>PITR SQL Before<br/>Terraform Import"]

    AppRollback --> VerifyEndToEnd["Run Smoke Tests and<br/>Re-Enable Triggers"]
    ForwardSQL --> VerifyEndToEnd
    PITR --> VerifyEndToEnd
    RevertTF --> VerifyEndToEnd
    RestoreBackup --> VerifyEndToEnd
```

---

## 1. Incident Description

Modern Azure data platforms deploy interdependent layers in a single release window: **Terraform** provisions infrastructure/RBAC, **DACPAC (`SqlPackage`)** updates relational schemas/stored procedures, **Databricks DABs** deploys Spark jobs, **ADF** updates ingestion pipelines/triggers, and **Logic Apps** updates event-driven integrations.

A naive "click Redeploy on the previous pipeline run" across all layers simultaneously is **dangerous**:
- **DACPAC schemas are NOT automatically reversible**—redeploying an old DACPAC over a newer table can fail on new constraints or silently drop newly added columns/data if `BlockOnPossibleDataLoss=False`.
- **ADF triggers** may restart against an older database schema that lacks a column the restored ADF pipeline expects.
- **Terraform** state must never be reverted by restoring an old state file over live modified Azure resources; rollback must happen via **Git revert + `terraform plan` + `terraform apply`**.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Failed production release actively breaking live data pipelines, SLAs, customer APIs, or reporting integrity. | 15 minutes | PagerDuty + Incident Commander + CAB Lead |
| **`SEV-2` (High)** | Release failed during Canary/Post-Deploy validation with partial changes applied in Prod; no immediate customer outage but release stuck. | 30 minutes | `#platform-incidents` + Release Lead |
| **`SEV-3` (Medium)** | Staging/Pre-Prod multi-workload deployment failed cleanly, requiring coordinated branch revert before Prod promotion. | 4 hours | `#devops-support` |

---

## 3. Symptoms

- Post-deployment synthetic smoke tests fail immediately after a production release stage completes.
- Cascading failures across layers: e.g., ADF `Copy` / `StoredProcedure` fails with `Invalid column name`, Logic Apps fails with `502`/`401`, or Databricks job fails after DABs bundle deploy.
- Partial stage completion in Azure DevOps: `Deploy_Terraform` and `Deploy_DACPAC` succeeded, `Deploy_ADF` or `Deploy_LogicApps` failed.

---

## 4. Immediate Containment

1. **Freeze Production Pipelines**: Pause downstream scheduled triggers (ADF triggers, Logic App triggers, DABs schedules) if continuing to run would write corrupted data against mismatched schemas.
2. **Declare Rollback vs Forward-Fix Strategy**: Within 10 minutes, Incident Commander decides whether to:
   - **Rollback Stateless/Versioned Apps** (Logic Apps Standard slot swap, redeploy prior ADF/DABs Git tag), AND
   - **Roll Forward Schema/Terraform** (Git revert + additive SQL fix or PITR if destructive).
3. **Never Edit Production State Files or Live Resources Manually Without Tracking**: Every emergency action must be recorded in the incident bridge log for immediate Git backporting.

---

## 5. Diagnostic Commands

### Azure CLI (Identify Last Known Good Pipeline Builds & Active Deployments)
```bash
# 1. List recent production Azure DevOps pipeline runs and their source commit/tag
az pipelines runs list \
  --org "https://dev.azure.com/<ORG_NAME>" \
  --project "<PROJECT_NAME>" \
  --pipeline-ids "<PIPELINE_ID>" \
  --top 10 \
  --query "[].{RunId:id, BuildNumber:buildNumber, Result:result, SourceVersion:sourceVersion, FinishTime:finishTime}" \
  -o table

# 2. Check Logic App Standard deployment slots (for instant slot-swap rollback)
az logicapp deployment slot list \
  --resource-group "<RG_NAME>" \
  --name "<LOGICAPP_STANDARD_NAME>" \
  -o table

# 3. Verify Azure SQL PITR restore points prior to the release timestamp
az sql db show \
  --resource-group "<RG_NAME>" \
  --server "<SQL_SERVER_NAME>" \
  --name "<DB_NAME>" \
  --query "{name:name, earliestRestoreDate:earliestRestoreDate, status:status}" -o json
```

### Bash (Git Revert & Artifact Verification for Stateless Workloads)
```bash
# Identify exact release commits/tags between Last Known Good (LKG) and broken release
git log --oneline -n 10

# Create clean rollback PR via git revert (preserves audit history; never force-push main)
git checkout -b hotfix/revert-release-2026-12-01
git revert --no-edit <BROKEN_RELEASE_COMMIT_SHA>
```

### PowerShell (Stop ADF Triggers Safely Before Coordinated Rollback)
```powershell
# Pause production triggers cleanly before rolling back ADF/SQL layers
Get-AzDataFactoryV2Trigger -ResourceGroupName "<RG_NAME>" -DataFactoryName "<ADF_NAME>" |
  Where-Object { $_.RuntimeState -eq "Started" } |
  ForEach-Object {
    Stop-AzDataFactoryV2Trigger -ResourceGroupName "<RG_NAME>" -DataFactoryName "<ADF_NAME>" -Name $_.Name -Force
  }
```

### Terraform (Preview Revert Plan Before Applying)
```bash
# Always inspect plan diff after reverting HCL commit before applying rollback
terraform plan -var-file="environments/prod.tfvars" -out=rollback.tfplan -detailed-exitcode
```

---

## 6. Logs and Telemetry to Inspect

- **Azure DevOps Release / Multi-Stage Timeline**: Identify the exact sequence of stages that ran (`Terraform -> DACPAC -> ADF -> LogicApps -> DABs`) and which build artifact version was last known good (`LKG`).
- **Azure Activity Log (`Deployment` History)** on the Resource Group: Compare ARM template deployment timestamps and correlation IDs across ADF, Logic Apps, and IaC.
- **Application Insights / Log Analytics**: Track error rate drop immediately after each rollback layer completes.

---

## 7. Root Cause Possibilities

1. **Breaking Coupling Across Layers**: ADF or Logic Apps deployed a pipeline expecting a new SQL column/proc that failed to deploy (or vice versa—SQL dropped a column still referenced by ADF).
2. **Missing Canary / Pre-Prod Smoke Gate**: Staging environment lacked realistic synthetic traffic or skipped `DeployReport` / ADF validation, allowing a broken release into Prod.
3. **Partial Stage Execution**: One stage succeeded and mutated Prod state while a downstream dependent stage timed out or failed RBAC checks.

---

## 8. Recovery Steps (Ordered Rollback Sequence)

Execute coordinated recovery in **reverse dependency order** (Consumers/Orchestrators -> Compute -> Schema -> Infrastructure):

1. **Step 1 — Logic Apps (Instant Slot Swap or LKG Redeploy)**:
   - *Standard*: Swap back to the warm staging/previous slot:
     ```bash
     az logicapp deployment slot swap \
       --resource-group "<RG_NAME>" \
       --name "<LOGICAPP_STANDARD_NAME>" \
       --slot "staging" \
       --target-slot "production"
     ```
   - *Consumption*: Re-trigger the Azure DevOps release stage pinning the **Last Known Good** build artifact.
2. **Step 2 — Azure Data Factory (ADF)**:
   - Stop active triggers -> Deploy the LKG `ARMTemplateForFactory.json` artifact from the prior green pipeline run -> Validate Linked Services -> Restart triggers **only after** SQL/Compute layers are verified compatible.
3. **Step 3 — Databricks Asset Bundles (DABs)**:
   - Check out the LKG Git tag and run `databricks bundle deploy -t prod` to restore previous job/notebook definitions.
4. **Step 4 — Azure SQL Database (Forward-Only or PITR — NEVER Naive Old DACPAC)**:
   - For broken stored procedures/views: revert the `.sql` object in Git, build a new hotfix `.dacpac`, inspect `SqlPackage /Action:DeployReport`, and publish forward.
   - For accidental destructive table/data changes: restore via `az sql db restore` (PITR) to a timestamp immediately before the release, validate, and cut over.
5. **Step 5 — Terraform Infrastructure**:
   - Revert the infrastructure PR in Git (`git revert`), inspect `terraform plan` carefully to confirm **zero unintended destroys** of stateful data stores, then run `terraform apply`.

---

## 9. Validation Steps

- [ ] End-to-end synthetic smoke test (Logic App -> ADF -> Databricks -> Azure SQL -> Power BI check) passes cleanly.
- [ ] All intended production ADF and Logic App triggers are back in `Started` / `Enabled` state.
- [ ] Error rates and pipeline failure telemetry in Azure Monitor return to baseline for 30 consecutive minutes.
- [ ] Any emergency hotfix branch is merged back into `main` so Git remains the single source of truth.

---

## 10. Prevention Measures

- **Immutable Versioned Artifacts + Release Tags**: Retain build artifacts (`dacpac`, `ARMTemplateForFactory`, `logicapp.zip`, `tfplan`) for 90+ days with clear Git tags (`release/vYYYY.MM.DD.N`).
- **Blue-Green / Slot Swap for Logic Apps Standard**: Deploy to `staging` slot, run health checks, then swap with production.
- **Backward-Compatible Expand-and-Contract Releases**: Enforce that SQL schema deployments remain compatible with `N-1` ADF/LogicApp versions during rollout windows.
- **Automated Smoke Gate Stage**: Run automated read/write canary checks after every production stage before advancing or marking release complete.

---

## 11. Escalation Criteria

- Escalate to **VP Engineering / CAB & Microsoft Premier Support (`SEV-1`)** if:
  - Production PITR database restore fails or exceeds Recovery Time Objective (RTO).
  - Multi-layer state inconsistency prevents clean forward-fix or rollback within 45 minutes.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Production Deployment Rollback
- **Incident ID**: INC-YYYY-XXXX
- **Broken Release Tag / Build ID**: `<tag / build_id>`
- **Last Known Good Tag / Build ID**: `<lkg_tag / lkg_build_id>`
- **Layers Rolled Back**: [Logic Apps / ADF / DABs / SQL Forward-Fix / Terraform]
- **Time to Mitigate (MTTR)**: `XX minutes`
- **Action Items**:
  1. [ ] Add automated post-deploy smoke test gate between stages.
  2. [ ] Enforce Expand-and-Contract compatibility between SQL and ADF releases.
```

# 🚨 Production Runbook 01: Terraform State Lock Deadlock & Drift Disaster Recovery

> **Incident Severity**: `SEV-1`  
> **Domain**: Infrastructure as Code & Cloud Platform Engineering  
> **Target Systems**: Terraform / OpenTofu, Azure Storage Blob Leases (`azurerm` backend), AWS S3 / DynamoDB  
> **Objective**: Safely release deadlocked Terraform state locks, reconcile out-of-band portal drift, and restore CI/CD infrastructure pipelines without corrupting state.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-1 Alert: Terraform Apply Blocked<br/>Error acquiring the state lock"] --> VerifyRunner["Step 1: Verify Active<br/>Azure DevOps / CI Runs"]
    VerifyRunner --> IsRunnerDead{"Is Locking Pipeline<br/>Still Running?"}

    IsRunnerDead -->|"Yes: Legitimate Deployment"| WaitPipeline["Wait for Active Pipeline<br/>or Coordinate Cancel"]
    IsRunnerDead -->|"No: Crashed or Timed-Out Agent"| InspectBackend{"State Backend Type?"}

    InspectBackend -->|"Azure Blob Storage"| CheckBlobLease["Inspect Blob LeaseStatus<br/>and LeaseID via Az CLI"]
    InspectBackend -->|"AWS S3 + DynamoDB"| CheckDDB["Inspect DynamoDB LockID<br/>Record via AWS CLI"]

    CheckBlobLease --> ForceUnlock["Step 2: Backup State and Run<br/>force-unlock or Break Lease"]
    CheckDDB --> ForceUnlock

    ForceUnlock --> RefreshPlan["Step 3: Run terraform<br/>plan -refresh-only"]
    RefreshPlan --> DriftCheck{"Out-of-Band Drift<br/>Detected?"}
    DriftCheck -->|"Yes: Portal Changes"| Reconcile["Import / Refresh<br/>/ Align HCL Before Apply"]
    DriftCheck -->|"No: Clean State"| ResumeCI["Resume CI/CD Pipeline"]
```

---

## 1. Incident Description

Terraform (`azurerm` or `s3` backend) acquires an exclusive distributed lock before executing `terraform plan` (unless `-lock=false`) or `terraform apply`. On Azure, this lock is implemented via an **Azure Storage Blob Lease** (`60`-second renewable lease or infinite lease) on `terraform.tfstate`. On AWS, it is a conditional item write in a DynamoDB table.

If a CI/CD agent crashes (`SIGKILL`), loses network connectivity, hits a pipeline timeout, or is forcibly canceled mid-apply, the lease/lock is not released. All subsequent infrastructure deployments across the target landing zone or data platform fail with `Error acquiring the state lock`, blocking urgent changes and potentially leaving partially provisioned Azure resources.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production state locked during an active deployment rollback or outage, OR `terraform.tfstate` shows signs of partial write / state corruption. | 15 minutes | PagerDuty + `#platform-incidents` + CAB Lead |
| **`SEV-2` (High)** | Production or Pre-Prod state locked with no active outage, blocking scheduled release trains. | 30 minutes | `#dataops-alerts` + Platform On-Call |
| **`SEV-3` (Medium)** | Dev/Sandbox environment state locked due to developer local interrupt (`Ctrl+C`). | 4 hours | Team MS Teams / Slack channel |

---

## 3. Symptoms

- Azure Pipelines `TerraformCLI` or `Bash` task fails immediately with:
  ```text
  Error: Error acquiring the state lock
  Error message: state blob is already locked
  Lock Info:
    ID:        9c8a4d2e-3f1b-4a5c-8d7e-9f0a1b2c3d4e
    Path:      tfstate-prod/data-platform/prod.terraform.tfstate
    Operation: OperationTypeApply
    Who:       AzDevOps@vss-agent-prod-04
    Version:   1.9.5
    Created:   2026-11-30 14:22:10.412 +0000 UTC
  ```
- Multiple queued Azure DevOps runs stack up waiting on the exclusive `Environment` or `lockBehavior: sequential` stage lock.
- Azure Storage blob metadata shows `LeaseState: Leased` and `LeaseStatus: Locked` even after the pipeline job has terminated.

---

## 4. Immediate Containment

1. **Halt Queued Pipelines**: Cancel or pause queued Terraform stages in Azure DevOps so competing runs do not race the moment the lock clears.
2. **Verify Zero Active Applies**: Confirm the locking `Who` identity and `Created` timestamp do not correspond to an active, healthy agent run still mutating Azure resources.
3. **Snapshot State Before Touching Locks**: Always take an immutable blob snapshot (or versioned copy) of `terraform.tfstate` before forcing a lock break or running state surgery.
4. **Do NOT Use `-lock=false` in Production Apply**: Bypassing locks (`-lock=false`) during writes risks simultaneous state overwrites and catastrophic resource orphaning.

---

## 5. Diagnostic Commands

### Azure CLI (Blob Lease Inspection & Pre-Unlock Snapshot)
```bash
# 1. Inspect the state blob lease status, lease state, and metadata
az storage blob show \
  --account-name "<TFSTATE_STORAGE_ACCOUNT>" \
  --container-name "tfstate" \
  --name "prod/data-platform.terraform.tfstate" \
  --auth-mode login \
  --query "{leaseStatus:properties.lease.status, leaseState:properties.lease.state, leaseDuration:properties.lease.duration, lastModified:properties.lastModified, metadata:metadata}" \
  -o table

# 2. Create a protective snapshot of the state file before any remediation
az storage blob snapshot \
  --account-name "<TFSTATE_STORAGE_ACCOUNT>" \
  --container-name "tfstate" \
  --name "prod/data-platform.terraform.tfstate" \
  --auth-mode login

# 3. Verify no active Azure DevOps pipeline run is holding the lock
az pipelines runs list \
  --org "https://dev.azure.com/<ORG_NAME>" \
  --project "<PROJECT_NAME>" \
  --status inProgress \
  -o table
```

### Bash (AWS DynamoDB Cross-Cloud Check & Log Extraction)
```bash
# Extract Lock Info block from Terraform / CI log output
grep -A 10 "Error acquiring the state lock" /var/log/terraform/run.log

# AWS cross-cloud backend: Inspect DynamoDB lock record
aws dynamodb get-item \
  --table-name "terraform-state-lock" \
  --key '{"LockID": {"S": "prod-lakehouse/terraform.tfstate"}}'
```

### PowerShell (Azure Storage Lease & Activity Check)
```powershell
# Inspect Storage Blob Lease and recent locks using Az.Storage module
$ctx = New-AzStorageContext -StorageAccountName "<TFSTATE_STORAGE_ACCOUNT>" -UseConnectedAccount
$blob = Get-AzStorageBlob -Container "tfstate" -Blob "prod/data-platform.terraform.tfstate" -Context $ctx
$blob.ICloudBlob.Properties | Select-Object LeaseStatus, LeaseState, LeaseDuration, LastModified
```

### Terraform (Lock Release & Safe Drift Audit)
```bash
# Initialize backend without modifying state
terraform init -reconfigure -backend-config="environments/prod.backend.hcl"

# Check for out-of-band drift without modifying infrastructure
terraform plan -refresh-only -detailed-exitcode -lock=false
```

---

## 6. Logs and Telemetry to Inspect

- **Azure DevOps Pipeline Logs**: Check the aborted run's `Terraform Apply` step for agent cancellation, OOM, or `HTTP 429` Azure Resource Manager throttling preceding the crash.
- **Azure Storage Diagnostic Logs (`StorageBlobLogs`)** in Log Analytics:
  ```kusto
  StorageBlobLogs
  | where TimeGenerated > ago(2h)
  | where AccountName == "<TFSTATE_STORAGE_ACCOUNT>"
  | where ObjectKey has "data-platform.terraform.tfstate"
  | where OperationName in ("LeaseBlob", "PutBlob", "GetBlob")
  | project TimeGenerated, OperationName, StatusCode, CallerIpAddress, UserAgentHeader, DurationMs
  | order by TimeGenerated desc
  ```
- **Azure Activity Log**: Check resource group deployments during the aborted apply window to identify partially created resources not yet persisted in `terraform.tfstate`.

---

## 7. Root Cause Possibilities

1. **Abrupt Agent Termination**: Self-hosted VMSS/container agent scaled down, rebooted, or hit the 60-minute Azure DevOps hosted agent timeout while `azurerm_databricks_workspace` or `azurerm_mssql_server` was provisioning.
2. **Manual Pipeline Cancellation**: An engineer clicked "Cancel" in Azure DevOps while Terraform was waiting on an ARM long-running operation, skipping Terraform's graceful `SIGINT` cleanup.
3. **Out-of-Band Portal Modification**: An operations engineer edited firewall rules, Private Endpoints, or RBAC roles directly in Azure Portal during a previous incident, causing subsequent plans to detect unexpected drift.
4. **Corrupted or Half-Written State Blob**: Rare network interruption during `PutBlob` (mitigated when Blob Versioning + Soft Delete are enabled).

---

## 8. Recovery Steps

### Path A: Standard Force-Unlock (Preferred)
```bash
# 1. Confirm the Lock ID from the error output and verify the owner is dead
LOCK_ID="9c8a4d2e-3f1b-4a5c-8d7e-9f0a1b2c3d4e"

# 2. Release the orphaned lock via Terraform CLI
terraform force-unlock -force "${LOCK_ID}"

# 3. Reconcile state with real Azure resources (read-only check first)
terraform plan -refresh-only -out=refresh.tfplan
```

### Path B: Break Azure Blob Lease (If `force-unlock` Fails)
```bash
# Only execute after verifying zero active runs and taking a snapshot
az storage blob lease break \
  --account-name "<TFSTATE_STORAGE_ACCOUNT>" \
  --container-name "tfstate" \
  --blob-name "prod/data-platform.terraform.tfstate" \
  --auth-mode login
```

### Path C: Reconcile Partial Apply & Out-of-Band Drift
1. If `terraform plan` attempts to **re-create** a resource that was created in Azure just before the crash (`ResourceAlreadyExists`):
   ```bash
   # Import the orphaned Azure resource back into state
   terraform import -var-file="environments/prod.tfvars" \
     azurerm_storage_account.datalake \
     "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.Storage/storageAccounts/<SA_NAME>"
   ```
2. If `terraform.tfstate` itself is corrupted or truncated, restore the prior known-good version from Azure Blob Versioning (`az storage blob copy start` from the pre-incident version ID) and re-run `terraform plan -refresh-only`.

---

## 9. Validation Steps

- [ ] `terraform plan -detailed-exitcode -var-file="environments/prod.tfvars"` acquires and releases the state lock cleanly and exits `0` (no unexpected diffs) or `2` (expected pending changes only).
- [ ] Zero unintended `destroy` or `replace` actions appear in the plan summary.
- [ ] Re-run the Azure DevOps `plan` stage via PR or manual validation and confirm the lock is released automatically at step completion.
- [ ] Confirm Blob Versioning and Soft Delete remain active on `<TFSTATE_STORAGE_ACCOUNT>`.

---

## 10. Prevention Measures

- **Azure Storage Protection**: Enable **Blob Versioning**, **Soft Delete (30 days)**, **Resource Lock (`CanNotDelete`)**, and **Private Endpoint** access on every `tfstate` storage account.
- **Pipeline Concurrency Guardrails**: Set `lockBehavior: sequential` on Azure DevOps `Environment` deployments and configure `timeoutInMinutes: 90` (above expected ARM provisioning durations) on Terraform stages.
- **Cancel Safety**: Train engineers never to force-cancel an active `terraform apply`; allow graceful completion or rollback cleanly via Git revert.
- **Drift Detection Cron**: Run a scheduled nightly read-only `terraform plan -detailed-exitcode` pipeline that alerts on exit code `2` (out-of-band portal drift).

---

## 11. Escalation Criteria

- Escalate to **Principal Cloud Platform Architect (`SEV-1`)** immediately if:
  - `terraform plan` proposes destroying stateful production resources (Azure SQL Databases, ADLS Gen2 accounts, Key Vaults, or Databricks workspaces).
  - State JSON is malformed and blob versioning was not enabled.
  - Multiple teams report conflicting concurrent applies targeting the same state path.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: Terraform State Lock / Drift Incident
- **Incident ID**: INC-YYYY-XXXX
- **Date / Duration**: YYYY-MM-DD HH:MM UTC (Duration: XX mins)
- **Affected State File**: `<storage_account>/<container>/<blob_path>`
- **Root Cause**: [Agent crash / Manual cancel / Out-of-band portal edit]
- **Blast Radius**: [Blocked deployments count / Any resource drift]
- **Remediation Executed**: [force-unlock / blob lease break / terraform import / state version restore]
- **Action Items**:
  1. [ ] Enable/verify Blob Versioning and CanNotDelete lock on tfstate storage.
  2. [ ] Add nightly drift detection pipeline for affected landing zone.
  3. [ ] Update pipeline timeout / cancellation policy.
```

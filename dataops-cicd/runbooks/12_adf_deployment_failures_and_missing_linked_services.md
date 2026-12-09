# 🚨 Production Runbook 12: Azure Data Factory (ADF) Deployment Failures & Missing Linked Services

> **Incident Severity**: `SEV-2`  
> **Domain**: Data Integration & GitOps ARM Delivery  
> **Target Systems**: Azure Data Factory (ADF v2), `adf_publish` / `@microsoft/azure-data-factory-utilities`, ARM Templates, Managed Private Endpoints, Self-Hosted Integration Runtimes (SHIR)  
> **Objective**: Recover failed ADF ARM template deployments caused by active triggers, ARM 4MB template limits, missing Linked Services / Integration Runtimes, or broken `arm-template-parameters-definition.json` parameterizations.

---

## Emergency Decision Tree

```mermaid
flowchart TD
    Alert["SEV-2 Alert: ADF ARM<br/>Template Deployment<br/>Failed in Azure DevOps<br/>Release"] --> ErrType{"Failure Mode?"}

    ErrType -->|"Cannot update active<br/>trigger<br/>(TriggerActive)"| StopTriggers["Step 1: Inspect Active<br/>Triggers and Run<br/>Stop-Start-AdfTriggers<br/>Pre-Deploy Script"]
    ErrType -->|"ARM Template Exceeds<br/>4MB / 800 Resources"| SplitLinked["Step 1: Switch to Linked<br/>ARM Templates<br/>(ArmTemplateForFactory +<br/>LinkedTemplates)"]
    ErrType -->|"LinkedService /<br/>KeyVault / IR Not<br/>Found"| CheckDeps["Step 1: Verify<br/>Pre-Existing Key Vault,<br/>SHIR / Managed VNet IR,<br/>and Parameter File"]
    ErrType -->|"Orphaned Deleted<br/>Pipelines Still in Prod"| CleanDiff["Step 1: Re-Run ADF<br/>Cleanup Script<br/>Before ARM Deployment"]

    StopTriggers --> RedeployARM["Re-Deploy<br/>ARMTemplateForFactory.json"]
    SplitLinked --> RedeployARM
    CheckDeps --> FixParams["Update Global Parameters<br/>and Override<br/>Prod Linked Service<br/>Endpoints"]
    CleanDiff --> RedeployARM
    RedeployARM --> RestartTriggers["Re-Enable Only Intended<br/>Prod Triggers"]
```

---

## 1. Incident Description

Azure Data Factory CI/CD builds deploy compiled ARM templates (`ARMTemplateForFactory.json` + `ARMTemplateParametersForFactory.json`) generated from the collaboration branch via `@microsoft/azure-data-factory-utilities` (`npm run build export`).

Unlike stateless app deployments, ADF ARM deployments frequently fail in production due to stateful runtime dependencies:
1. **Trigger Lock Error**: Azure Resource Manager refuses to update or delete a running ADF `ScheduleTrigger`, `TumblingWindowTrigger`, or `BlobEventsTrigger` unless it is stopped first (`Pre-Deployment`), updated, and restarted (`Post-Deployment`).
2. **ARM 4MB / 256-Parameter / 800-Resource Limit**: Large factories outgrow single-file `ARMTemplateForFactory.json`, requiring **Linked ARM Templates** staged in an Azure Storage SAS container.
3. **Missing Linked Services / Key Vault / SHIR Mismatch**: `ARMTemplateParametersForFactory.json` lacks overrides in `arm-template-parameters-definition.json`, causing Prod ADF to point at a Dev Key Vault URL or non-existent Self-Hosted Integration Runtime name.

---

## 2. Severity Classification

| Severity | Criteria | Response SLA | Notification Channel |
| :--- | :--- | :--- | :--- |
| **`SEV-1` (Critical)** | Production ADF deployment aborted mid-rollout leaving production triggers **Stopped** (silent pipeline freeze) or pointing at wrong environment. | 15 minutes | PagerDuty + DataOps On-Call |
| **`SEV-2` (High)** | Prod/Staging ADF deployment failed cleanly before mutating triggers; release blocked. | 30 minutes | `#dataops-alerts` + ADF Owner |
| **`SEV-3` (Medium)** | Dev/UAT `adf_publish` or `@microsoft/azure-data-factory-utilities` build validation warning. | 4 hours | Team chat / PR thread |

---

## 3. Symptoms

- `AzureResourceManagerTemplateDeployment@3` fails with:
  - `Cannot delete/update an active trigger 'tr_daily_orders_ingest'. Stop the trigger before performing this operation.`
  - `DeploymentTemplateValidationFailed: The template size exceeds the maximum allowed size of 4 MB.` (or `exceeded the maximum limit of 256 parameters`).
  - `LinkedService 'ls_akv_dev' referenced by pipeline does not exist` or `IntegrationRuntime 'shir-dev-01' not found`.
  - `ManagedPrivateEndpoint` approval pending or `KeyVaultSecretNotFound` when ADF Managed Identity tests Linked Service connections post-deploy.
- Post-incident hidden outage: ARM deployment failed partway through, leaving critical scheduled triggers in `Stopped` state!

---

## 4. Immediate Containment

1. **Audit Trigger State Immediately**: Whenever an ADF deployment fails after the `Stop Triggers` step, **immediately check whether production triggers are left `Stopped`** and re-enable unaffected healthy triggers if rollback/hold is chosen.
2. **Do NOT Edit Live Prod ADF Manually in Portal**: Keep Git mode disabled in Prod and avoid ad-hoc Portal edits (`Save` in Prod creates drift overwritten by the next ARM deploy).
3. **Validate Parameter Overrides**: Never deploy `ARMTemplateParametersForFactory.json` directly without verifying `arm-template-parameters-definition.json` overrides for Key Vault URI, ADLS Gen2 URL, SQL FQDN, and IR names.

---

## 5. Diagnostic Commands

### Azure CLI (Inspect ADF Triggers, Linked Services, IRs & ARM Deployment Errors)
```bash
# 1. Check status of all ADF triggers (ensure critical Prod triggers are Started!)
az datafactory trigger list \
  --resource-group "<RG_NAME>" \
  --factory-name "<ADF_NAME>" \
  --query "[].{Name:name, RuntimeState:properties.runtimeState, Type:properties.type}" \
  -o table

# 2. List Integration Runtimes and operational status (Self-Hosted / Managed VNet)
az datafactory integration-runtime list \
  --resource-group "<RG_NAME>" \
  --factory-name "<ADF_NAME>" \
  --query "[].{Name:name, Type:properties.type, State:properties.state}" \
  -o table

# 3. Inspect failed ARM deployment operations for exact resource error
az deployment group operation list \
  --resource-group "<RG_NAME>" \
  --name "<ARM_DEPLOYMENT_NAME>" \
  --query "[?properties.provisioningState=='Failed'].{Resource:properties.targetResource.resourceName, Status:properties.statusCode, Message:properties.statusMessage}" \
  -o json
```

### PowerShell (Microsoft Official Pre/Post Trigger Stop-Start & Orphan Cleanup Check)
```powershell
# Inspect all triggers and their current RuntimeState
Get-AzDataFactoryV2Trigger -ResourceGroupName "<RG_NAME>" -DataFactoryName "<ADF_NAME>" |
  Select-Object Name, RuntimeState, @{n="Type";e={$_.Properties.GetType().Name}}

# Safely start a specific production trigger if left Stopped after failed deploy
Start-AzDataFactoryV2Trigger -ResourceGroupName "<RG_NAME>" -DataFactoryName "<ADF_NAME>" -Name "tr_daily_orders_ingest" -Force
```

### Bash (Validate ADF Build Locally with `@microsoft/azure-data-factory-utilities`)
```bash
# Run official ADF validation and export ARM template locally
npx @microsoft/azure-data-factory-utilities validate ./adf \
  "/subscriptions/<SUBSCRIPTION_ID>/resourceGroups/<RG_NAME>/providers/Microsoft.DataFactory/factories/<ADF_NAME>"

# Inspect size of generated ARMTemplateForFactory.json (4MB limit check)
ls -lh ./ArmTemplate/ARMTemplateForFactory.json
```

---

## 6. Logs and Telemetry to Inspect

- **Azure Activity Log (`Microsoft.Resources/deployments/write`)**: Shows the full JSON ARM error (`LinkedAuthorizationFailed`, `TriggerActive`, `ResourceNotFound`).
- **Azure Pipelines `Pre-Deployment` & `Post-Deployment` PowerShell Logs**: Verify which triggers were intentionally stopped at start of release and whether the `Post-Deployment` script ran (`condition: always()` vs `succeeded()`).
- **ADF Studio -> Monitor -> Integration Runtimes**: Check Self-Hosted IR node heartbeat, version mismatch, or firewall issues if Linked Services fail post-deployment.

---

## 7. Root Cause Possibilities

1. **Active Trigger Blocked ARM Put**: Pre-deployment PowerShell script was skipped, filtered incorrectly, or timed out while stopping a `TumblingWindowTrigger` with active runs.
2. **Missing `arm-template-parameters-definition.json` Rule**: A newly added Linked Service property (e.g., `baseUrl`, `serviceEndpoint`, `secretName`) was not parameterized, leaving hardcoded Dev resource URLs in Prod.
3. **ARM 4MB / 256-Parameter Ceiling**: Monolithic `ARMTemplateForFactory.json` exceeded ARM single-template size or parameter count limits.
4. **Deleted Pipeline Left Orphaned in Prod**: ARM `Incremental` mode does not delete resources removed in Git; an orphaned old pipeline referencing a deleted Linked Service failed validation.

---

## 8. Recovery Steps

### Step 1: Ensure Pre/Post Trigger Lifecycle Script Runs Reliably
Use the official `PrePostDeploymentScript.Ver2.ps1` pattern in Azure Pipelines:
- **Pre-deploy (`-predeployment $true`)**: Stops active triggers and deletes orphaned resources no longer in `ARMTemplateForFactory.json`.
- **Deploy (`AzureResourceManagerTemplateDeployment@3`)**: Deploys `ARMTemplateForFactory.json` (or `ArmTemplateForFactory_linked.json` if > 4MB) with environment parameter overrides.
- **Post-deploy (`-predeployment $false`)**: Restarts triggers that match the `arm-template` and are flagged as intended active triggers (`Started`).

### Step 2: Switch to Linked Templates When Exceeding 4MB / 256 Parameters
Upload `linkedTemplates/` to an Azure Storage container and deploy `ArmTemplate_master.json` via short-lived SAS URI generated in the pipeline (`AzureFileCopy` + `New-AzStorageContainerSASToken`).

### Step 3: Fix Parameterization (`arm-template-parameters-definition.json`)
```json
{
  "Microsoft.DataFactory/factories/linkedServices": {
    "*": {
      "properties": {
        "typeProperties": {
          "url": "=",
          "baseUrl": "=",
          "serviceEndpoint": "=",
          "connectionString": "="
        }
      }
    }
  }
}
```
Rebuild with `npm run build export` and redeploy via CI/CD.

---

## 9. Validation Steps

- [ ] `az datafactory trigger list` confirms all intended production triggers are in `Started` state (and test/dev-only triggers remain `Stopped`).
- [ ] Run ADF `Test Connection` (or trigger a canary validation pipeline) for every modified Linked Service (`Key Vault`, `ADLS Gen2`, `Azure SQL`, `Databricks`).
- [ ] Confirm `ARMTemplateForFactory.json` size is well below `4 MB` (or Linked Templates are enabled).

---

## 10. Prevention Measures

- **PR Automated ADF Validation**: Run `@microsoft/azure-data-factory-utilities validate` on every PR targeting the collaboration branch.
- **Parameterization Linter**: Check `ARMTemplateParametersForFactory.json` in CI to fail if any `-dev-` or hardcoded dev subscription ID leaks into template defaults.
- **Always-Run Trigger Recovery Alert**: Configure an Azure Monitor alert whenever critical production ADF triggers remain `Stopped` for > 15 minutes outside a change window.

---

## 11. Escalation Criteria

- Escalate to **Data Integration Lead & Azure Platform On-Call (`SEV-1`)** if:
  - Production triggers cannot restart after ARM deployment due to corrupted Managed VNet or SHIR node outage.
  - Managed Private Endpoint requires subscription owner approval in another landing zone.

---

## 12. Post-Incident Review Template

```markdown
## Post-Incident Review: ADF Deployment Failure
- **Incident ID**: INC-YYYY-XXXX
- **Factory / Environment**: `<adf_name> (<env>)`
- **Root Cause**: [Active trigger lock / 4MB ARM limit / Missing parameter override / Orphaned resource]
- **Trigger Downtime**: `XX minutes`
- **Action Items**:
  1. [ ] Enable Linked ARM Templates if factory exceeds 2.5MB.
  2. [ ] Add CI grep/assertion blocking hardcoded `-dev-` endpoints in `ARMTemplateParametersForFactory.json`.
```

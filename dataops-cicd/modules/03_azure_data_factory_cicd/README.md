# Module 03: Azure Data Factory (ADF) GitOps & CI/CD

![Azure Data Factory GitOps & ARM Deployment Flow](../../assets/azure-devops-diagrams/adf_gitops_arm_deployment_flow.webp)
> *Visual Reference: [Azure Data Factory GitOps & ARM Deployment Flow](../../assets/azure-devops-diagrams/adf_gitops_arm_deployment_flow.webp) — Collaboration branch (`main`) validation via `@microsoft/azure-data-factory-utilities`, ARM template export, trigger stop/start orchestration, and environment parameterization.*

> **Module Scope & Versions**: Targets **Azure Data Factory v2** (`Microsoft.DataFactory/factories`), **`@microsoft/azure-data-factory-utilities` v1.0.x** on **Node.js 20 LTS**, **Azure PowerShell `Az.DataFactory` v1.18+**, and **`AzureResourceManagerTemplateDeployment@3`**.  
> **Code Classification**: Pipeline YAML (`azure-pipelines-adf.yml`), JSON (`arm-template-parameters-definition.json`), and PowerShell (`scripts/Stop-Start-AdfTriggers.ps1`) are **executable deployment definitions** (using `<PLACEHOLDER>` factory names and service connections).  
> **Canonical Runnable Home**: Production multi-environment ADF deployment & trigger-toggle templates live in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md).

---

## 1. Automated ARM Export vs. Legacy `adf_publish` Branch

In Azure Data Factory, **only the DEV factory** is connected to the Git repository (Azure Repos Git). UAT and PROD factories operate in **Live Mode** (Git disconnected) and receive deployments exclusively via ARM templates.

There are two ways to generate ADF ARM templates:

| Approach | How It Works | Enterprise Verdict |
|---|---|---|
| **Manual Studio "Publish" (`adf_publish` branch)** | Developers click **Publish** in ADF Studio; Azure generates `ARMTemplateForFactory.json` into `adf_publish`. | ⚠️ **Prone to drift** — human clicks can forget to publish after PR merge, or merge stale templates. |
| **Automated CI Build (`@microsoft/azure-data-factory-utilities`)** | Pipeline checks out `main`, runs `npm run build validate` & `npm run build export`, and publishes immutable ARM artifacts. | ✅ **Production Standard** — 100% deterministic from `main`, zero manual Studio clicks, PR validation included. |

---

## 2. CI/CD Orchestration Architecture

```mermaid
flowchart TB
    Dev["ADF Studio DEV<br/>(Git Connected)"] -->|"PR to main"| CI["Azure Pipelines CI<br/>adf-utilities validate &<br/>export"]
    CI -->|"Immutable Artifact:<br/>ARMTemplateForFactory.json"| Stop["Pre-Deploy Script<br/>Stop-Start-AdfTriggers.ps1<br/>-Action Stop"]
    Stop -->|"Triggers Stopped"| ARM["ARM Template Deployment<br/>Incremental Mode + Env<br/>Params"]
    ARM -->|"Factory Updated"| Cleanup["Delete Orphaned<br/>Resources<br/>(Optional Diff Cleanup)"]
    Cleanup --> Start["Post-Deploy Script<br/>Stop-Start-AdfTriggers.ps1<br/>-Action Start"]
```

### Why Trigger Stop/Start Is Mandatory

ARM template deployment **cannot overwrite or modify an active ADF trigger** (`ScheduleTrigger`, `TumblingWindowTrigger`, or `BlobEventsTrigger`). Attempting to deploy an ARM template while a trigger's `runtimeState` is `Started` fails with:

> `BadRequest: Cannot update trigger '<triggerName>' while it is started. Please stop the trigger first.`

Therefore, every automated ADF CD stage **must**:
1. **Pre-Deployment**: Query all triggers where `RuntimeState -eq 'Started'`, persist or log the active list, and call `Stop-AzDataFactoryV2Trigger`.
2. **Deploy ARM Template**: Run `AzureResourceManagerTemplateDeployment@3` (`deploymentMode: Incremental`) overriding parameters (`factoryName`, Linked Service URLs, Key Vault base URLs, Self-Hosted IR IDs, Global Parameters).
3. **Post-Deployment**: Restart only the triggers designated as active for that target environment (e.g., excluding DEV-only test triggers or pausing PROD triggers during maintenance windows).

---

## 3. Customizing `arm-template-parameters-definition.json`

By default, ADF only parameterizes a small subset of properties (such as `factoryName` and connection strings). Placing a custom [`arm-template-parameters-definition.json`](arm-template-parameters-definition.json) at the root of your ADF Git folder instructs `@microsoft/azure-data-factory-utilities` to parameterize:

- **Linked Services**: ADLS Gen2 `url`, Azure Key Vault `baseUrl`, Azure SQL `server` / `database` (when not fully secretized in Key Vault), Azure Databricks `domain` / `existingClusterId`.
- **Integration Runtimes**: Linked Self-Hosted IR `resourceId` (so UAT/PROD point to their respective shared SHIR hub).
- **Triggers**: `recurrence.interval`, `recurrence.frequency`, `startTime`, and `scope` (Event Grid storage account resource ID).
- **Global Parameters**: Environment-specific constants (`envName`, `alertEmailGroup`, `lakehouseContainer`).

> **Security Rule**: Never parameterize raw secrets in `ARMTemplateParametersForFactory.json`. Store credentials in **Azure Key Vault** and reference them from ADF Linked Services using **System/User-Assigned Managed Identity**; only parameterize the Key Vault `baseUrl` (`https://kv-entdata-prod.vault.azure.net/`).

---

## 4. Module Files Walkthrough

1. **[`azure-pipelines-adf.yml`](azure-pipelines-adf.yml)**:
   - Runs `npm run build validate` on PRs and `main` commits using `@microsoft/azure-data-factory-utilities`.
   - Exports `ARMTemplateForFactory.json` and `ARMTemplateParametersForFactory.json` as an immutable pipeline artifact (`adf-arm-drop`).
   - Promotes to `env-adf-uat` and `env-adf-prod`, wrapping ARM deployment with `Stop-Start-AdfTriggers.ps1`.
2. **[`arm-template-parameters-definition.json`](arm-template-parameters-definition.json)**:
   - Enterprise parameterization definition for Linked Services, Key Vaults, Integration Runtimes, Triggers, and Global Parameters.
3. **[`scripts/Stop-Start-AdfTriggers.ps1`](scripts/Stop-Start-AdfTriggers.ps1)**:
   - PowerShell (`Az.DataFactory`) lifecycle script with `-Action Stop | Start`, `-ExcludeTriggers`, active-state manifest capture, and strict error handling.

---

## 5. Production Anti-Patterns vs Standards

| Area | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **ARM Generation** | Relying on engineers clicking "Publish" in ADF Studio to update `adf_publish` | Export ARM templates inside CI from `main` via `@microsoft/azure-data-factory-utilities` | Eliminates stale `adf_publish` releases missing merged hotfixes |
| **Deployment Mode** | Using `deploymentMode: Complete` on a shared Resource Group | Always use `Incremental` for ADF ARM deployments and prune deleted ADF resources explicitly via PowerShell | `Complete` mode **deletes every non-ADF resource** (Key Vault, Storage, SQL) in the Resource Group! |
| **Trigger Handling** | Hardcoding `Start-AzDataFactoryV2Trigger` on **all** triggers blindly in UAT/PROD | Capture pre-deploy running triggers or filter against an environment allow/exclude list | Prevents paused backfills or disabled maintenance triggers from accidentally firing in PROD |
| **Linked Service Secrets** | Embedding SQL passwords or Storage keys in `ARMTemplateParametersForFactory.json` | Use Managed Identity + Azure Key Vault Linked Services; parameterize only `baseUrl` / `url` | Eliminates secret exposure in Git and pipeline logs |

---

## 6. Common Failure Scenarios & Troubleshooting

1. **`DeploymentFailed`: `Trigger <name> is started and cannot be updated`**
   - *Cause*: Pre-deploy trigger stop step was skipped or timed out on a Tumbling Window trigger with active runs.
   - *Fix*: Run `Stop-Start-AdfTriggers.ps1 -Action Stop` before ARM deployment and verify `RuntimeState == 'Stopped'` via `Get-AzDataFactoryV2Trigger`.
2. **Error: `LinkedService <name> reference not found` or `InvalidTemplate` exceeding 4 MB / 256 parameters**
   - *Cause*: Large factories exceed ARM template parameter limits (256 parameters) or 4 MB template size when over-parameterized.
   - *Fix*: Trim unused properties in `arm-template-parameters-definition.json` (only parameterize fields that differ between DEV/UAT/PROD), or split monolithic factories by data domain.
3. **Orphaned Pipelines / Datasets Remaining in PROD After Git Deletion**
   - *Cause*: Incremental ARM deployments add/update objects in `ARMTemplateForFactory.json` but do **not** delete resources removed from Git.
   - *Fix*: Add a post-deploy diff cleanup step comparing live factory resources against the exported ARM template (remembering to stop orphaned triggers before deleting them).

---

## 7. Official Documentation References

- [CI/CD in Azure Data Factory — Overview & Automated Publish](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery)
- [Automate CI/CD Using `@microsoft/azure-data-factory-utilities`](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery-improvements)
- [Custom Parameters in ADF Resource Manager Templates](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery-resource-manager-custom-parameters)
- [Sample Pre/Post-Deployment Trigger Script (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/data-factory/continuous-integration-delivery-sample-script)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*

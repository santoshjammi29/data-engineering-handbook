# Module 04: Azure Logic Apps CI/CD (Consumption & Standard)

![Azure Logic Apps Consumption vs Standard CI/CD](../../assets/azure-devops-diagrams/logic_apps_consumption_vs_standard.webp)
> *Visual Reference: [Azure Logic Apps Consumption vs Standard CI/CD](../../assets/azure-devops-diagrams/logic_apps_consumption_vs_standard.webp) — Side-by-side comparison of multi-tenant ARM-based Consumption deployment versus single-tenant Azure Functions-runtime Standard ZIP/container deployment.*

> **Module Scope & Versions**: Targets **Azure Logic Apps Consumption** (`Microsoft.Logic/workflows` ARM schema `2019-05-01`) and **Azure Logic Apps Standard** (Azure Functions v4 runtime, `Microsoft.Azure.Functions.ExtensionBundle.Workflows` `[1.*, 2.0.0)`), deployed via **Azure DevOps `ubuntu-24.04`**, **`AzureResourceManagerTemplateDeployment@3`**, and **`AzureCLI@2` (`az webapp deploy`) / `AzureFunctionApp@2`**.  
> **Code Classification**: All YAML and JSON files in `consumption/` and `standard/` are **executable configuration/deployment artifacts** (with `<PLACEHOLDER>` resource names and Managed Identity references—zero real secrets).  
> **Canonical Runnable Home**: Production Standard Logic Apps deployment templates live in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md).

---

## 1. Consumption vs. Standard: Architectural Comparison

In enterprise Azure DataOps platforms, Logic Apps orchestrate event-driven alerting, Teams/ServiceNow incident webhooks, metadata ingestion, and secure file-drop routing. Choosing between **Consumption** and **Standard** fundamentally changes your CI/CD pipeline:

| Dimension | Logic Apps Consumption (Multi-Tenant) | Logic Apps Standard (Single-Tenant) |
|---|---|---|
| **Compute Hosting** | Serverless shared multi-tenant runtime (`Microsoft.Logic/workflows`) | Dedicated App Service Plan (`WS1`/`WS2`/`WS3`) running Azure Functions v4 runtime (`Microsoft.Web/sites` `kind: functionapp,workflowapp`) |
| **Workflow Packaging** | Single monolithic ARM/Bicep template per workflow | Multiple workflows (`workflows/<name>/workflow.json`) bundled in one **ZIP archive** or Docker container |
| **Networking & VNet** | Public by default (Integration Service Environment retired) | Native **VNet Integration**, Private Endpoints, and private storage mounts |
| **Connectors & Auth** | Separate `Microsoft.Web/connections` ARM resources (`$connections`); OAuth consent requires manual portal authorization unless Managed Identity is supported | Hybrid: built-in **Service Provider** connectors (run in-process over VNet via `ManagedServiceIdentity`) + Managed API connectors (`connections.json`) |
| **Deployment Mechanism** | `AzureResourceManagerTemplateDeployment@3` (ARM / Bicep) | **Infra** via Terraform/Bicep + **Code/Workflows** via `AzureFunctionApp@2` (`zipDeploy`) or `az logicapp deployment source config-zip` |
| **Local Development** | Azure Portal / VS Code ARM export | Full local VS Code debugging with Azurite storage emulator |

---

## 2. CI/CD Flow Architecture

```mermaid
flowchart TB
    Code["Git Repo<br/>workflows/ +<br/>connections.json +<br/>parameters.json"] -->|"CI: ArchiveFiles@2"| Zip["Immutable Artifact<br/>logicapp-standard-drop.zip"]
    Zip -->|"DEV Zip Deploy"| DevLA["Logic App Standard DEV<br/>App Settings + Managed<br/>Identity"]
    DevLA -->|"Manual Approval Gate"| ProdLA["Logic App Standard PROD<br/>VNet Integrated + Key<br/>Vault Refs"]
    ARM["Consumption ARM Template<br/>template.json +<br/>parameters.env.json"] -->|"AzureResourceManagerTemplateDeployment@3"| ConsLA["Logic App Consumption<br/>Workflow + API<br/>Connections"]
```

---

## 3. Decoupling Environment Configuration (`connections.json` & `parameters.json`)

For **Logic Apps Standard**, hardcoding environment URLs or storage endpoints inside `workflow.json` breaks promotion across DEV -> UAT -> PROD. Instead:

1. **Infrastructure Provisions App Settings & RBAC**: Terraform or Bicep configures App Settings on the Logic App (`BLOB_SERVICE_URI`, `SERVICEBUS_FQDN`, `ALERT_WEBHOOK_URL` backed by `@Microsoft.KeyVault(SecretUri=...)`), and grants the Logic App's System-Assigned Managed Identity RBAC roles (`Storage Blob Data Contributor`, `Azure Service Bus Data Sender`).
2. **`connections.json` Binds to `@appsetting(...)`**: Uses `"authentication": { "type": "ManagedServiceIdentity" }` and `"serviceProviderConfiguration"` parameters referencing `@appsetting('BLOB_SERVICE_URI')`—zero secrets in Git!
3. **`parameters.json` Exposes Workflow Parameters**: Parameterizes environment-specific runtime values (`environmentName`, `retryCount`, `alertSeverityThreshold`) using `@appsetting(...)` lookups so the **exact same ZIP package** promotes untouched from DEV to PROD.
4. **`host.json` Tunes Runtime Concurrency**: Controls workflow extension bundle version, job concurrency, and Application Insights sampling.

---

## 4. Module Files Walkthrough

1. **[`azure-pipelines-logicapps.yml`](azure-pipelines-logicapps.yml)**:
   - Packages Standard workflow artifacts (`host.json`, `connections.json`, `parameters.json`, `workflows/`) via `ArchiveFiles@2` and validates JSON syntax in CI.
   - Demonstrates two CD tracks: **Standard** deployment using `AzureFunctionApp@2` (plus App Setting sync via `AzureCLI@2`), and **Consumption** deployment using `AzureResourceManagerTemplateDeployment@3`.
2. **[`consumption/template.json`](consumption/template.json)** & **[`consumption/parameters.dev.json`](consumption/parameters.dev.json)**:
   - Executable ARM template deploying a System-Assigned Managed Identity Consumption workflow (`Microsoft.Logic/workflows`) triggered by HTTP request and emitting structured operational alert payloads without hardcoded credentials.
3. **[`standard/connections.json`](standard/connections.json)**, **[`standard/parameters.json`](standard/parameters.json)**, **[`standard/host.json`](standard/host.json)**, and **[`standard/workflows/pipeline-alert-router/workflow.json`](standard/workflows/pipeline-alert-router/workflow.json)**:
   - Complete Logic Apps Standard bundle configuration using Managed Identity service-provider connectors (`AzureBlob`, `serviceBus`) and `@appsetting(...)` bindings.

---

## 5. Production Anti-Patterns vs Standards

| Area | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Authentication** | Using SAS connection strings or raw API keys inside `connections.json` | Use `ManagedServiceIdentity` for built-in Service Provider connectors + Key Vault App Setting references | Prevents leaked SAS tokens and eliminates manual key rotation outages |
| **Consumption API Connections** | Deploying OAuth user-consent connectors (`office365`) silently via ARM without pre-authorized connection resource | Isolate stateful OAuth `Microsoft.Web/connections` in an infra bootstrap stage or migrate to Graph/Webhook + Managed Identity | Prevents silent `Unauthenticated` (`401`) failures right after ARM redeployment |
| **Environment Promotion** | Maintaining separate `connections.dev.json` / `connections.prod.json` and swapping files during CD | Keep **one** `connections.json` + `parameters.json` referencing `@appsetting(...)` and manage values in Azure App Settings | Guarantees identical immutable ZIP artifact across DEV, UAT, and PROD |
| **VNet Storage Mount** | Enabling VNet integration without `WEBSITE_CONTENTOVERVNET=1` and private file share access | Configure private endpoints on backing Storage Account + `WEBSITE_CONTENTOVERVNET=1` + `vnetRouteAllEnabled` | Prevents `503 Service Unavailable` / workflow host startup failure after deploy |

---

## 6. Common Failure Scenarios & Troubleshooting

1. **Error: `Workflow host failed to start` / `WEBSITE_CONTENTAZUREFILECONNECTIONSTRING` access denied after VNet lock-down**
   - *Cause*: Logic Apps Standard stores workflow runtime state in Azure Files; locking down the Storage Account firewall blocks the host unless private endpoints + `WEBSITE_CONTENTOVERVNET=1` are configured.
   - *Fix*: Ensure subnet delegation (`Microsoft.Web/serverFarms`), Private Endpoint for `file` & `blob` subresources, and `WEBSITE_CONTENTOVERVNET=1` in App Settings.
2. **Error: `BadRequest` on `connections.json` during workflow load (`Parameter 'BLOB_SERVICE_URI' not found`)**
   - *Cause*: An `@appsetting('...')` key referenced in `connections.json` or `parameters.json` is missing from the target Logic App's App Settings.
   - *Fix*: Validate required App Settings in a pre-deploy `AzureCLI@2` check (`az logicapp config appsettings list`) before `AzureFunctionApp@2` ZIP deployment.
3. **Consumption Logic App Overwrites Manual OAuth Consent Token**
   - *Cause*: Redeploying `Microsoft.Web/connections` with changed properties resets its authorization state.
   - *Fix*: Deploy `Microsoft.Web/connections` once in Terraform/Bicep with `ignore_changes` on auth state, or prefer Managed Identity connections.

---

## 7. Official Documentation References

- [Set Up DevOps Deployment for Standard Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/set-up-devops-deployment-single-tenant-azure-logic-apps)
- [Automate Deployment for Consumption Logic Apps (ARM)](https://learn.microsoft.com/en-us/azure/logic-apps/logic-apps-azure-resource-manager-templates-overview)
- [Create Parameters and Connection References for Standard Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/create-parameters-workflows)
- [Configure `host.json` Settings for Standard Logic Apps](https://learn.microsoft.com/en-us/azure/logic-apps/edit-app-settings-host-settings)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*

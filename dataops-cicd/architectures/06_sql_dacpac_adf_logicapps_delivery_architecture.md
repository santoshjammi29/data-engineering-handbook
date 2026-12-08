# 🏛️ Architecture 06: Enterprise SQL DACPAC, ADF & Logic Apps Delivery Architecture

![Enterprise Azure Data Platform Flagship Architecture](../assets/azure-devops-diagrams/enterprise_azure_data_platform_flagship.webp)
> *Visual Diagram: End-to-end Azure Data Platform delivery uniting Terraform, SQL DACPAC (`SqlPackage`), Azure Data Factory, Logic Apps, Databricks, and Fabric.*

![SQL DACPAC & SqlPackage Lifecycle](../assets/azure-devops-diagrams/sql_dacpac_sqlpackage_lifecycle.webp)
> *Visual Diagram: Build-once `.sqlproj` -> `.dacpac` compilation, `DeployReport` safety inspection, Expand-and-Contract evolution, and `SqlPackage` deployment.*

![Azure Data Factory GitOps & ARM Deployment Flow](../assets/azure-devops-diagrams/adf_gitops_arm_deployment_flow.webp)
> *Visual Diagram: ADF collaboration branch validation, `ARMTemplateForFactory.json` export, trigger lifecycle stop/start orchestration, and environment promotion.*

![Azure Logic Apps Consumption vs Standard Architecture](../assets/azure-devops-diagrams/logic_apps_consumption_vs_standard.webp)
> *Visual Diagram: Architectural comparison of Logic Apps Consumption (ARM + API connections) vs Logic Apps Standard (single-tenant VNet, `connections.json`, slots).*

> **Domain**: Data & Integration Release Engineering  
> **Target Audience**: Database DevOps Engineers, Data Integration Architects, Release Managers  
> **Overview**: Dependency-ordered delivery architecture for coupled Azure data workloads—coordinating Terraform infrastructure, SQL Server `.sqlproj` DACPACs (`SqlPackage`), Azure Data Factory ARM templates, and Logic Apps (Consumption & Standard) across Dev, Staging, and Production without downtime or data loss.

---

## 1. Coupled Workload Release Orchestration

Deploying SQL schemas, Data Factory pipelines, and Logic Apps independently without dependency ordering causes transient runtime breaks (e.g., an ADF pipeline referencing a stored procedure before the DACPAC creates it). This architecture enforces **forward-compatible Expand-and-Contract ordering**:

```mermaid
flowchart LR
    subgraph BuildCI["Stage 1: Build & Static Gates"]
        BuildSQL["dotnet build .sqlproj<br/>(Compile .dacpac)"]
        BuildADF["adf-utilities validate + export<br/>(ARMTemplateForFactory)"]
        BuildLA["Build Logic Apps Standard Zip /<br/>Validate connections.json"]
    end

    subgraph PreCheck["Stage 2: Safety & Drift Gates"]
        SqlReport["SqlPackage /Action:DeployReport<br/>(Block TableRebuild / Drop)"]
        AdfLint["Verify Zero Hardcoded Dev URIs<br/>in ARM Parameters"]
    end

    subgraph OrderedDeploy["Stage 3: Dependency-Ordered Production Deploy"]
        S1["1. Terraform Core Infra and RBAC<br/>(Managed Identities + Connections)"]
        S2["2. SQL DACPAC Expand-Only Publish<br/>(Backward-Compatible with N-1 Apps)"]
        S3["3. ADF Stop Triggers -> ARM Deploy<br/>-> Cleanup -> Start Triggers"]
        S4["4. Logic Apps Standard Slot Deploy<br/>-> Warmup -> Production Slot Swap"]
    end

    subgraph PostVerify["Stage 4: Synthetic Smoke & Rollback Hook"]
        Smoke["Canary Smoke Pipeline +<br/>SQL Query Store / App Insights Check"]
    end

    BuildSQL --> SqlReport --> S1
    BuildADF --> AdfLint --> S1
    BuildLA --> S1
    S1 --> S2 --> S3 --> S4 --> Smoke
```

---

## 2. Low-Level Mechanics & Operational Invariants

### A. SQL Server Database DevOps (`.sqlproj` / DACPAC / `SqlPackage`)
- **Why DACPAC Is Not Automatically Reversible**: `SqlPackage` computes a state-diff script at deployment time. Once a column/table change or data transformation executes, redeploying an older `.dacpac` cannot restore deleted data and will fail if new constraints conflict.
- **Production Safeguards**:
  - Enforce `/p:BlockOnPossibleDataLoss=true` and `/p:DropObjectsNotInSource=false`.
  - Exclude runtime Entra groups/users (`ExcludeObjectTypes=Users;Logins;RoleMembership;Permissions`) when identity bootstrap is managed separately via idempotent post-deploy or IaC scripts.
  - Parse `DeployReport` XML in CI/Staging to fail builds containing unexpected `<Operation Name="TableRebuild">` or `<Operation Name="Drop">` elements.
  - Use **Expand-and-Contract** across two releases:
    1. *Release N*: Expand (add nullable column / dual-write view or proc compatible with both old and new ADF pipelines).
    2. *Release N+1*: Migrate ADF/Logic Apps consumers -> Contract (retire legacy column only after zero active queries reference it).

### B. Azure Data Factory (ADF GitOps + Trigger Lifecycle)
- **Authoring vs Production**: Git integration is enabled **only** in the Dev factory (`collaboration` branch `main`). Staging and Prod factories stay in live ARM mode updated exclusively by Azure Pipelines.
- **Trigger Lock Handling**: Active triggers block ARM updates to the same trigger resource. The release pipeline runs Microsoft's pre/post PowerShell script (`Stop-Start-AdfTriggers.ps1`):
  1. **Pre-Deploy**: Stop triggers modified/deleted in `ARMTemplateForFactory.json` and remove orphaned ADF pipelines/datasets no longer in Git.
  2. **Deploy**: Deploy `ARMTemplateForFactory.json` (or Linked Templates via SAS if exceeding the 4 MB ARM ceiling).
  3. **Post-Deploy**: Restart intended production triggers (`condition: and(succeeded(), ...)` plus alert if any critical trigger remains `Stopped`).

### C. Azure Logic Apps (Consumption vs Standard)
- **Consumption**: Best for lightweight serverless connectors; deployed via ARM templates alongside `Microsoft.Web/connections`. Requires careful OAuth/Service Principal handling so deployments don't break connection consent.
- **Standard (Single-Tenant App Service)**: Enterprise standard for VNet-isolated workflows, built-in high-throughput connectors, and **deployment slots** (`staging` -> `production` zero-downtime swap).
  - Parameterize `connections.json` strictly with `@appsetting('...')` tokens and Key Vault references (`@Microsoft.KeyVault(...)`).
  - Provision `Microsoft.Web/connections/accessPolicies` in Terraform using the Logic App Standard Managed Identity `principalId`.

---

## 3. Trade-Offs & Production Hardening

| Workload | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **Azure SQL** | State-based `.sqlproj` + `SqlPackage` | Table rebuild risk on column reorder/type change | Automated `DeployReport` XML gate + Expand-and-Contract |
| **ADF** | Git in Dev only + ARM to Staging/Prod | Requires trigger stop/start window & parameter maintenance | Automated `arm-template-parameters-definition.json` CI validation |
| **Logic Apps** | Standard (App Service VNet) over Consumption | Fixed App Service Plan baseline cost | Host multiple domain workflows in one Workflow Service Plan (`WS1`/`WS2`) |
| **Rollback** | Forward-fix SQL + Slot Swap/LKG Artifact for ADF/LA | Cannot "undo" destructive SQL DDL via pipeline button | Mandatory PITR restore readiness + `N-1` backward compatibility |

---

## 4. Verification & Observability

- **Canary Smoke Suite**: After Stage 3 (`S4`), run an automated smoke test triggering a synthetic Logic App -> ADF dry-run -> SQL read check -> Application Insights assertion before releasing pipeline lock.
- **Post-Deploy Trigger Audit**: Verify via `az datafactory trigger list` that 100% of production scheduled/event triggers returned to `Started`.
- **Telemetry Correlation**: Tag every ARM deployment and `SqlPackage` run with `Release.ReleaseId` / `Build.BuildId` for rapid correlation in Log Analytics and [Runbook 15 (Production Rollback)](../runbooks/15_production_deployment_rollback.md).

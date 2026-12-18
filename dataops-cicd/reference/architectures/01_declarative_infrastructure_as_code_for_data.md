# 🏛️ Architecture 01: Declarative Infrastructure as Code for Enterprise Azure Data Platforms

![Terraform AzureRM Remote State & WIF Architecture](../../assets/azure-devops-diagrams/terraform_azure_remote_state_wif.webp)
> *Visual Diagram: Terraform (`azurerm`) remote state isolation in Azure Blob Storage with Workload Identity Federation (WIF) and multi-environment promotion.*

![Databricks Asset Bundles (DABs) & Serverless CI/CD Architecture](../../../assets/whiteboards/databricks_dabs_devops_pipeline.webp)
> *Architectural Blueprint: [Databricks Asset Bundles (DABs) & Serverless CI/CD Architecture](../../docs/whiteboard_diagrams/README.md#databricks-asset-bundles-dabs--serverless-cicd-architecture).*

![Enterprise Lakehouse CI/CD Multi-Environment Promotion & Rollback Flow](../../../assets/whiteboards/lakehouse_cicd_promotion_lifecycle_architecture.webp)
> *Architectural Blueprint: [Enterprise Lakehouse CI/CD Multi-Environment Promotion & Rollback Flow](../../docs/whiteboard_diagrams/README.md#enterprise-lakehouse-cicd-multi-environment-promotion--rollback-flow).*

> **Domain**: Cloud Infrastructure & Platform Engineering  
> **Target Audience**: Cloud Platform Architects, Senior DataOps Engineers, DevOps Leads  
> **Overview**: Layered declarative IaC combining Terraform (`azurerm`) / Bicep for Azure Landing Zones, Azure Blob remote state locking, Workload Identity Federation (WIF), and Databricks Asset Bundles (DABs) for workspace workloads.

---

## 1. Layered IaC Control Plane & Component Interaction

Enterprise data platforms split Infrastructure as Code into **distinct blast-radius layers** so high-churn pipeline updates never risk mutating foundational VNet or Key Vault state:

```mermaid
flowchart TD
    subgraph GitControl["1. Git Source of Truth<br/>(Azure Repos)"]
        TFModules["Layer 1-2: Terraform<br/>AzureRM / Bicep<br/>(VNet, Private DNS,<br/>ADLS, SQL, KV, ADF)"]
        DABManifest["Layer 3: Databricks<br/>Asset Bundles<br/>(databricks.yml, Jobs,<br/>DLT, Apps)"]
    end

    subgraph AzDOCI["2. Azure DevOps YAML Control<br/>Plane"]
        PlanStage["PR Plan Stage: Read-Only<br/>WIF Identity<br/>(tfsec / Checkov +<br/>terraform plan)"]
        EnvGate["Protected Environment<br/>Gate (Branch Control +<br/>Manual Approval)"]
        ApplyStage["Apply Stage: Scoped WIF<br/>Identity<br/>(terraform apply +<br/>bundle deploy)"]
    end

    subgraph StatePlane["3. Azure Remote State & Lock<br/>Plane"]
        BlobState["Azure Storage Blob State<br/>(use_azuread_auth = true<br/>+ Blob Lease)"]
        StateGuard["Versioning + Soft Delete<br/>30d + CanNotDelete<br/>Resource Lock"]
    end

    subgraph AzureDataPlane["4. Private Azure Data<br/>Landing Zone"]
        Foundation["VNet, Private Endpoints,<br/>Key Vault,<br/>ADLS Gen2, Azure SQL<br/>Server"]
        Workspace["Azure Databricks<br/>Workspace +<br/>Serverless Lakeflow Jobs"]
    end

    TFModules --> PlanStage --> EnvGate --> ApplyStage
    DABManifest --> PlanStage
    ApplyStage --> BlobState
    BlobState --- StateGuard
    ApplyStage --> Foundation
    ApplyStage --> Workspace
```

---

## 2. Low-Level Mechanics & Operational Invariants

### Three-Layer State Isolation Model
1. **Layer 1 — Connectivity & Security Foundation** (`state/connectivity-prod.tfstate`): Spoke VNets, Subnets, NSGs, Private Endpoints, Private DNS zones, and Managed Identities. Infrequent updates, strictest `Platform-Admin` approval.
2. **Layer 2 — Data Platform Core Services** (`state/data-core-prod.tfstate`): ADLS Gen2 storage accounts, Key Vault (`enable_rbac_authorization = true`), Azure SQL Server, Azure Data Factory, and Azure Databricks Workspace.
3. **Layer 3 — Workload & Compute Bundles** (`databricks.yml` / `.sqlproj` / `ADF ARM`): Managed outside Terraform state using **Databricks Asset Bundles (DABs)**, DACPAC, and ADF GitOps so data engineers iterate independently without acquiring Terraform state locks.

### Production Terraform Backend Configuration (`backend.hcl`)
```hcl
# Azure Blob Storage remote state with Entra ID auth (zero Storage Account Keys / SAS tokens)
resource_group_name  = "rg-platform-tfstate-prod-weu"
storage_account_name = "sttfstateprodweu01"
container_name       = "tfstate"
key                  = "data-platform/prod.terraform.tfstate"
use_azuread_auth     = true
use_oidc             = true
```

### Azure DevOps Multi-Stage Terraform YAML (`Plan -> Gate -> Apply`)
```yaml
stages:
  - stage: ValidateAndPlan
    jobs:
      - job: TerraformPlan
        pool:
          name: 'private-prod-pool'
        steps:
          - task: AzureCLI@2
            displayName: 'Terraform Plan via Keyless WIF'
            inputs:
              azureSubscription: 'sc-azdo-tf-plan-readonly-wif'
              scriptType: 'bash'
              scriptLocation: 'inlineScript'
              addSpnToEnvironment: true
              inlineScript: |
                export ARM_USE_OIDC=true
                export ARM_OIDC_TOKEN="$idToken"
                export ARM_CLIENT_ID="$servicePrincipalId"
                export ARM_TENANT_ID="$tenantId"
                export ARM_SUBSCRIPTION_ID="$(az account show --query id -o tsv)"
                terraform init -backend-config="env/prod.backend.hcl"
                terraform plan -var-file="env/prod.tfvars" -out=prod.tfplan
                terraform show -no-color prod.tfplan > prod_plan_summary.txt
          - publish: $(System.DefaultWorkingDirectory)/prod.tfplan
            artifact: tfplan-prod

  - stage: ApplyProd
    dependsOn: ValidateAndPlan
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: TerraformApply
        environment: 'prod-infrastructure'   # Enforces manual CAB approval + lockBehavior: sequential
        pool:
          name: 'private-prod-pool'
        strategy:
          runOnce:
            deploy:
              steps:
                - download: current
                  artifact: tfplan-prod
                - task: AzureCLI@2
                  displayName: 'Apply Reviewed Plan Artifact'
                  inputs:
                    azureSubscription: 'sc-azdo-tf-apply-prod-wif'
                    scriptType: 'bash'
                    scriptLocation: 'inlineScript'
                    addSpnToEnvironment: true
                    inlineScript: |
                      export ARM_USE_OIDC=true
                      export ARM_OIDC_TOKEN="$idToken"
                      export ARM_CLIENT_ID="$servicePrincipalId"
                      export ARM_TENANT_ID="$tenantId"
                      terraform init -backend-config="env/prod.backend.hcl"
                      terraform apply -input=false "$(Pipeline.Workspace)/tfplan-prod/prod.tfplan"
```

---

## 3. Databricks Asset Bundles (DABs) & OIDC Workload Identity Automation

While Terraform provisions the Databricks workspace, Unity Catalog metastore, and access connectors, **Databricks Asset Bundles (DABs)** declaratively deploy notebooks, Python wheels, Lakeflow / DLT pipelines, and Serverless Jobs:

```mermaid
flowchart TB
    subgraph Repo["Git Repository"]
        DABConfig["databricks.yml (IaC<br/>Bundle Manifest)"]
        Pipelines["Pipeline YAML and Python<br/>Wheels"]
    end

    subgraph CI["Azure Pipelines / GitHub<br/>Actions"]
        OIDC["WIF / OIDC Token<br/>Exchange<br/>(Zero Static Secrets)"]
        Validate["databricks bundle<br/>validate -t prod"]
        Deploy["databricks bundle deploy<br/>-t prod"]
    end

    subgraph Workspace["Production Databricks<br/>Workspace"]
        ServerlessJob["Serverless Lakeflow Job"]
        DBSQL["Serverless SQL Warehouse<br/>Schedule"]
    end

    Repo --> OIDC --> Validate --> Deploy --> ServerlessJob
    Deploy --> DBSQL
```

```yaml
bundle:
  name: enterprise-dataops-pipeline

targets:
  prod:
    mode: production
    workspace:
      root_path: /Shared/.bundle/${bundle.name}/${bundle.target}
    run_as:
      service_principal_name: "<ENTRA_SP_APPLICATION_ID>"
    resources:
      jobs:
        lakehouse_etl_job:
          name: "Daily Lakehouse Gold Pipeline"
          tasks:
            - task_key: "silver_transform"
              notebook_task:
                notebook_path: "./notebooks/silver_transform.py"
```

---

## 4. Trade-Offs & Production Hardening

| Architecture Dimension | Design Choice | Primary Trade-Off | Mitigating Control |
| :--- | :--- | :--- | :--- |
| **IaC Tooling** | Terraform (`azurerm`) + DABs | Dual toolchain vs Azure-native Bicep | Clear boundary: Terraform owns Azure infra; DABs owns workspace jobs |
| **State Security** | `use_azuread_auth = true` + Private Endpoint | Requires Private VNet self-hosted agent | Azure Managed DevOps Pool inside spoke VNet |
| **Concurrency** | Blob Lease Locking + `lockBehavior: sequential` | Queues parallel infra merges | Split state files per domain/layer to reduce lock contention |
| **Plan Integrity** | Apply saved `.tfplan` artifact from Plan stage | Plan invalidates if state mutates in between | Enforce `sequential` Environment lock across Plan -> Apply |

---

## 5. Verification & Observability

- **Nightly Drift Detection**: Schedule a read-only `terraform plan -detailed-exitcode` pipeline (exit code `0` = clean, `2` = out-of-band portal drift) alerting `#platform-incidents` via Azure Monitor / Teams.
- **Policy-as-Code Gates**: Run `checkov` / `tfsec` and `tflint` on every PR to block `public_network_access_enabled = true` or `enable_rbac_authorization = false` before `terraform apply`.
- **State Recovery Readiness**: Continuously verify Blob Versioning, 30-day Soft Delete, and `CanNotDelete` resource locks on `sttfstateprodweu01`.

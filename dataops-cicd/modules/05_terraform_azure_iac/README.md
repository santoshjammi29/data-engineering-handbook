# Module 05: Terraform on Azure (`azurerm`), Remote State & Workload Identity Federation

![Terraform Azure Remote State & Workload Identity Federation](../../assets/azure-devops-diagrams/terraform_azure_remote_state_wif.webp)
> *Visual Reference: [Terraform Azure Remote State & Workload Identity Federation](../../assets/azure-devops-diagrams/terraform_azure_remote_state_wif.webp) — Keyless OIDC/WIF authentication from Azure DevOps to Microsoft Entra ID, Azure Blob Storage lease state locking, `plan`/`apply` gating, and enterprise AzureRM provisioning.*

> **Module Scope & Versions**: Targets **Terraform `1.10.0` (`>= 1.8.0`)**, **`hashicorp/azurerm` `~> 4.0`**, **Azure DevOps `ubuntu-24.04`**, **`AzureCLI@2`** (`addSpnToEnvironment: true` for OIDC token export), and **Azure Storage Blob remote state (`use_oidc = true`, `use_azuread_auth = true`)**.  
> **Code Classification**: All files under `terraform/` (`main.tf`, `variables.tf`, `outputs.tf`, `backend.hcl`) and `azure-pipelines-terraform.yml` are **executable IaC definitions** using `<PLACEHOLDER>` subscription/tenant/backend values. Legacy AWS S3 HCL from earlier modules is preserved inside [`cross-cloud/aws_s3_and_gcp_comparison.md`](cross-cloud/aws_s3_and_gcp_comparison.md).  
> **Canonical Runnable Home**: Production 5-environment Terraform & saved-plan promotion templates live in [`projects/enterprise-azure-data-platform-devops/`](../../projects/enterprise-azure-data-platform-devops/README.md).

---

## 1. Remote State Locking & Keyless OIDC Authentication

*(Migrated and expanded from legacy Module 02)*

Declarative Infrastructure as Code (IaC) requires **centralized, locked remote state** so concurrent pipeline runs never corrupt Azure resource mappings:

1. **Azure Blob Storage Lease Locking (`azurerm` backend)**:
   - Unlike legacy AWS DynamoDB sidecar lock tables, Azure Storage natively supports **Blob Leases** (`Acquire Lease` API). When `terraform plan` or `terraform apply` runs, Terraform acquires an exclusive lease on `dev.tfstate`; any concurrent run immediately fails with `Error acquiring the state lock`.
   - Enable **Blob Versioning** and **Soft Delete (30 days)** on the state Storage Account so accidental state corruption can be recovered.
2. **Azure AD RBAC Auth (`use_azuread_auth = true`)**:
   - Eliminates Storage Account access keys (`ARM_ACCESS_KEY`) and SAS tokens completely. The pipeline identity authenticates to `tfstate` via Entra ID RBAC (`Storage Blob Data Contributor`).
3. **Workload Identity Federation (`use_oidc = true`)**:
   - Azure DevOps `AzureCLI@2` with `addSpnToEnvironment: true` issues a short-lived federated OIDC token (`idToken`), exported to `ARM_OIDC_TOKEN`, `ARM_CLIENT_ID`, and `ARM_TENANT_ID`. Zero client secrets are stored in Azure DevOps or Key Vault.

---

## 2. Enterprise Terraform CI/CD Architecture

```mermaid
flowchart TB
    PR["Pull Request to main"] -->|"fmt + validate +<br/>tflint"| PlanPR["PR Stage: terraform plan<br/>Read-Only Preview in PR"]
    Main["Merge to main"] -->|"CI Stage"| PlanArtifact["Save tfplan + Checkov<br/>Scan<br/>PublishPipelineArtifact@1"]
    PlanArtifact -->|"DEV Auto-Apply"| ApplyDev["Apply DEV<br/>backend: dev.tfstate"]
    ApplyDev -->|"Manual Approval +<br/>Plan Review"| ApplyProd["Apply PROD<br/>backend: prod.tfstate"]
    ApplyDev -.->|"OIDC Token + Blob<br/>Lease"| BlobState[("Azure Blob tfstate<br/>Versioning + Soft Delete")]
    ApplyProd -.->|"OIDC Token + Blob<br/>Lease"| BlobState
```

---

## 3. Core AzureRM Landing-Zone Resources Covered

The executable Terraform configuration in [`terraform/main.tf`](terraform/main.tf) provisions an enterprise Azure Data Platform foundation:

1. **Resource Group** (`azurerm_resource_group`): Logical lifecycle and RBAC boundary per workload/environment.
2. **Networking & Private Connectivity** (`azurerm_virtual_network`, `azurerm_subnet`, `azurerm_network_security_group`, `azurerm_private_endpoint`): Isolated VNet with Databricks host/container delegated subnets (`Microsoft.Databricks/workspaces`) and a Private Endpoint for Key Vault.
3. **Storage & ADLS Gen2 Lakehouse** (`azurerm_storage_account` with `is_hns_enabled = true`, `azurerm_storage_data_lake_gen2_filesystem`): Hierarchical Namespace enabled for `bronze`, `silver`, and `gold` containers, TLS 1.2 enforced, and `prevent_destroy` lifecycle protection guidance.
4. **Azure Key Vault** (`azurerm_key_vault`): RBAC authorization enabled (`rbac_authorization_enabled = true` in `azurerm ~> 4.0`), purge protection enabled, and network ACLs.
5. **Azure Data Factory** (`azurerm_data_factory`): System-Assigned Managed Identity enabled and public network access disabled by default.
6. **Azure Databricks Workspace** (`azurerm_databricks_workspace`): `premium` SKU with VNet injection (`custom_parameters`) into the dedicated subnets.
7. **Azure Monitor & Diagnostics** (`azurerm_log_analytics_workspace`, `azurerm_monitor_diagnostic_setting`): Centralizes Key Vault audit logs and platform telemetry.

---

## 4. Module Files Walkthrough

- **[`azure-pipelines-terraform.yml`](azure-pipelines-terraform.yml)**: Multi-stage Azure DevOps YAML executing `terraform fmt -check`, `terraform validate`, `terraform plan -out=tfplan`, publishing the plan artifact, and running `terraform apply` across DEV and approval-gated PROD via OIDC/WIF.
- **[`terraform/main.tf`](terraform/main.tf)**, **[`terraform/variables.tf`](terraform/variables.tf)**, **[`terraform/outputs.tf`](terraform/outputs.tf)**, **[`terraform/backend.hcl`](terraform/backend.hcl)**: Production-structured `azurerm ~> 4.0` configuration.
- **[`cross-cloud/aws_s3_and_gcp_comparison.md`](cross-cloud/aws_s3_and_gcp_comparison.md)**: Side-by-side comparison of Azure ADLS Gen2 vs AWS S3 (preserving the legacy `aws_s3_bucket` HCL) vs GCP Cloud Storage, plus state-locking and OIDC parity across clouds.

---

## 5. Production Anti-Patterns vs Standards

| Area | ❌ Anti-Pattern / Bad Practice | ✅ Production Standard / Good Practice | Operational Blast Radius |
|---|---|---|---|
| **Apply Without Plan Artifact** | Running `terraform apply -auto-approve` blindly on a fresh workspace in PROD | Run `terraform plan -out=tfplan` -> inspect summary -> require Environment approval -> `terraform apply tfplan` | Prevents unexpected resource destruction (`-/+ destroy and recreate`) from hitting PROD |
| **State Credentials** | Storing `ARM_ACCESS_KEY` or SPN `client_secret` in Azure DevOps variable groups | Use **Workload Identity Federation (`ARM_USE_OIDC=true`)** + `use_azuread_auth = true` | Eliminates static admin keys that bypass RBAC auditing and expire unexpectedly |
| **Shared Monolith State** | Putting hub networking, AKS, SQL, and 20 data lakes into one `global.tfstate` | Split state files by lifecycle & blast radius (`networking.tfstate`, `data-platform-dev.tfstate`) | Prevents a minor ADF tag edit from locking or risking core VNet state |
| **Manual Portal Hotfixes** | Modifying NSG rules or Key Vault firewalls manually in Azure Portal ("ClickOps") | Schedule nightly `terraform plan -detailed-exitcode` drift-detection pipeline + Azure Policy `Audit` | Stops silent configuration drift that causes surprise deletions on next `apply` |

---

## 6. Common Failure Scenarios & Troubleshooting

1. **Error: `Error acquiring the state lock: blobs.Client#AcquireLease: StatusCode=409`**
   - *Cause*: A previous pipeline was cancelled mid-apply or another run is actively mutating the same state key.
   - *Fix*: Confirm no pipeline job is running in Azure DevOps; break the stale blob lease via Azure CLI (`az storage blob lease break`) or `terraform force-unlock <LOCK_ID>` only after verifying no active run exists.
2. **Error: `building account: could not acquire access token to parse claims` with OIDC**
   - *Cause*: `ARM_OIDC_TOKEN` was not exported from `AzureCLI@2` (`addSpnToEnvironment: true` omitted) or `use_oidc = true` missing from backend/provider config.
   - *Fix*: Set `addSpnToEnvironment: true` on `AzureCLI@2` and map `ARM_OIDC_TOKEN="$idToken"`, `ARM_CLIENT_ID="$servicePrincipalId"`, `ARM_TENANT_ID="$tenantId"`, `ARM_USE_OIDC="true"`.
3. **Databricks VNet Injection Fails with `SubnetDoesNotHaveDelegation`**
   - *Cause*: Databricks host/container subnets lack `delegation` for `Microsoft.Databricks/workspaces` or lack NSG association before workspace creation.
   - *Fix*: Explicitly bind `azurerm_subnet_network_security_group_association` and pass `depends_on` / association IDs into `custom_parameters`.

---

## 7. Official Documentation References

- [Terraform AzureRM Provider Documentation (`azurerm ~> 4.0`)](https://registry.terraform.io/providers/hashicorp/azurerm/latest/docs)
- [Store Terraform State in Azure Storage (`azurerm` Backend)](https://learn.microsoft.com/en-us/azure/developer/terraform/store-state-in-azure-storage)
- [Authenticate Terraform to Azure Using Workload Identity Federation](https://learn.microsoft.com/en-us/azure/developer/terraform/authenticate-to-azure-with-workload-identity)
- [Deploy Azure Databricks Workspace with VNet Injection via Terraform](https://learn.microsoft.com/en-us/azure/databricks/administration-guide/cloud-configurations/azure/vnet-inject)

---

> *Last verified: `2026-12-02` · Tool versions aligned with [`versions.json`](../../versions.json) (`ubuntu-24.04`, `terraform 1.10.0`, `azurerm ~> 4.0`, `Microsoft.Build.Sql 2.4.0`, `SqlPackage 170.6.60`).*

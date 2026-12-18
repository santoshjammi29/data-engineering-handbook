# Step 02 (`L2` Practitioner): Infrastructure as Code — Terraform, Remote State & Cloud Networking

> **Mastery Level**: `L2` Practitioner → Data Platform Engineer | **Estimated Time**: 90–120 mins  
> **Prerequisites**: [Step 01: Git, Pre-Commit & Hardened Docker](01-foundations-git-docker-local-dev.md)  
> **Navigation**: [← Step 01](01-foundations-git-docker-local-dev.md) · [Guide Index](README.md) · [Next: Step 03 CI/CD, DABs & dbt →](03-cicd-github-actions-dabs-and-dbt.md)

---

## 1. Mental Model: Why "ClickOps" Fails at Scale

Clicking through the Azure Portal or AWS Console to create a Storage Account, Key Vault, and Databricks workspace works once—and then becomes an operational nightmare:
- Nobody remembers which firewall rule or RBAC role was clicked in `DEV`, so `PROD` breaks on launch day.
- Two engineers edit the same resource simultaneously and overwrite each other.
- Auditors ask *"Who opened public network access on the production lakehouse?"* and there is no Git commit trail.

**Terraform** solves this by turning cloud infrastructure into **declarative, version-controlled, peer-reviewed code** with an automated diff (`terraform plan`) before any change touches `PROD`.

---

## 2. Production Terraform Architecture (Remote State + Keyless OIDC)

```mermaid
flowchart TB
    PR["Pull Request"] -->|"fmt + validate + checkov"| PlanPR["Read-Only terraform plan<br/>(Commented on PR)"]
    Main["Merge to main"] -->|"CI Stage"| SavedPlan["terraform plan -out=tfplan<br/>(Saved Immutable Artifact)"]
    SavedPlan -->|"Auto-Apply"| Dev["Apply DEV<br/>(dev.tfstate)"]
    Dev -->|"Manual Approval + Plan Review"| Prod["Apply PROD<br/>(prod.tfstate)"]
    Dev -.->|"Entra WIF OIDC + Blob Lease"| State[("Azure Blob Remote State<br/>Versioning + Soft Delete")]
    Prod -.->|"Entra WIF OIDC + Blob Lease"| State
```

### The 4 Non-Negotiable Production Terraform Invariants
1. **Remote State with Native Locking**: Never keep `terraform.tfstate` on a laptop or in Git (state files contain sensitive resource metadata). Store state in Azure Blob Storage (native **Blob Lease** locking) or AWS S3 (native S3 lockfile / DynamoDB) with **Versioning + 30-day Soft Delete** enabled.
2. **Zero Static Credentials (`use_oidc = true`, `use_azuread_auth = true`)**: Never store `ARM_ACCESS_KEY` or Service Principal client secrets. Authenticate via **Workload Identity Federation (OIDC)** and Entra ID RBAC (`Storage Blob Data Contributor`).
3. **Blast-Radius State Splitting**: Split state by lifecycle (`networking.tfstate`, `data-platform-dev.tfstate`, `data-platform-prod.tfstate`) instead of one giant `global.tfstate`.
4. **Saved Plan Promotion (`plan -out=tfplan` → `apply tfplan`)**: Never run `terraform apply -auto-approve` blindly in `PROD`; always apply the exact reviewed plan binary.

---

## 3. Production-Ready Terraform Configuration (`azurerm ~> 4.0`)

### 3.1 Remote Backend (`backend.tf`)
```hcl
terraform {
  required_version = ">= 1.8.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  backend "azurerm" {
    # Passed per-environment via -backend-config=environments/prod.hcl
    use_oidc         = true
    use_azuread_auth = true
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy = false
    }
  }
  use_oidc = true
}
```

### 3.2 Hardened ADLS Gen2 Lakehouse & Key Vault (`main.tf` Excerpt)
```hcl
resource "azurerm_storage_account" "lakehouse" {
  name                            = "stlakehouse${var.environment}01"
  resource_group_name             = azurerm_resource_group.data.name
  location                        = azurerm_resource_group.data.location
  account_tier                    = "Standard"
  account_replication_type        = var.environment == "prod" ? "ZRS" : "LRS"
  is_hns_enabled                  = true # Required for ADLS Gen2
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false # Private Endpoint only in PROD

  lifecycle {
    prevent_destroy = true # Protects PROD data lake from accidental terraform destroy
  }
}

resource "azurerm_key_vault" "platform" {
  name                          = "kv-lakehouse-${var.environment}-01"
  resource_group_name           = azurerm_resource_group.data.name
  location                      = azurerm_resource_group.data.location
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "standard"
  rbac_authorization_enabled    = true  # Modern Entra RBAC over legacy Access Policies
  purge_protection_enabled      = true  # Mandatory for production CMK / compliance
  soft_delete_retention_days    = 90
  public_network_access_enabled = false
}
```

> **Repo Deep Dive**: Inspect the full 5-environment runnable Terraform templates in [`projects/enterprise-azure-data-platform-devops/infra/terraform/`](../../projects/enterprise-azure-data-platform-devops/README.md) and [Module 05: Terraform on Azure](../../modules/05_terraform_azure_iac/README.md).

---

## 4. Cloud Networking & Private Perimeter Essentials

In production enterprise lakehouses, **data never traverses the public internet**:

| Layer | Security Control | Purpose |
| :--- | :--- | :--- |
| **Virtual Network (VNet/VPC)** | Hub-and-Spoke topology with isolated data spoke | Separates compute, storage, and egress firewall inspection |
| **Private Endpoints / PrivateLink** | Private IP inside your VNet for ADLS Gen2, SQL, Key Vault, ACR | Allows setting `public_network_access_enabled = false` |
| **Databricks VNet Injection + NPIP** | Delegated host/container subnets + No Public IP (NPIP) | Eliminates public IPs on Spark worker nodes |
| **Split-Horizon Private DNS** | `privatelink.dfs.core.windows.net`, `privatelink.vaultcore.azure.net` | Ensures hostnames resolve to `10.x.x.x` private IPs inside VNet |
| **Egress Firewall + UDRs** | Force `0.0.0.0/0` through Azure Firewall / NAT Gateway | Prevents data exfiltration to unauthorized external endpoints |

> **Repo Deep Dive**: See [Security Module 03: Cloud Networking & Perimeter Defense](../../security/modules/03_cloud_networking_and_perimeter_defense/README.md).

---

## 5. Bad vs. Good Practice (Terraform & State Operations)

| Dimension | ❌ Bad Practice | ✅ Good Practice | Operational Impact |
| :--- | :--- | :--- | :--- |
| **PROD Apply** | `terraform apply -auto-approve` directly on `main` | `terraform plan -out=tfplan` → human review → `terraform apply tfplan` | Prevents surprise `-/+ destroy and recreate` of PROD databases |
| **Drift Management** | Ignoring manual Portal hotfixes until next release | Nightly scheduled `terraform plan -detailed-exitcode` drift alert | Catches unauthorized ClickOps within 24 hours |
| **Destructive Protection** | No `lifecycle` guards on stateful storage/DBs | `prevent_destroy = true` + Azure Resource Locks (`CanNotDelete`) | Stops accidental wipe of terabytes of Delta tables |
| **IaC Security Scanning** | Deploying raw HCL without policy checks | Gate PRs with **Checkov** + **Trivy IaC** + **OPA/Conftest** | Blocks public storage buckets and unencrypted disks before apply |

---

## 6. Step-by-Step Verification & Common Failures

### Local Validation & Policy Gate (`[READ-ONLY]`)
```bash
# 1. Enforce canonical formatting
terraform fmt -check -recursive

# 2. Validate HCL syntax and provider schemas
terraform init -backend=false
terraform validate

# 3. Scan Terraform for cloud misconfigurations (public blobs, missing TLS, etc.)
checkov -d . --framework terraform --compact

# 4. Detect live infrastructure drift (exit code 0 = clean, 2 = drift detected)
terraform plan -detailed-exitcode -var-file="environments/prod.tfvars"
```

### Common Production Failure: `Error acquiring the state lock (StatusCode=409)`
- **Root Cause**: A previous CI job was forcefully cancelled mid-apply, leaving a stale Azure Blob Lease on `prod.tfstate`, **or** another pipeline is actively running.
- **Safe Recovery**:
  1. **`[READ-ONLY]`** Verify zero active Terraform pipelines are running in GitHub Actions / Azure DevOps.
  2. **`[MUTATING]`** Only after confirming no active run exists, run `terraform force-unlock <LOCK_ID>` (or `az storage blob lease break`).
  3. Follow the complete recovery procedure in [Runbook 01: Terraform State Lock Deadlock & Drift Disaster Recovery](../../reference/runbooks/01_iac_state_lock_and_drift_disaster_recovery.md).

---

## 7. Continue Your Path

- **Next Chapter**: [Step 03: CI/CD Delivery — GitHub Actions, Databricks DABs & dbt Slim CI →](03-cicd-github-actions-dabs-and-dbt.md)
- **Related Hands-On Labs**: [Lab 05: Terraform AzureRM Remote State & WIF](../../exercises/lab_05_terraform_azure_remote_state_wif.md) · [Lab 06: Key Vault, Private Endpoints & Security](../../exercises/lab_06_keyvault_private_endpoints_security.md)

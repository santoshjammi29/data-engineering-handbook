# Lab 05: Terraform AzureRM Modules, Remote Blob State Locking & Entra Workload Identity Federation

> **Level**: `L3 (Senior Engineer)` | **Estimated Time**: 120 minutes  
> **Prerequisites**: Terraform (`>= 1.7.0`), Azure CLI (`>= 2.60`), test Azure subscription  
> **Flagship Reference**: [`infra/terraform/`](../projects/enterprise-azure-data-platform-devops/infra/terraform/)

---

## Learning Objectives
1. Configure **partial `azurerm` remote backend** with Azure Blob lease locking and Entra ID (`use_oidc = true`).
2. Provision multi-environment Azure data infrastructure (`dev`, `test`, `uat`, `prod`) using `.tfvars` separation without duplicating HCL.
3. Eliminate long-lived Service Principal client secrets using **Workload Identity Federation (OIDC)**.

---

## Exercises

### Exercise 5.1 — Local Syntax & Format Verification (Zero Azure Spend)
Validate the flagship Terraform configuration locally without connecting to a remote state backend:
```bash
cd projects/enterprise-azure-data-platform-devops/infra/terraform
terraform fmt -check -recursive
terraform init -backend=false
terraform validate
```

### Exercise 5.2 — Bootstrap Remote State Storage & Test `dev` Plan
In a dedicated test Azure subscription, create the remote state container (only once per subscription) and initialize `dev` state:
```bash
# Bootstrap remote state storage (one-time)
az group create --name rg-ebdp-tfstate-uksouth --location uksouth
az storage account create \
  --name stebdptfstate01 \
  --resource-group rg-ebdp-tfstate-uksouth \
  --sku Standard_ZRS \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false
az storage container create \
  --name tfstate \
  --account-name stebdptfstate01 \
  --auth-mode login

# Initialize with partial backend config (never hardcode keys in backend.tf)
terraform init -reconfigure \
  -backend-config="resource_group_name=rg-ebdp-tfstate-uksouth" \
  -backend-config="storage_account_name=stebdptfstate01" \
  -backend-config="container_name=tfstate" \
  -backend-config="key=ebdp-dev.tfstate"

# Generate execution plan for dev
terraform plan -var-file="environments/dev.tfvars" -out="tfplan-dev"
```

### Exercise 5.3 — Configure Entra ID Workload Identity Federation (OIDC)
Compare how [`terraform-deploy.yml`](../projects/enterprise-azure-data-platform-devops/pipelines/templates/terraform-deploy.yml) authenticates:
- Uses `AzureCLI@2` with `addSpnToEnvironment: true`
- Exports `ARM_USE_OIDC=true`, `ARM_CLIENT_ID`, `ARM_TENANT_ID`, `ARM_OIDC_TOKEN`
- Zero static `ARM_CLIENT_SECRET` stored in Azure DevOps variable groups.

---

## Verification Commands

```bash
# 1. Verify all 4 environment tfvars files exist and pass naming/validation rules
ls -1 projects/enterprise-azure-data-platform-devops/infra/terraform/environments/*.tfvars

# 2. Verify backend.tf uses OIDC and does not hardcode storage_account_name or access_key
grep -n "use_oidc" projects/enterprise-azure-data-platform-devops/infra/terraform/backend.tf
grep -rn "access_key" projects/enterprise-azure-data-platform-devops/infra/terraform/ || echo "PASS: No hardcoded storage keys"

# 3. Verify private endpoints toggle is false in dev/test and true in uat/prod
grep -rn "enable_private_endpoints" projects/enterprise-azure-data-platform-devops/infra/terraform/environments/
```

---

## Deliverables
- [ ] `terraform fmt -check -recursive` and `terraform validate` passed cleanly.
- [ ] Remote Blob backend initialized via `-backend-config` flags with zero static SAS/access keys.
- [ ] Verified OIDC environment variables in `terraform-deploy.yml` and environment parity across `dev/test/uat/prod.tfvars`.

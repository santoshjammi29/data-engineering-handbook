# Partial Azure Storage Backend Config for Terraform Remote State
# Passed via: terraform init -backend-config="backend.hcl" -backend-config="key=dataops-platform/<env>.tfstate"
# Uses Entra ID RBAC + OIDC Workload Identity Federation (zero Storage Account keys).

resource_group_name  = "<TFSTATE_RG_NAME>"
storage_account_name = "<TFSTATE_STORAGE_ACCOUNT>"
container_name       = "tfstate"
use_azuread_auth     = true
use_oidc             = true

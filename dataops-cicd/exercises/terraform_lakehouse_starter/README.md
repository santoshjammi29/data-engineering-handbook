# Terraform + Bicep Lakehouse IaC Starter (Zero Trust)

Dual-template Azure Lakehouse infrastructure blueprint provisioning:
- **ADLS Gen2 Storage Account** (HNS enabled, HTTPS-only, TLS 1.2+, public network disabled, soft delete)
- **Azure Key Vault** (RBAC authorization, soft delete + purge protection)
- **Databricks Workspace** (Premium SKU, keyless managed identity posture)

## Run Local Policy Gate (Zero Dependencies)
```bash
python3 dataops-cicd/exercises/terraform_lakehouse_starter/validate_iac.py
```

## Production Validation
```bash
terraform fmt -check -recursive && terraform validate
az bicep build --file main.bicep
```

# Terraform Azure Banking Landing Zone

Provisions a Zero-Trust Azure foundation for the Banking Data Engineering & Intelligence Platform:

- **Azure Key Vault**: RBAC authorization enabled, 90-day soft delete, purge protection, `public_network_access_enabled = false`.
- **ADLS Gen2**: Hierarchical Namespace (`is_hns_enabled = true`), TLS 1.2 minimum, `shared_access_key_enabled = false` (Entra ID RBAC only), `bronze`/`silver`/`gold`/`quarantine` filesystems.
- **Private Endpoints**: Dedicated `snet-private-endpoints` subnet with Private Service Connections for both Key Vault (`vault`) and ADLS Gen2 (`dfs`).

## Validation & Usage

```bash
terraform init -backend=false
terraform validate
terraform plan -var="environment=dev"
```

## Cost & Cleanup Notes

- **Estimated dev cost**: ADLS Gen2 LRS + Key Vault Standard + 2 Private Endpoints incur modest hourly private-endpoint charges (~USD 15–20/month when idle).
- **Cleanup**: Run `terraform destroy -var="environment=dev"` after sandbox validation. Note that Key Vault `purge_protection_enabled = true` retains soft-deleted vaults for 90 days; use a unique suffix in ephemeral dev accounts.

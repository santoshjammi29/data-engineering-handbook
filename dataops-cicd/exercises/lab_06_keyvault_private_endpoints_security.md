# Lab 06: Zero-Trust Networking, Key Vault RBAC, Private Endpoints & Pipeline Security Gates

> **Level**: `L3 (Senior Engineer)` | **Estimated Time**: 120 minutes  
> **Prerequisites**: [Lab 05](lab_05_terraform_azure_remote_state_wif.md), `gitleaks` (optional), Azure CLI (`az`)  
> **Curriculum Alignment**: [`curriculum/level_3_senior_engineer.md`](../curriculum/level_3_senior_engineer.md)

---

## Learning Objectives
1. Audit **Key Vault RBAC** (`enable_rbac_authorization = true`, `purge_protection_enabled = true`) vs legacy Access Policies.
2. Design **Private Endpoint + Private DNS Zone** connectivity for ADLS Gen2, Key Vault, and Azure SQL using **Self-Hosted Azure DevOps Agents** inside a hub/spoke VNet.
3. Enforce **shift-left secret scanning** (`gitleaks`) and least-privilege Managed Identity RBAC (`Storage Blob Data Contributor`, `Key Vault Secrets User`).

---

## Exercises

### Exercise 6.1 — Audit Zero-Trust Controls in Flagship Terraform
Inspect [`infra/terraform/main.tf`](../projects/enterprise-azure-data-platform-devops/infra/terraform/main.tf) for these 5 mandatory security controls:
1. `azurerm_storage_account.adls`: `shared_access_key_enabled = false`, `allow_nested_items_to_be_public = false`, `min_tls_version = "TLS1_2"`.
2. `azurerm_key_vault.platform`: `enable_rbac_authorization = true`, `purge_protection_enabled = true`, `soft_delete_retention_days = 90`.
3. `azurerm_mssql_server.dwh`: `azuread_authentication_only = true` (Entra-only authentication; zero SQL username/password).
4. `azurerm_monitor_diagnostic_setting.key_vault`: streams `AuditEvent` logs to Log Analytics.
5. `azurerm_role_assignment`: grants ADF and Logic Apps Managed Identities least-privilege roles without `Owner` or `Contributor`.

### Exercise 6.2 — Design Private VNet Self-Hosted Agent Architecture
When `enable_private_endpoints = true` (`uat` and `prod`), Microsoft-hosted runners (`ubuntu-latest`) cannot reach private endpoints (`*.privatelink.database.windows.net`, `*.privatelink.vaultcore.azure.net`).

Document the required Private DNS Zones and VNet integration:
```mermaid
flowchart TB
    Agent["Self-Hosted Agent VMSS<br/>snet-devops-agents"] -->|"Private DNS<br/>Resolution"| DNS["Private DNS Zones<br/>privatelink.database.windows.net<br/>privatelink.vaultcore.azure.net"]
    Agent -->|"Private Link 443 /<br/>1433"| PE["Private Endpoints<br/>snet-private-endpoints"]
    PE --> SQL["Azure SQL DWH<br/>Public Access Disabled"]
    PE --> KV["Key Vault<br/>Public Access Disabled"]
```

### Exercise 6.3 — Run Secret Hygiene Scan Locally
Execute a regex and Gitleaks-style check across the flagship repository to ensure zero credentials leaked into `.tfvars`, `.json`, `.yml`, or `.sql` files.

---

## Verification Commands

```bash
# 1. Verify Zero-Trust properties in main.tf
grep -nE "(shared_access_key_enabled|enable_rbac_authorization|purge_protection_enabled|azuread_authentication_only)" \
  projects/enterprise-azure-data-platform-devops/infra/terraform/main.tf

# 2. Verify zero static client_secret or SAS tokens across the flagship project
grep -rnE "(client_secret|AccountKey=|SharedAccessSignature|\?sv=20)" \
  projects/enterprise-azure-data-platform-devops/ || echo "PASS: Zero static credentials detected"

# 3. Verify Key Vault AuditEvent diagnostic logging is configured
grep -A 6 "azurerm_monitor_diagnostic_setting" \
  projects/enterprise-azure-data-platform-devops/infra/terraform/main.tf
```

---

## Deliverables
- [ ] Audited and verified all 5 Zero-Trust controls in `infra/terraform/main.tf`.
- [ ] Documented Private DNS Zone mapping (`privatelink.blob/dfs/vaultcore/database.windows.net`) for self-hosted VNet agents.
- [ ] Confirmed zero static credentials or SAS tokens across the flagship project.

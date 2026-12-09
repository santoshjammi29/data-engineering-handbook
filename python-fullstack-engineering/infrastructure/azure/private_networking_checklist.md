# Azure Private Networking & Zero-Trust Checklist

Use this checklist before promoting any banking workload from `dev` to `staging` or `prod`:

- [ ] **Public Network Access Disabled**: ADLS Gen2, Azure Key Vault, PostgreSQL Flexible Server, and Azure OpenAI have `publicNetworkAccess = Disabled`.
- [ ] **Private Endpoints Provisioned**: Dedicated `snet-private-endpoints` subnet with Private Service Connections for `dfs`, `blob`, `vault`, and `postgresqlServer`.
- [ ] **Private DNS Zones Linked**: `privatelink.dfs.core.windows.net`, `privatelink.vaultcore.azure.net`, and `privatelink.postgres.database.azure.com` linked to the platform VNet.
- [ ] **NSG & Firewall Egress Control**: All outbound internet traffic routed through Azure Firewall / NAT Gateway with explicit FQDN allow-lists.
- [ ] **TLS 1.2+ & Cipher Policy**: Minimum TLS 1.2 enforced on Front Door, APIM, Storage, and Database endpoints.
- [ ] **Diagnostic Settings**: VNet Flow Logs, Key Vault AuditEvents, and Storage Read/Write/Delete logs forwarded to Azure Log Analytics (365+ day retention).

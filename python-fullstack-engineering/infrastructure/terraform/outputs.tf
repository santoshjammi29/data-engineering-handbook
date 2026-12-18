output "resource_group_name" {
  value       = azurerm_resource_group.platform.name
  description = "Provisioned Azure Resource Group name."
}

output "key_vault_uri" {
  value       = azurerm_key_vault.platform.vault_uri
  description = "Private Azure Key Vault URI."
}

output "adls_dfs_endpoint" {
  value       = azurerm_storage_account.adls.primary_dfs_endpoint
  description = "ADLS Gen2 Hierarchical Namespace DFS endpoint."
}

output "medallion_filesystems" {
  value       = [for fs in azurerm_storage_data_lake_gen2_filesystem.medallion : fs.name]
  description = "Provisioned ADLS Gen2 medallion filesystems."
}

output "resource_group_name" {
  description = "Provisioned platform Resource Group name."
  value       = azurerm_resource_group.platform.name
}

output "adls_gen2_dfs_endpoint" {
  description = "Primary ADLS Gen2 DFS endpoint URL."
  value       = azurerm_storage_account.datalake.primary_dfs_endpoint
}

output "key_vault_uri" {
  description = "Azure Key Vault URI."
  value       = azurerm_key_vault.platform.vault_uri
}

output "data_factory_id" {
  description = "Resource ID of the Azure Data Factory instance."
  value       = azurerm_data_factory.platform.id
}

output "data_factory_principal_id" {
  description = "System-Assigned Managed Identity Principal ID of Azure Data Factory."
  value       = azurerm_data_factory.platform.identity[0].principal_id
}

output "databricks_workspace_url" {
  description = "Azure Databricks workspace URL."
  value       = azurerm_databricks_workspace.platform.workspace_url
}

output "log_analytics_workspace_id" {
  description = "Log Analytics Workspace resource ID."
  value       = azurerm_log_analytics_workspace.platform.id
}

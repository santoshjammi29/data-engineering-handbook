output "resource_group_name" {
  description = "Provisioned Azure Resource Group name."
  value       = azurerm_resource_group.platform.name
}

output "adls_account_name" {
  description = "ADLS Gen2 Storage Account name."
  value       = azurerm_storage_account.adls.name
}

output "key_vault_name" {
  description = "Azure Key Vault name."
  value       = azurerm_key_vault.platform.name
}

output "key_vault_uri" {
  description = "Azure Key Vault URI."
  value       = azurerm_key_vault.platform.vault_uri
}

output "sql_server_fqdn" {
  description = "Azure SQL Server fully qualified domain name."
  value       = azurerm_mssql_server.dwh.fully_qualified_domain_name
}

output "sql_database_name" {
  description = "Azure SQL Database name."
  value       = azurerm_mssql_database.banking_dwh.name
}

output "adf_name" {
  description = "Azure Data Factory instance name."
  value       = azurerm_data_factory.platform.name
}

output "logic_app_standard_name" {
  description = "Azure Logic App Standard instance name."
  value       = azurerm_logic_app_standard.alert_dispatcher.name
}

output "databricks_workspace_url" {
  description = "Azure Databricks workspace URL."
  value       = "https://${azurerm_databricks_workspace.lakehouse.workspace_url}"
}

output "log_analytics_workspace_id" {
  description = "Log Analytics workspace resource ID."
  value       = azurerm_log_analytics_workspace.monitoring.id
}

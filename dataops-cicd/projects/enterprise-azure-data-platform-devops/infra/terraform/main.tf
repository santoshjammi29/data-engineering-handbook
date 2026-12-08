locals {
  name_prefix = "${var.project_prefix}-${var.environment}"
  # Storage and Key Vault names must omit hyphens where required or stay within length limits
  storage_name = replace("${var.project_prefix}${var.environment}adls01", "-", "")

  common_tags = merge(
    {
      Project            = "EnterpriseBankingDataPlatform"
      Environment        = var.environment
      ManagedBy          = "Terraform"
      CostCenter         = var.cost_center
      DataClassification = var.data_classification
    },
    var.tags
  )
}

data "azurerm_client_config" "current" {}

# 1. Core Resource Group
resource "azurerm_resource_group" "platform" {
  name     = "rg-${local.name_prefix}-${var.location}"
  location = var.location
  tags     = local.common_tags
}

# 2. Observability: Log Analytics Workspace & Application Insights
resource "azurerm_log_analytics_workspace" "monitoring" {
  name                = "log-${local.name_prefix}-01"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_retention_days
  tags                = local.common_tags
}

resource "azurerm_application_insights" "platform" {
  name                = "appi-${local.name_prefix}-01"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  workspace_id        = azurerm_log_analytics_workspace.monitoring.id
  application_type    = "web"
  tags                = local.common_tags
}

# 3. ADLS Gen2 Lakehouse Storage (Hierarchical Namespace Enabled)
resource "azurerm_storage_account" "adls" {
  name                            = local.storage_name
  resource_group_name             = azurerm_resource_group.platform.name
  location                        = azurerm_resource_group.platform.location
  account_tier                    = "Standard"
  account_replication_type        = var.storage_replication_type
  account_kind                    = "StorageV2"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  shared_access_key_enabled       = false
  public_network_access_enabled   = !var.enable_private_endpoints

  blob_properties {
    delete_retention_policy {
      days = var.environment == "prod" ? 30 : 7
    }
    container_delete_retention_policy {
      days = var.environment == "prod" ? 30 : 7
    }
  }

  tags = local.common_tags
}

resource "azurerm_storage_data_lake_gen2_filesystem" "medallion" {
  for_each           = toset(["bronze", "silver", "gold", "ops-telemetry"])
  name               = each.key
  storage_account_id = azurerm_storage_account.adls.id
}

# 4. Azure Key Vault (RBAC Authorization Mode, Zero Legacy Access Policies)
resource "azurerm_key_vault" "platform" {
  name                          = "kv-${local.name_prefix}-01"
  location                      = azurerm_resource_group.platform.location
  resource_group_name           = azurerm_resource_group.platform.name
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "standard"
  rbac_authorization_enabled    = true
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  public_network_access_enabled = !var.enable_private_endpoints
  tags                          = local.common_tags
}

resource "azurerm_monitor_diagnostic_setting" "key_vault" {
  name                       = "diag-kv-${local.name_prefix}"
  target_resource_id         = azurerm_key_vault.platform.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.monitoring.id

  enabled_log {
    category = "AuditEvent"
  }

  enabled_metric {
    category = "AllMetrics"
  }
}

# 5. Azure SQL Logical Server (Entra-Only Authentication) & Banking DWH Database
resource "azurerm_mssql_server" "dwh" {
  name                          = "sql-${local.name_prefix}-01"
  resource_group_name           = azurerm_resource_group.platform.name
  location                      = azurerm_resource_group.platform.location
  version                       = "12.0"
  minimum_tls_version           = "1.2"
  public_network_access_enabled = !var.enable_private_endpoints

  azuread_administrator {
    login_username              = var.entra_admin_login
    object_id                   = var.entra_admin_object_id
    azuread_authentication_only = true
  }

  identity {
    type = "SystemAssigned"
  }

  tags = local.common_tags
}

resource "azurerm_mssql_database" "banking_dwh" {
  name                        = "EnterpriseBankingDwh"
  server_id                   = azurerm_mssql_server.dwh.id
  collation                   = "SQL_Latin1_General_CP1_CI_AS"
  sku_name                    = var.sql_sku_name
  max_size_gb                 = var.sql_max_size_gb
  auto_pause_delay_in_minutes = startswith(var.sql_sku_name, "GP_S_") ? 60 : null
  min_capacity                = startswith(var.sql_sku_name, "GP_S_") ? 0.5 : null
  zone_redundant              = var.environment == "prod"
  tags                        = local.common_tags
}

# 6. Azure Data Factory (Git mode only in dev; ARM-managed in test/uat/prod)
resource "azurerm_data_factory" "platform" {
  name                            = "adf-${local.name_prefix}-01"
  location                        = azurerm_resource_group.platform.location
  resource_group_name             = azurerm_resource_group.platform.name
  public_network_enabled          = !var.enable_private_endpoints
  managed_virtual_network_enabled = var.environment != "dev"

  identity {
    type = "SystemAssigned"
  }

  dynamic "vsts_configuration" {
    for_each = var.adf_git_enabled ? [1] : []
    content {
      account_name    = var.adf_git_account_name
      branch_name     = "main"
      project_name    = var.adf_git_project_name
      repository_name = var.adf_git_repository_name
      root_folder     = "/adf"
      tenant_id       = data.azurerm_client_config.current.tenant_id
    }
  }

  tags = local.common_tags
}

# 7. Azure Logic Apps (Standard Workflow Service Plan + Host)
resource "azurerm_storage_account" "logicapp_host" {
  name                            = replace("${var.project_prefix}${var.environment}la01", "-", "")
  resource_group_name             = azurerm_resource_group.platform.name
  location                        = azurerm_resource_group.platform.location
  account_tier                    = "Standard"
  account_replication_type        = "LRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  tags                            = local.common_tags
}

resource "azurerm_service_plan" "logicapp" {
  name                = "asp-${local.name_prefix}-logic-01"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  os_type             = "Windows"
  sku_name            = var.logic_app_sku_name
  tags                = local.common_tags
}

resource "azurerm_logic_app_standard" "alert_dispatcher" {
  name                       = "logic-${local.name_prefix}-alerts-01"
  location                   = azurerm_resource_group.platform.location
  resource_group_name        = azurerm_resource_group.platform.name
  app_service_plan_id        = azurerm_service_plan.logicapp.id
  storage_account_name       = azurerm_storage_account.logicapp_host.name
  storage_account_access_key = azurerm_storage_account.logicapp_host.primary_access_key
  https_only                 = true
  version                    = "~4"

  identity {
    type = "SystemAssigned"
  }

  app_settings = {
    "FUNCTIONS_WORKER_RUNTIME"              = "node"
    "WEBSITE_NODE_DEFAULT_VERSION"          = "~20"
    "APPLICATIONINSIGHTS_CONNECTION_STRING" = azurerm_application_insights.platform.connection_string
    "EBDP_ENVIRONMENT"                      = var.environment
    "EBDP_KEY_VAULT_URI"                    = azurerm_key_vault.platform.vault_uri
  }

  tags = local.common_tags
}

# 8. Azure Databricks Workspace
resource "azurerm_databricks_workspace" "lakehouse" {
  name                        = "dbw-${local.name_prefix}-01"
  resource_group_name         = azurerm_resource_group.platform.name
  location                    = azurerm_resource_group.platform.location
  sku                         = var.databricks_sku
  managed_resource_group_name = "rg-${local.name_prefix}-dbw-managed"

  public_network_access_enabled         = !var.enable_private_endpoints
  network_security_group_rules_required = var.enable_private_endpoints ? "NoAzureDatabricksRules" : "AllRules"

  tags = local.common_tags
}

# 9. RBAC Assignments for Managed Identities (Least Privilege)
resource "azurerm_role_assignment" "adf_adls_contributor" {
  scope                = azurerm_storage_account.adls.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_data_factory.platform.identity[0].principal_id
}

resource "azurerm_role_assignment" "adf_kv_secrets_user" {
  scope                = azurerm_key_vault.platform.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_data_factory.platform.identity[0].principal_id
}

resource "azurerm_role_assignment" "logicapp_kv_secrets_user" {
  scope                = azurerm_key_vault.platform.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = azurerm_logic_app_standard.alert_dispatcher.identity[0].principal_id
}

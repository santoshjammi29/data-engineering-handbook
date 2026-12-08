# Enterprise Azure Data Platform Foundation (Terraform AzureRM ~> 4.0)
# Provisions: Resource Group, VNet/Subnets/NSG/Private Endpoint, ADLS Gen2, Key Vault,
#             Azure Data Factory, Azure Databricks (VNet-Injected), and Log Analytics/Monitor.

terraform {
  required_version = ">= 1.8.0"

  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }

  # Configured dynamically via: terraform init -backend-config="backend.hcl"
  backend "azurerm" {}
}

provider "azurerm" {
  subscription_id = var.subscription_id
  use_oidc        = true

  features {
    key_vault {
      purge_soft_delete_on_destroy    = false
      recover_soft_deleted_key_vaults = true
    }
    resource_group {
      prevent_deletion_if_contains_resources = true
    }
  }
}

data "azurerm_client_config" "current" {}

locals {
  name_prefix = "${var.workload_name}-${var.environment}"
  common_tags = merge(var.tags, {
    environment = var.environment
    managed_by  = "terraform"
    workload    = var.workload_name
  })
}

# 1. Resource Group
resource "azurerm_resource_group" "platform" {
  name     = "rg-${local.name_prefix}-${var.location_short}"
  location = var.location
  tags     = local.common_tags
}

# 2. Networking (VNet, Subnets, NSG, Databricks Delegations, Private Endpoint)
resource "azurerm_virtual_network" "platform" {
  name                = "vnet-${local.name_prefix}-${var.location_short}"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  address_space       = [var.vnet_cidr]
  tags                = local.common_tags
}

resource "azurerm_network_security_group" "databricks" {
  name                = "nsg-${local.name_prefix}-dbx"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  tags                = local.common_tags
}

resource "azurerm_subnet" "private_endpoints" {
  name                              = "snet-private-endpoints"
  resource_group_name               = azurerm_resource_group.platform.name
  virtual_network_name              = azurerm_virtual_network.platform.name
  address_prefixes                  = [var.private_endpoints_subnet_cidr]
  private_endpoint_network_policies = "Enabled"
}

resource "azurerm_subnet" "dbx_host" {
  name                 = "snet-dbx-host"
  resource_group_name  = azurerm_resource_group.platform.name
  virtual_network_name = azurerm_virtual_network.platform.name
  address_prefixes     = [var.dbx_host_subnet_cidr]

  delegation {
    name = "databricks-host-delegation"
    service_delegation {
      name = "Microsoft.Databricks/workspaces"
      actions = [
        "Microsoft.Network/virtualNetworks/subnets/join/action",
        "Microsoft.Network/virtualNetworks/subnets/prepareNetworkPolicies/action",
        "Microsoft.Network/virtualNetworks/subnets/unprepareNetworkPolicies/action",
      ]
    }
  }
}

resource "azurerm_subnet" "dbx_container" {
  name                 = "snet-dbx-container"
  resource_group_name  = azurerm_resource_group.platform.name
  virtual_network_name = azurerm_virtual_network.platform.name
  address_prefixes     = [var.dbx_container_subnet_cidr]

  delegation {
    name = "databricks-container-delegation"
    service_delegation {
      name = "Microsoft.Databricks/workspaces"
      actions = [
        "Microsoft.Network/virtualNetworks/subnets/join/action",
        "Microsoft.Network/virtualNetworks/subnets/prepareNetworkPolicies/action",
        "Microsoft.Network/virtualNetworks/subnets/unprepareNetworkPolicies/action",
      ]
    }
  }
}

resource "azurerm_subnet_network_security_group_association" "dbx_host" {
  subnet_id                 = azurerm_subnet.dbx_host.id
  network_security_group_id = azurerm_network_security_group.databricks.id
}

resource "azurerm_subnet_network_security_group_association" "dbx_container" {
  subnet_id                 = azurerm_subnet.dbx_container.id
  network_security_group_id = azurerm_network_security_group.databricks.id
}

# 3. Azure Monitor / Log Analytics Workspace
resource "azurerm_log_analytics_workspace" "platform" {
  name                = "law-${local.name_prefix}-${var.location_short}"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  sku                 = "PerGB2018"
  retention_in_days   = var.log_retention_days
  tags                = local.common_tags
}

# 4. Storage Account (ADLS Gen2 Hierarchical Namespace)
resource "azurerm_storage_account" "datalake" {
  name                            = replace("st${var.workload_name}${var.environment}${var.unique_suffix}", "-", "")
  resource_group_name             = azurerm_resource_group.platform.name
  location                        = azurerm_resource_group.platform.location
  account_tier                    = "Standard"
  account_replication_type        = var.environment == "prod" ? "ZRS" : "LRS"
  account_kind                    = "StorageV2"
  is_hns_enabled                  = true
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  shared_access_key_enabled       = false
  tags                            = local.common_tags

  lifecycle {
    prevent_destroy = true
  }
}

resource "azurerm_storage_data_lake_gen2_filesystem" "medallion" {
  for_each           = toset(["bronze", "silver", "gold"])
  name               = each.value
  storage_account_id = azurerm_storage_account.datalake.id
}

# 5. Azure Key Vault (RBAC + Purge Protection + Private Endpoint)
resource "azurerm_key_vault" "platform" {
  name                          = "kv-${local.name_prefix}-${var.unique_suffix}"
  location                      = azurerm_resource_group.platform.location
  resource_group_name           = azurerm_resource_group.platform.name
  tenant_id                     = data.azurerm_client_config.current.tenant_id
  sku_name                      = "standard"
  rbac_authorization_enabled    = true
  purge_protection_enabled      = true
  soft_delete_retention_days    = 90
  public_network_access_enabled = var.environment == "dev" ? true : false
  tags                          = local.common_tags

  network_acls {
    default_action = var.environment == "dev" ? "Allow" : "Deny"
    bypass         = "AzureServices"
  }
}

resource "azurerm_private_endpoint" "key_vault" {
  name                = "pe-${azurerm_key_vault.platform.name}"
  location            = azurerm_resource_group.platform.location
  resource_group_name = azurerm_resource_group.platform.name
  subnet_id           = azurerm_subnet.private_endpoints.id
  tags                = local.common_tags

  private_service_connection {
    name                           = "psc-${azurerm_key_vault.platform.name}"
    private_connection_resource_id = azurerm_key_vault.platform.id
    subresource_names              = ["vault"]
    is_manual_connection           = false
  }
}

resource "azurerm_monitor_diagnostic_setting" "key_vault" {
  name                       = "diag-kv-to-law"
  target_resource_id         = azurerm_key_vault.platform.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.platform.id

  enabled_log {
    category = "AuditEvent"
  }

  enabled_metric {
    category = "AllMetrics"
  }
}

# 6. Azure Data Factory (Managed Identity + Private Network Ready)
resource "azurerm_data_factory" "platform" {
  name                   = "adf-${local.name_prefix}-${var.location_short}"
  location               = azurerm_resource_group.platform.location
  resource_group_name    = azurerm_resource_group.platform.name
  public_network_enabled = var.environment == "dev" ? true : false
  tags                   = local.common_tags

  identity {
    type = "SystemAssigned"
  }
}

resource "azurerm_monitor_diagnostic_setting" "data_factory" {
  name                       = "diag-adf-to-law"
  target_resource_id         = azurerm_data_factory.platform.id
  log_analytics_workspace_id = azurerm_log_analytics_workspace.platform.id

  enabled_log {
    category = "PipelineRuns"
  }
  enabled_log {
    category = "TriggerRuns"
  }
  enabled_metric {
    category = "AllMetrics"
  }
}

# 7. Azure Databricks Workspace (Premium VNet-Injected)
resource "azurerm_databricks_workspace" "platform" {
  name                        = "dbw-${local.name_prefix}-${var.location_short}"
  resource_group_name         = azurerm_resource_group.platform.name
  location                    = azurerm_resource_group.platform.location
  sku                         = "premium"
  managed_resource_group_name = "rg-${local.name_prefix}-dbx-managed"
  tags                        = local.common_tags

  custom_parameters {
    no_public_ip                                         = true
    virtual_network_id                                   = azurerm_virtual_network.platform.id
    public_subnet_name                                   = azurerm_subnet.dbx_host.name
    private_subnet_name                                  = azurerm_subnet.dbx_container.name
    public_subnet_network_security_group_association_id  = azurerm_subnet_network_security_group_association.dbx_host.id
    private_subnet_network_security_group_association_id = azurerm_subnet_network_security_group_association.dbx_container.id
  }
}

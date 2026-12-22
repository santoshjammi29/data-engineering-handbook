terraform {
  required_version = ">= 1.7.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
  }
}

provider "azurerm" {
  features {
    key_vault {
      purge_soft_delete_on_destroy = false
    }
  }
}

locals {
  tags = {
    environment = var.environment
    owner       = var.owner_tag
    managed_by  = "terraform"
  }
}

resource "azurerm_resource_group" "lakehouse" {
  name     = "rg-${var.name_prefix}-lakehouse-${var.environment}"
  location = var.location
  tags     = local.tags
}

resource "azurerm_storage_account" "adls" {
  name                          = "${var.name_prefix}adls${var.environment}"
  resource_group_name           = azurerm_resource_group.lakehouse.name
  location                      = azurerm_resource_group.lakehouse.location
  account_tier                  = "Standard"
  account_replication_type      = var.environment == "prod" ? "GRS" : "LRS"
  account_kind                  = "StorageV2"
  is_hns_enabled                = true
  https_traffic_only_enabled    = true
  min_tls_version               = "TLS1_2"
  public_network_access_enabled = false
  allow_nested_items_to_be_public = false

  blob_properties {
    delete_retention_policy {
      days = 14
    }
  }

  tags = local.tags
}

resource "azurerm_key_vault" "kv" {
  name                       = "kv-${var.name_prefix}-${var.environment}"
  location                   = azurerm_resource_group.lakehouse.location
  resource_group_name        = azurerm_resource_group.lakehouse.name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  rbac_authorization_enabled = true
  soft_delete_retention_days = 90
  purge_protection_enabled   = true
  public_network_access_enabled = false
  tags                       = local.tags
}

data "azurerm_client_config" "current" {}

resource "azurerm_databricks_workspace" "dbx" {
  name                        = "dbw-${var.name_prefix}-${var.environment}"
  resource_group_name         = azurerm_resource_group.lakehouse.name
  location                    = azurerm_resource_group.lakehouse.location
  sku                         = "premium"
  managed_resource_group_name = "rg-${var.name_prefix}-dbx-managed-${var.environment}"
  tags                        = local.tags
}

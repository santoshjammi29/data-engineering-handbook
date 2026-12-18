environment              = "prod"
location                 = "uksouth"
project_prefix           = "ebdp"
cost_center              = "CC-FIN-DATA-PROD"
entra_admin_login        = "grp-ebdp-sql-admins-prod"
entra_admin_object_id    = "00000000-0000-0000-0000-000000000004"
storage_replication_type = "GRS"
sql_sku_name             = "BC_Gen5_4"
sql_max_size_gb          = 500
logic_app_sku_name       = "WS2"
databricks_sku           = "premium"
enable_private_endpoints = true
log_retention_days       = 365
adf_git_enabled          = false

tags = {
  Owner       = "PlatformEngineering-ProdOps"
  Tier        = "Production"
  Criticality = "Tier-1"
}

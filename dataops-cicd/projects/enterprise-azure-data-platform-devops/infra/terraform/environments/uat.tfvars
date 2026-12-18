environment              = "uat"
location                 = "uksouth"
project_prefix           = "ebdp"
cost_center              = "CC-FIN-DATA-UAT"
entra_admin_login        = "grp-ebdp-sql-admins-uat"
entra_admin_object_id    = "00000000-0000-0000-0000-000000000003"
storage_replication_type = "ZRS"
sql_sku_name             = "GP_Gen5_4"
sql_max_size_gb          = 250
logic_app_sku_name       = "WS1"
databricks_sku           = "premium"
enable_private_endpoints = true
log_retention_days       = 90
adf_git_enabled          = false

tags = {
  Owner = "PlatformEngineering-UAT"
  Tier  = "PreProduction"
}

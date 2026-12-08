environment              = "dev"
location                 = "uksouth"
project_prefix           = "ebdp"
cost_center              = "CC-FIN-DATA-DEV"
entra_admin_login        = "grp-ebdp-sql-admins-dev"
entra_admin_object_id    = "00000000-0000-0000-0000-000000000001"
storage_replication_type = "LRS"
sql_sku_name             = "GP_S_Gen5_2"
sql_max_size_gb          = 32
logic_app_sku_name       = "WS1"
databricks_sku           = "standard"
enable_private_endpoints = false
log_retention_days       = 30
adf_git_enabled          = true

tags = {
  Owner = "PlatformEngineering-Dev"
  Tier  = "Sandbox"
}

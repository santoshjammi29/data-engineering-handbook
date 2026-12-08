environment              = "sit"
location                 = "uksouth"
project_prefix           = "ebdp"
cost_center              = "CC-FIN-DATA-SIT"
entra_admin_login        = "grp-ebdp-sql-admins-sit"
entra_admin_object_id    = "00000000-0000-0000-0000-000000000005"
storage_replication_type = "LRS"
sql_sku_name             = "GP_S_Gen5_2"
sql_max_size_gb          = 64
logic_app_sku_name       = "WS1"
databricks_sku           = "premium"
enable_private_endpoints = true
log_retention_days       = 60
adf_git_enabled          = false

tags = {
  Owner = "PlatformEngineering-SIT"
  Tier  = "SystemIntegration"
}

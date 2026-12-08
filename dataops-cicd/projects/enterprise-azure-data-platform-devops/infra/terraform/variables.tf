variable "environment" {
  description = "Deployment environment identifier (dev, test, sit, uat, prod)."
  type        = string

  validation {
    condition     = contains(["dev", "test", "sit", "uat", "prod"], var.environment)
    error_message = "environment must be one of: dev, test, sit, uat, prod."
  }
}

variable "location" {
  description = "Primary Azure region for platform resources."
  type        = string
  default     = "uksouth"
}

variable "project_prefix" {
  description = "Short anonymized prefix for resource naming (Enterprise Banking Data Platform)."
  type        = string
  default     = "ebdp"
}

variable "cost_center" {
  description = "FinOps cost center allocation tag."
  type        = string
  default     = "CC-FIN-DATA-001"
}

variable "data_classification" {
  description = "Governance classification tag."
  type        = string
  default     = "Confidential-Simulated"
}

variable "entra_admin_login" {
  description = "Microsoft Entra ID group or UPN assigned as Azure SQL logical server admin."
  type        = string
  default     = "grp-ebdp-sql-admins"
}

variable "entra_admin_object_id" {
  description = "Microsoft Entra ID object ID for Azure SQL Entra administrator."
  type        = string
  default     = "00000000-0000-0000-0000-000000000000"
}

variable "storage_replication_type" {
  description = "Storage account replication type (LRS for non-prod, ZRS/GRS for prod)."
  type        = string
  default     = "LRS"
}

variable "sql_sku_name" {
  description = "Azure SQL Database SKU name."
  type        = string
  default     = "GP_S_Gen5_2"
}

variable "sql_max_size_gb" {
  description = "Azure SQL Database maximum size in GB."
  type        = number
  default     = 32
}

variable "logic_app_sku_name" {
  description = "App Service Plan SKU for Logic Apps Standard."
  type        = string
  default     = "WS1"
}

variable "databricks_sku" {
  description = "Azure Databricks workspace pricing tier (standard or premium)."
  type        = string
  default     = "premium"
}

variable "enable_private_endpoints" {
  description = "Enable private network isolation controls (recommended for uat/prod)."
  type        = bool
  default     = false
}

variable "log_retention_days" {
  description = "Log Analytics workspace retention in days."
  type        = number
  default     = 30
}

variable "adf_git_enabled" {
  description = "Enable Azure DevOps Git integration on ADF (true only in dev)."
  type        = bool
  default     = false
}

variable "adf_git_account_name" {
  description = "Azure DevOps organization name for ADF Git mode."
  type        = string
  default     = "finbank-dataops-org"
}

variable "adf_git_project_name" {
  description = "Azure DevOps project name for ADF Git mode."
  type        = string
  default     = "EnterpriseBankingDataPlatform"
}

variable "adf_git_repository_name" {
  description = "Azure Repos repository name for ADF Git mode."
  type        = string
  default     = "ebdp-adf-pipelines"
}

variable "tags" {
  description = "Additional resource tags merged onto every resource."
  type        = map(string)
  default     = {}
}

variable "subscription_id" {
  description = "Target Azure Subscription ID (passed dynamically by OIDC pipeline or tfvars)."
  type        = string
}

variable "workload_name" {
  description = "Short alphanumeric workload prefix (used in Storage Account & resource names)."
  type        = string
  default     = "entdata"

  validation {
    condition     = can(regex("^[a-z0-9]{3,10}$", var.workload_name))
    error_message = "workload_name must be 3-10 lowercase alphanumeric characters."
  }
}

variable "environment" {
  description = "Deployment lifecycle environment."
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "test", "uat", "prod"], var.environment)
    error_message = "environment must be one of: dev, test, uat, prod."
  }
}

variable "location" {
  description = "Primary Azure region."
  type        = string
  default     = "eastus2"
}

variable "location_short" {
  description = "Short region suffix for naming conventions."
  type        = string
  default     = "eus2"
}

variable "unique_suffix" {
  description = "Short globally unique suffix for Storage Account and Key Vault names."
  type        = string
  default     = "001"
}

variable "vnet_cidr" {
  description = "Virtual network CIDR block."
  type        = string
  default     = "10.40.0.0/20"
}

variable "private_endpoints_subnet_cidr" {
  description = "Subnet CIDR for Private Endpoints."
  type        = string
  default     = "10.40.1.0/24"
}

variable "dbx_host_subnet_cidr" {
  description = "Delegated Databricks host subnet CIDR."
  type        = string
  default     = "10.40.4.0/22"
}

variable "dbx_container_subnet_cidr" {
  description = "Delegated Databricks container subnet CIDR."
  type        = string
  default     = "10.40.8.0/22"
}

variable "log_retention_days" {
  description = "Log Analytics workspace retention window in days."
  type        = number
  default     = 30
}

variable "tags" {
  description = "Additional enterprise governance tags."
  type        = map(string)
  default = {
    cost_center = "data-platform-core"
    owner       = "platform-engineering"
  }
}

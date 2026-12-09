variable "project_name" {
  type        = string
  default     = "bdeip"
  description = "Short alphanumeric prefix for banking platform Azure resources."
}

variable "environment" {
  type        = string
  default     = "dev"
  description = "Deployment environment (dev, staging, prod)."

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "environment must be one of: dev, staging, prod."
  }
}

variable "location" {
  type        = string
  default     = "uksouth"
  description = "Azure region (UK South for UK banking data residency)."
}

variable "vnet_cidr" {
  type        = string
  default     = "10.40.0.0/16"
  description = "Virtual network CIDR block."
}

variable "pe_subnet_cidr" {
  type        = string
  default     = "10.40.1.0/24"
  description = "Dedicated subnet CIDR for Azure Private Endpoints."
}

variable "tags" {
  type = map(string)
  default = {
    project     = "python-fullstack-engineering"
    cost_center = "data-platform"
    managed_by  = "terraform"
  }
  description = "Mandatory FinOps and governance tags."
}

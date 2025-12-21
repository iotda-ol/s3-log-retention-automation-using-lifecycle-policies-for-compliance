variable "provider" {
  description = "Cloud provider: aws, gcp, or azure"
  type        = string
  validation {
    condition     = contains(["aws", "gcp", "azure"], var.provider)
    error_message = "Provider must be aws, gcp, or azure."
  }
}

variable "bucket_name" {
  description = "Name of the storage bucket/container"
  type        = string
}

variable "region" {
  description = "Cloud region/location"
  type        = string
  default     = "us-east-1"
}

variable "retention_days" {
  description = "Total retention period in days before deletion"
  type        = number
  default     = 365
}

variable "enable_versioning" {
  description = "Enable object versioning"
  type        = bool
  default     = true
}

variable "transition_tiers" {
  description = "List of storage class transitions"
  type = list(object({
    days          = number
    storage_class = string
  }))
  default = [
    {
      days          = 30
      storage_class = "STANDARD_IA"  # AWS / Nearline (GCP) / Cool (Azure)
    },
    {
      days          = 90
      storage_class = "GLACIER_IR"  # AWS / Coldline (GCP) / Archive (Azure)
    }
  ]
}

variable "tags" {
  description = "Resource tags/labels"
  type        = map(string)
  default     = {}
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
}

# Azure-specific variables
variable "azure_resource_group_name" {
  description = "Azure resource group name (required for Azure)"
  type        = string
  default     = ""
}

# GCP-specific variables
variable "gcp_project_id" {
  description = "GCP project ID (required for GCP)"
  type        = string
  default     = ""
}

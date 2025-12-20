variable "bucket_id" {
  description = "ID of the S3 bucket to apply lifecycle policy"
  type        = string
}

variable "log_prefix" {
  description = "Prefix for log objects (empty for all objects)"
  type        = string
  default     = ""
}

variable "retention_days" {
  description = "Number of days to retain logs before deletion"
  type        = number
  default     = 365

  validation {
    condition     = var.retention_days > 0
    error_message = "Retention days must be greater than 0."
  }
}

variable "transition_to_glacier_days" {
  description = "Days after which to transition to Glacier (0 to disable)"
  type        = number
  default     = 90

  validation {
    condition     = var.transition_to_glacier_days >= 0
    error_message = "Transition to Glacier days must be 0 or greater."
  }
}

variable "transition_to_deep_archive_days" {
  description = "Days after which to transition to Deep Archive (0 to disable)"
  type        = number
  default     = 0

  validation {
    condition     = var.transition_to_deep_archive_days >= 0
    error_message = "Transition to Deep Archive days must be 0 or greater."
  }
}

variable "transition_to_intelligent_tiering_days" {
  description = "Days after which to transition to Intelligent-Tiering (0 to disable)"
  type        = number
  default     = 0

  validation {
    condition     = var.transition_to_intelligent_tiering_days >= 0
    error_message = "Transition to Intelligent-Tiering days must be 0 or greater."
  }
}

variable "noncurrent_version_retention_days" {
  description = "Days to retain non-current versions (0 to keep indefinitely)"
  type        = number
  default     = 30
}

variable "abort_incomplete_multipart_upload_days" {
  description = "Days after which to abort incomplete multipart uploads"
  type        = number
  default     = 7
}

variable "additional_lifecycle_rules" {
  description = "Additional lifecycle rules for different log types"
  type = list(object({
    id              = string
    status          = string
    prefix          = string
    expiration_days = number
    transitions = optional(list(object({
      days          = number
      storage_class = string
    })), [])
  }))
  default = []
}

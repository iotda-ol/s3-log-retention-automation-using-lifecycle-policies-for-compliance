# Core Variables
variable "aws_region" {
  description = "AWS region for resources"
  type        = string
  default     = "us-east-1"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string

  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be one of: dev, staging, prod."
  }
}

variable "bucket_name" {
  description = "Name of the S3 bucket for log retention"
  type        = string
}

variable "tags" {
  description = "Additional tags for all resources"
  type        = map(string)
  default     = {}
}

# S3 Bucket Variables
variable "enable_versioning" {
  description = "Enable bucket versioning"
  type        = bool
  default     = true
}

variable "kms_key_id" {
  description = "KMS key ID for encryption (empty for SSE-S3)"
  type        = string
  default     = ""
}

variable "enable_object_lock" {
  description = "Enable S3 Object Lock for compliance"
  type        = bool
  default     = false
}

variable "object_lock_mode" {
  description = "Object Lock mode (GOVERNANCE or COMPLIANCE)"
  type        = string
  default     = "GOVERNANCE"
}

variable "object_lock_retention_days" {
  description = "Default retention period for Object Lock"
  type        = number
  default     = 365
}

# Lifecycle Policy Variables
variable "log_prefix" {
  description = "Prefix for log objects"
  type        = string
  default     = ""
}

variable "retention_days" {
  description = "Number of days to retain logs"
  type        = number
  default     = 365
}

variable "transition_to_glacier_days" {
  description = "Days before transitioning to Glacier (0 to disable)"
  type        = number
  default     = 90
}

variable "transition_to_deep_archive_days" {
  description = "Days before transitioning to Deep Archive (0 to disable)"
  type        = number
  default     = 0
}

variable "transition_to_intelligent_tiering_days" {
  description = "Days before transitioning to Intelligent-Tiering (0 to disable)"
  type        = number
  default     = 0
}

variable "noncurrent_version_retention_days" {
  description = "Days to retain non-current versions"
  type        = number
  default     = 30
}

variable "abort_incomplete_multipart_upload_days" {
  description = "Days to abort incomplete multipart uploads"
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

# IAM Variables
variable "create_log_writer_role" {
  description = "Create IAM role for log writers"
  type        = bool
  default     = true
}

variable "log_writer_service_principals" {
  description = "Service principals for log writer role"
  type        = list(string)
  default     = ["ec2.amazonaws.com"]
}

variable "log_writer_iam_arns" {
  description = "IAM ARNs that can assume log writer role"
  type        = list(string)
  default     = []
}

variable "create_log_reader_role" {
  description = "Create IAM role for log readers"
  type        = bool
  default     = true
}

variable "log_reader_iam_arns" {
  description = "IAM ARNs that can assume log reader role"
  type        = list(string)
  default     = []
}

variable "additional_bucket_policy_statements" {
  description = "Additional bucket policy statements"
  type = list(object({
    sid       = string
    effect    = string
    actions   = list(string)
    resources = list(string)
    principals = object({
      type        = string
      identifiers = list(string)
    })
    conditions = optional(list(object({
      test     = string
      variable = string
      values   = list(string)
    })), [])
  }))
  default = []
}

# Logging Variables
variable "enable_access_logging" {
  description = "Enable S3 access logging"
  type        = bool
  default     = true
}

variable "access_log_prefix" {
  description = "Prefix for access logs"
  type        = string
  default     = "access-logs/"
}

variable "access_log_retention_days" {
  description = "Days to retain access logs"
  type        = number
  default     = 90
}

variable "enable_cloudwatch_logging" {
  description = "Enable CloudWatch logging"
  type        = bool
  default     = true
}

variable "cloudwatch_log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

# Monitoring Variables
variable "enable_monitoring" {
  description = "Enable monitoring (CloudWatch alarms and dashboard)"
  type        = bool
  default     = true
}

variable "create_sns_topic" {
  description = "Create SNS topic for alarms"
  type        = bool
  default     = true
}

variable "alarm_email_endpoints" {
  description = "Email addresses for alarm notifications"
  type        = list(string)
  default     = []
}

variable "alarm_actions" {
  description = "Alarm action ARNs"
  type        = list(string)
  default     = []
}

variable "enable_bucket_size_alarm" {
  description = "Enable bucket size alarm"
  type        = bool
  default     = true
}

variable "bucket_size_threshold_bytes" {
  description = "Bucket size threshold in bytes"
  type        = number
  default     = 107374182400 # 100 GB
}

variable "enable_object_count_alarm" {
  description = "Enable object count alarm"
  type        = bool
  default     = true
}

variable "object_count_threshold" {
  description = "Object count threshold"
  type        = number
  default     = 1000000
}

variable "create_cloudwatch_dashboard" {
  description = "Create CloudWatch dashboard"
  type        = bool
  default     = true
}

variable "enable_s3_notifications" {
  description = "Enable S3 event notifications"
  type        = bool
  default     = false
}

variable "notification_topic_arn" {
  description = "SNS topic ARN for notifications"
  type        = string
  default     = ""
}

variable "notification_events" {
  description = "S3 notification events"
  type = list(object({
    events        = list(string)
    filter_prefix = optional(string, "")
    filter_suffix = optional(string, "")
  }))
  default = []
}

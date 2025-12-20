variable "environment" {
  description = "Environment name"
  type        = string
}

variable "bucket_name" {
  description = "Name of the S3 bucket to monitor"
  type        = string
}

variable "bucket_id" {
  description = "ID of the S3 bucket"
  type        = string
}

variable "aws_region" {
  description = "AWS region"
  type        = string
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
  description = "List of alarm action ARNs (if not using created SNS topic)"
  type        = list(string)
  default     = []
}

variable "enable_bucket_size_alarm" {
  description = "Enable CloudWatch alarm for bucket size"
  type        = bool
  default     = true
}

variable "bucket_size_threshold_bytes" {
  description = "Bucket size threshold in bytes for alarm"
  type        = number
  default     = 107374182400 # 100 GB
}

variable "enable_object_count_alarm" {
  description = "Enable CloudWatch alarm for object count"
  type        = bool
  default     = true
}

variable "object_count_threshold" {
  description = "Object count threshold for alarm"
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
  description = "SNS topic ARN for notifications (if not creating one)"
  type        = string
  default     = ""
}

variable "notification_events" {
  description = "S3 notification events configuration"
  type = list(object({
    events        = list(string)
    filter_prefix = optional(string, "")
    filter_suffix = optional(string, "")
  }))
  default = []
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}

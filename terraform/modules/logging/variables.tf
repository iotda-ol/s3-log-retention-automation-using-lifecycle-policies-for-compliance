variable "bucket_name" {
  description = "Name of the primary S3 bucket"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "create_access_log_bucket" {
  description = "Whether to create a separate bucket for access logs"
  type        = bool
  default     = true
}

variable "access_log_retention_days" {
  description = "Number of days to retain access logs"
  type        = number
  default     = 90
}

variable "enable_cloudwatch_logging" {
  description = "Enable CloudWatch logging for S3 events"
  type        = bool
  default     = true
}

variable "cloudwatch_log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 30
}

variable "tags" {
  description = "Additional tags"
  type        = map(string)
  default     = {}
}

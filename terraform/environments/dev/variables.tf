# Development Environment Variables

variable "aws_region" {
  type = string
}

variable "environment" {
  type = string
}

variable "bucket_name" {
  type = string
}

variable "enable_versioning" {
  type = bool
}

variable "kms_key_id" {
  type = string
}

variable "retention_days" {
  type = number
}

variable "transition_to_glacier_days" {
  type = number
}

variable "log_prefix" {
  type = string
}

variable "create_log_writer_role" {
  type = bool
}

variable "create_log_reader_role" {
  type = bool
}

variable "log_writer_service_principals" {
  type = list(string)
}

variable "enable_access_logging" {
  type = bool
}

variable "enable_cloudwatch_logging" {
  type = bool
}

variable "cloudwatch_log_retention_days" {
  type = number
}

variable "enable_monitoring" {
  type = bool
}

variable "create_sns_topic" {
  type = bool
}

variable "alarm_email_endpoints" {
  type = list(string)
}

variable "enable_bucket_size_alarm" {
  type = bool
}

variable "bucket_size_threshold_bytes" {
  type = number
}

variable "enable_object_count_alarm" {
  type = bool
}

variable "object_count_threshold" {
  type = number
}

variable "create_cloudwatch_dashboard" {
  type = bool
}

variable "tags" {
  type = map(string)
}

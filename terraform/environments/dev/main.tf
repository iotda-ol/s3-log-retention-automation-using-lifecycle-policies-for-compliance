# Development Environment - Main Configuration

terraform {
  required_version = ">= 1.0"
}

module "log_retention" {
  source = "../../"

  # Pass all variables from terraform.tfvars
  aws_region  = var.aws_region
  environment = var.environment
  bucket_name = var.bucket_name

  # Bucket settings
  enable_versioning = var.enable_versioning
  kms_key_id        = var.kms_key_id

  # Lifecycle policy
  retention_days             = var.retention_days
  transition_to_glacier_days = var.transition_to_glacier_days
  log_prefix                 = var.log_prefix

  # IAM
  create_log_writer_role        = var.create_log_writer_role
  create_log_reader_role        = var.create_log_reader_role
  log_writer_service_principals = var.log_writer_service_principals

  # Logging
  enable_access_logging         = var.enable_access_logging
  enable_cloudwatch_logging     = var.enable_cloudwatch_logging
  cloudwatch_log_retention_days = var.cloudwatch_log_retention_days

  # Monitoring
  enable_monitoring           = var.enable_monitoring
  create_sns_topic            = var.create_sns_topic
  alarm_email_endpoints       = var.alarm_email_endpoints
  enable_bucket_size_alarm    = var.enable_bucket_size_alarm
  bucket_size_threshold_bytes = var.bucket_size_threshold_bytes
  enable_object_count_alarm   = var.enable_object_count_alarm
  object_count_threshold      = var.object_count_threshold
  create_cloudwatch_dashboard = var.create_cloudwatch_dashboard

  tags = var.tags
}

# Root Terraform Configuration
# S3 Log Retention Automation Main Module

terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Backend configuration (uncomment and configure for remote state)
  # backend "s3" {
  #   bucket         = "your-terraform-state-bucket"
  #   key            = "log-retention/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "terraform-state-locks"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "S3 Log Retention Automation"
      ManagedBy   = "Terraform"
      Environment = var.environment
    }
  }
}

# S3 Bucket Module
module "s3_bucket" {
  source = "./modules/s3_bucket"

  bucket_name          = var.bucket_name
  environment          = var.environment
  enable_versioning    = var.enable_versioning
  kms_key_id           = var.kms_key_id
  enable_access_logging = var.enable_access_logging
  access_log_bucket    = var.enable_access_logging ? module.logging[0].access_log_bucket_id : ""
  access_log_prefix    = var.access_log_prefix
  enable_object_lock   = var.enable_object_lock
  object_lock_mode     = var.object_lock_mode
  object_lock_retention_days = var.object_lock_retention_days

  tags = var.tags
}

# Lifecycle Policy Module
module "lifecycle_policy" {
  source = "./modules/lifecycle_policy"

  bucket_id                            = module.s3_bucket.bucket_id
  log_prefix                           = var.log_prefix
  retention_days                       = var.retention_days
  transition_to_glacier_days           = var.transition_to_glacier_days
  transition_to_deep_archive_days      = var.transition_to_deep_archive_days
  transition_to_intelligent_tiering_days = var.transition_to_intelligent_tiering_days
  noncurrent_version_retention_days    = var.noncurrent_version_retention_days
  abort_incomplete_multipart_upload_days = var.abort_incomplete_multipart_upload_days
  additional_lifecycle_rules           = var.additional_lifecycle_rules

  depends_on = [module.s3_bucket]
}

# IAM Module
module "iam" {
  source = "./modules/iam"

  environment                        = var.environment
  bucket_name                        = var.bucket_name
  bucket_id                          = module.s3_bucket.bucket_id
  bucket_arn                         = module.s3_bucket.bucket_arn
  kms_key_id                         = var.kms_key_id
  create_log_writer_role             = var.create_log_writer_role
  log_writer_service_principals      = var.log_writer_service_principals
  log_writer_iam_arns                = var.log_writer_iam_arns
  create_log_reader_role             = var.create_log_reader_role
  log_reader_iam_arns                = var.log_reader_iam_arns
  additional_bucket_policy_statements = var.additional_bucket_policy_statements

  tags = var.tags

  depends_on = [module.s3_bucket]
}

# Logging Module
module "logging" {
  count  = var.enable_access_logging || var.enable_cloudwatch_logging ? 1 : 0
  source = "./modules/logging"

  bucket_name                   = var.bucket_name
  environment                   = var.environment
  create_access_log_bucket      = var.enable_access_logging
  access_log_retention_days     = var.access_log_retention_days
  enable_cloudwatch_logging     = var.enable_cloudwatch_logging
  cloudwatch_log_retention_days = var.cloudwatch_log_retention_days

  tags = var.tags
}

# Monitoring Module
module "monitoring" {
  count  = var.enable_monitoring ? 1 : 0
  source = "./modules/monitoring"

  environment                 = var.environment
  bucket_name                 = var.bucket_name
  bucket_id                   = module.s3_bucket.bucket_id
  aws_region                  = var.aws_region
  create_sns_topic            = var.create_sns_topic
  alarm_email_endpoints       = var.alarm_email_endpoints
  alarm_actions               = var.alarm_actions
  enable_bucket_size_alarm    = var.enable_bucket_size_alarm
  bucket_size_threshold_bytes = var.bucket_size_threshold_bytes
  enable_object_count_alarm   = var.enable_object_count_alarm
  object_count_threshold      = var.object_count_threshold
  create_cloudwatch_dashboard = var.create_cloudwatch_dashboard
  enable_s3_notifications     = var.enable_s3_notifications
  notification_topic_arn      = var.notification_topic_arn
  notification_events         = var.notification_events

  tags = var.tags

  depends_on = [module.s3_bucket]
}

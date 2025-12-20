# Development Environment Configuration
# This is an example configuration file for the dev environment

# Core Settings
environment = "dev"
aws_region  = "us-east-1"
bucket_name = "my-app-logs-dev"

# Bucket Settings
enable_versioning = true
kms_key_id        = "" # Empty for SSE-S3, or provide KMS key ID

# Lifecycle Policy Settings
retention_days              = 90  # Shorter retention for dev
transition_to_glacier_days  = 30  # Transition to Glacier after 30 days
log_prefix                  = ""  # Apply to all objects

# IAM Settings
create_log_writer_role        = true
create_log_reader_role        = true
log_writer_service_principals = ["ec2.amazonaws.com"]

# Logging Settings
enable_access_logging         = true
enable_cloudwatch_logging     = true
cloudwatch_log_retention_days = 7  # Shorter retention for dev

# Monitoring Settings
enable_monitoring           = true
create_sns_topic            = true
alarm_email_endpoints       = [] # Add your email: ["your-email@example.com"]
enable_bucket_size_alarm    = true
bucket_size_threshold_bytes = 10737418240 # 10 GB for dev
enable_object_count_alarm   = true
object_count_threshold      = 100000
create_cloudwatch_dashboard = true

# Tags
tags = {
  CostCenter = "Engineering"
  Owner      = "DevOps Team"
}

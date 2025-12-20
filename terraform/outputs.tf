# S3 Bucket Outputs
output "bucket_id" {
  description = "The ID of the S3 bucket"
  value       = module.s3_bucket.bucket_id
}

output "bucket_arn" {
  description = "The ARN of the S3 bucket"
  value       = module.s3_bucket.bucket_arn
}

output "bucket_domain_name" {
  description = "The domain name of the S3 bucket"
  value       = module.s3_bucket.bucket_domain_name
}

# IAM Outputs
output "log_writer_role_arn" {
  description = "ARN of the log writer IAM role"
  value       = module.iam.log_writer_role_arn
}

output "log_reader_role_arn" {
  description = "ARN of the log reader IAM role"
  value       = module.iam.log_reader_role_arn
}

# Logging Outputs
output "access_log_bucket_id" {
  description = "ID of the access log bucket"
  value       = var.enable_access_logging ? module.logging[0].access_log_bucket_id : null
}

output "cloudwatch_log_group_name" {
  description = "Name of the CloudWatch log group"
  value       = var.enable_cloudwatch_logging ? module.logging[0].cloudwatch_log_group_name : null
}

# Monitoring Outputs
output "sns_topic_arn" {
  description = "ARN of the SNS topic for alarms"
  value       = var.enable_monitoring ? module.monitoring[0].sns_topic_arn : null
}

output "dashboard_name" {
  description = "Name of the CloudWatch dashboard"
  value       = var.enable_monitoring && var.create_cloudwatch_dashboard ? module.monitoring[0].dashboard_name : null
}

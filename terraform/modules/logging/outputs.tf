output "access_log_bucket_id" {
  description = "ID of the access log bucket"
  value       = var.create_access_log_bucket ? aws_s3_bucket.access_log_bucket[0].id : null
}

output "access_log_bucket_arn" {
  description = "ARN of the access log bucket"
  value       = var.create_access_log_bucket ? aws_s3_bucket.access_log_bucket[0].arn : null
}

output "cloudwatch_log_group_name" {
  description = "Name of the CloudWatch log group"
  value       = var.enable_cloudwatch_logging ? aws_cloudwatch_log_group.s3_events[0].name : null
}

output "cloudwatch_log_group_arn" {
  description = "ARN of the CloudWatch log group"
  value       = var.enable_cloudwatch_logging ? aws_cloudwatch_log_group.s3_events[0].arn : null
}

# Development Environment Outputs

output "bucket_id" {
  value = module.log_retention.bucket_id
}

output "bucket_arn" {
  value = module.log_retention.bucket_arn
}

output "log_writer_role_arn" {
  value = module.log_retention.log_writer_role_arn
}

output "log_reader_role_arn" {
  value = module.log_retention.log_reader_role_arn
}

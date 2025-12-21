output "bucket_name" {
  description = "Name of the created bucket/container"
  value = var.provider == "aws" ? (
    length(aws_s3_bucket.this) > 0 ? aws_s3_bucket.this[0].id : ""
  ) : var.provider == "gcp" ? (
    length(google_storage_bucket.this) > 0 ? google_storage_bucket.this[0].name : ""
  ) : (
    length(azurerm_storage_container.this) > 0 ? azurerm_storage_container.this[0].name : ""
  )
}

output "bucket_arn" {
  description = "ARN/ID of the bucket (AWS/GCP/Azure)"
  value = var.provider == "aws" ? (
    length(aws_s3_bucket.this) > 0 ? aws_s3_bucket.this[0].arn : ""
  ) : var.provider == "gcp" ? (
    length(google_storage_bucket.this) > 0 ? google_storage_bucket.this[0].url : ""
  ) : (
    length(azurerm_storage_account.this) > 0 ? azurerm_storage_account.this[0].id : ""
  )
}

output "provider" {
  description = "Cloud provider used"
  value       = var.provider
}

output "region" {
  description = "Region/location of the bucket"
  value       = var.region
}

output "retention_days" {
  description = "Configured retention period in days"
  value       = var.retention_days
}

output "versioning_enabled" {
  description = "Whether versioning is enabled"
  value       = var.enable_versioning
}

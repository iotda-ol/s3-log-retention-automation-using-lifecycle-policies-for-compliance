# Lifecycle Policy Module
# Manages S3 lifecycle policies for automated log retention

resource "aws_s3_bucket_lifecycle_configuration" "log_lifecycle" {
  bucket = var.bucket_id

  # Rule for standard logs with transition and expiration
  rule {
    id     = "log-retention-policy"
    status = "Enabled"

    # Apply to all objects or specific prefix
    filter {
      prefix = var.log_prefix
    }

    # Transition to Glacier after specified days
    dynamic "transition" {
      for_each = var.transition_to_glacier_days > 0 ? [1] : []
      content {
        days          = var.transition_to_glacier_days
        storage_class = "GLACIER"
      }
    }

    # Transition to Deep Archive after specified days
    dynamic "transition" {
      for_each = var.transition_to_deep_archive_days > 0 ? [1] : []
      content {
        days          = var.transition_to_deep_archive_days
        storage_class = "DEEP_ARCHIVE"
      }
    }

    # Transition to Intelligent-Tiering
    dynamic "transition" {
      for_each = var.transition_to_intelligent_tiering_days > 0 ? [1] : []
      content {
        days          = var.transition_to_intelligent_tiering_days
        storage_class = "INTELLIGENT_TIERING"
      }
    }

    # Expire (delete) objects after retention period
    expiration {
      days = var.retention_days
    }

    # Expire non-current versions (if versioning enabled)
    dynamic "noncurrent_version_expiration" {
      for_each = var.noncurrent_version_retention_days > 0 ? [1] : []
      content {
        noncurrent_days = var.noncurrent_version_retention_days
      }
    }

    # Abort incomplete multipart uploads
    abort_incomplete_multipart_upload {
      days_after_initiation = var.abort_incomplete_multipart_upload_days
    }
  }

  # Additional rules for different log types
  dynamic "rule" {
    for_each = var.additional_lifecycle_rules
    content {
      id     = rule.value.id
      status = rule.value.status

      filter {
        prefix = rule.value.prefix
      }

      dynamic "transition" {
        for_each = lookup(rule.value, "transitions", [])
        content {
          days          = transition.value.days
          storage_class = transition.value.storage_class
        }
      }

      expiration {
        days = rule.value.expiration_days
      }
    }
  }
}

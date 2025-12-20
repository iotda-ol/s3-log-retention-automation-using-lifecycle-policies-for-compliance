# S3 Bucket Module
# Creates and configures an S3 bucket for log retention

resource "aws_s3_bucket" "log_bucket" {
  bucket = var.bucket_name

  tags = merge(
    var.tags,
    {
      Name        = var.bucket_name
      Purpose     = "Log Retention"
      ManagedBy   = "Terraform"
      Environment = var.environment
    }
  )
}

# Enable versioning for data protection
resource "aws_s3_bucket_versioning" "log_bucket_versioning" {
  bucket = aws_s3_bucket.log_bucket.id

  versioning_configuration {
    status = var.enable_versioning ? "Enabled" : "Disabled"
  }
}

# Configure server-side encryption
resource "aws_s3_bucket_server_side_encryption_configuration" "log_bucket_encryption" {
  bucket = aws_s3_bucket.log_bucket.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = var.kms_key_id != "" ? "aws:kms" : "AES256"
      kms_master_key_id = var.kms_key_id != "" ? var.kms_key_id : null
    }
    bucket_key_enabled = var.kms_key_id != "" ? true : false
  }
}

# Block all public access
resource "aws_s3_bucket_public_access_block" "log_bucket_public_access_block" {
  bucket = aws_s3_bucket.log_bucket.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Configure access logging if enabled
resource "aws_s3_bucket_logging" "log_bucket_logging" {
  count = var.enable_access_logging ? 1 : 0

  bucket = aws_s3_bucket.log_bucket.id

  target_bucket = var.access_log_bucket
  target_prefix = var.access_log_prefix
}

# Enable object lock for compliance (if required)
resource "aws_s3_bucket_object_lock_configuration" "log_bucket_object_lock" {
  count = var.enable_object_lock ? 1 : 0

  bucket = aws_s3_bucket.log_bucket.id

  rule {
    default_retention {
      mode = var.object_lock_mode
      days = var.object_lock_retention_days
    }
  }
}

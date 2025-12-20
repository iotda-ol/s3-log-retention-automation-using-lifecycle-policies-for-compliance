# Logging Module
# Configures S3 access logging and CloudWatch integration

# S3 bucket for storing access logs
resource "aws_s3_bucket" "access_log_bucket" {
  count = var.create_access_log_bucket ? 1 : 0

  bucket = "${var.bucket_name}-access-logs"

  tags = merge(
    var.tags,
    {
      Name        = "${var.bucket_name}-access-logs"
      Purpose     = "Access Logging"
      Environment = var.environment
    }
  )
}

# Block public access on access log bucket
resource "aws_s3_bucket_public_access_block" "access_log_bucket_public_access" {
  count = var.create_access_log_bucket ? 1 : 0

  bucket = aws_s3_bucket.access_log_bucket[0].id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Lifecycle policy for access logs
resource "aws_s3_bucket_lifecycle_configuration" "access_log_lifecycle" {
  count = var.create_access_log_bucket ? 1 : 0

  bucket = aws_s3_bucket.access_log_bucket[0].id

  rule {
    id     = "delete-old-access-logs"
    status = "Enabled"

    expiration {
      days = var.access_log_retention_days
    }
  }
}

# CloudWatch Log Group for S3 events
resource "aws_cloudwatch_log_group" "s3_events" {
  count = var.enable_cloudwatch_logging ? 1 : 0

  name              = "/aws/s3/${var.bucket_name}"
  retention_in_days = var.cloudwatch_log_retention_days

  tags = merge(
    var.tags,
    {
      Name        = "S3 Events - ${var.bucket_name}"
      Environment = var.environment
    }
  )
}

# Monitoring Module
# CloudWatch alarms and metrics for S3 log bucket

# SNS topic for alarms
resource "aws_sns_topic" "s3_alarms" {
  count = var.create_sns_topic ? 1 : 0

  name = "${var.environment}-${var.bucket_name}-alarms"

  tags = merge(
    var.tags,
    {
      Name        = "S3 Alarms - ${var.bucket_name}"
      Environment = var.environment
    }
  )
}

# SNS topic subscription
resource "aws_sns_topic_subscription" "alarm_email" {
  count = var.create_sns_topic && length(var.alarm_email_endpoints) > 0 ? length(var.alarm_email_endpoints) : 0

  topic_arn = aws_sns_topic.s3_alarms[0].arn
  protocol  = "email"
  endpoint  = var.alarm_email_endpoints[count.index]
}

# CloudWatch metric alarm for bucket size
resource "aws_cloudwatch_metric_alarm" "bucket_size" {
  count = var.enable_bucket_size_alarm ? 1 : 0

  alarm_name          = "${var.environment}-${var.bucket_name}-size"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "BucketSizeBytes"
  namespace           = "AWS/S3"
  period              = 86400 # 24 hours
  statistic           = "Average"
  threshold           = var.bucket_size_threshold_bytes
  alarm_description   = "Bucket size exceeds threshold"
  alarm_actions       = var.create_sns_topic ? [aws_sns_topic.s3_alarms[0].arn] : var.alarm_actions

  dimensions = {
    BucketName  = var.bucket_name
    StorageType = "StandardStorage"
  }

  tags = var.tags
}

# CloudWatch metric alarm for number of objects
resource "aws_cloudwatch_metric_alarm" "object_count" {
  count = var.enable_object_count_alarm ? 1 : 0

  alarm_name          = "${var.environment}-${var.bucket_name}-object-count"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 1
  metric_name         = "NumberOfObjects"
  namespace           = "AWS/S3"
  period              = 86400
  statistic           = "Average"
  threshold           = var.object_count_threshold
  alarm_description   = "Object count exceeds threshold"
  alarm_actions       = var.create_sns_topic ? [aws_sns_topic.s3_alarms[0].arn] : var.alarm_actions

  dimensions = {
    BucketName  = var.bucket_name
    StorageType = "AllStorageTypes"
  }

  tags = var.tags
}

# CloudWatch dashboard
resource "aws_cloudwatch_dashboard" "s3_monitoring" {
  count = var.create_cloudwatch_dashboard ? 1 : 0

  dashboard_name = "${var.environment}-${var.bucket_name}-dashboard"

  dashboard_body = jsonencode({
    widgets = [
      {
        type = "metric"
        properties = {
          metrics = [
            ["AWS/S3", "BucketSizeBytes", { stat = "Average", label = "Bucket Size" }],
          ]
          period = 86400
          region = var.aws_region
          title  = "Bucket Size"
          yAxis = {
            left = {
              label = "Bytes"
            }
          }
        }
      },
      {
        type = "metric"
        properties = {
          metrics = [
            ["AWS/S3", "NumberOfObjects", { stat = "Average", label = "Object Count" }],
          ]
          period = 86400
          region = var.aws_region
          title  = "Number of Objects"
        }
      }
    ]
  })
}

# S3 event notifications to SNS
resource "aws_s3_bucket_notification" "bucket_notifications" {
  count = var.enable_s3_notifications ? 1 : 0

  bucket = var.bucket_id

  dynamic "topic" {
    for_each = var.notification_events
    content {
      topic_arn = var.create_sns_topic ? aws_sns_topic.s3_alarms[0].arn : var.notification_topic_arn
      events    = topic.value.events
      filter_prefix = lookup(topic.value, "filter_prefix", "")
      filter_suffix = lookup(topic.value, "filter_suffix", "")
    }
  }

  depends_on = [aws_sns_topic.s3_alarms]
}

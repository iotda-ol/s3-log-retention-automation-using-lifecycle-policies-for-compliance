# Monitoring Service Mappings Across Cloud Providers

## Overview
This document maps monitoring, logging, and alerting services across AWS, GCP, and Azure.

## Core Monitoring Services

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Metrics Service** | CloudWatch Metrics | Cloud Monitoring (Stackdriver) | Azure Monitor Metrics |
| **Logging Service** | CloudWatch Logs | Cloud Logging | Azure Monitor Logs (Log Analytics) |
| **Alerting** | CloudWatch Alarms | Cloud Monitoring Alerts | Azure Monitor Alerts |
| **Dashboards** | CloudWatch Dashboards | Cloud Monitoring Dashboards | Azure Dashboards |
| **Tracing** | X-Ray | Cloud Trace | Application Insights |

## Storage Metrics

### AWS CloudWatch Metrics for S3
**Standard Metrics** (Free):
- `BucketSizeBytes` - Total size of bucket
- `NumberOfObjects` - Object count

**Request Metrics** (Paid):
- `AllRequests` - Total request count
- `GetRequests`, `PutRequests`, `DeleteRequests`
- `4xxErrors`, `5xxErrors`
- `FirstByteLatency`, `TotalRequestLatency`
- `BytesDownloaded`, `BytesUploaded`

### GCP Cloud Monitoring for Cloud Storage
**Available Metrics**:
- `storage.googleapis.com/storage/total_bytes` - Total storage
- `storage.googleapis.com/storage/object_count` - Object count
- `storage.googleapis.com/api/request_count` - API requests
- `storage.googleapis.com/network/sent_bytes_count` - Bytes sent
- `storage.googleapis.com/network/received_bytes_count` - Bytes received
- `storage.googleapis.com/authz/acl_operations_count` - ACL operations

### Azure Monitor for Blob Storage
**Capacity Metrics**:
- `BlobCapacity` - Total blob storage
- `BlobCount` - Number of blobs
- `ContainerCount` - Number of containers

**Transaction Metrics**:
- `Transactions` - Total requests
- `Ingress` - Data ingress
- `Egress` - Data egress
- `SuccessServerLatency`, `SuccessE2ELatency`
- `Availability`

## Terraform Examples for Monitoring

### AWS CloudWatch Alarm
```hcl
resource "aws_cloudwatch_metric_alarm" "bucket_size" {
  alarm_name          = "log-bucket-size-alarm"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "BucketSizeBytes"
  namespace           = "AWS/S3"
  period              = 86400  # 24 hours
  statistic           = "Average"
  threshold           = 1000000000000  # 1TB
  alarm_description   = "Alert when bucket size exceeds 1TB"
  alarm_actions       = [aws_sns_topic.alerts.arn]

  dimensions = {
    BucketName = aws_s3_bucket.logs.id
    StorageType = "StandardStorage"
  }
}

resource "aws_sns_topic" "alerts" {
  name = "log-retention-alerts"
}

resource "aws_sns_topic_subscription" "email" {
  topic_arn = aws_sns_topic.alerts.arn
  protocol  = "email"
  endpoint  = "ops-team@example.com"
}
```

### GCP Cloud Monitoring Alert
```hcl
resource "google_monitoring_alert_policy" "bucket_size" {
  display_name = "Log Bucket Size Alert"
  combiner     = "OR"
  
  conditions {
    display_name = "Bucket size exceeds 1TB"
    
    condition_threshold {
      filter          = "resource.type = \"gcs_bucket\" AND resource.labels.bucket_name = \"${google_storage_bucket.logs.name}\" AND metric.type = \"storage.googleapis.com/storage/total_bytes\""
      duration        = "0s"
      comparison      = "COMPARISON_GT"
      threshold_value = 1000000000000  # 1TB
      
      aggregations {
        alignment_period   = "86400s"
        per_series_aligner = "ALIGN_MEAN"
      }
    }
  }
  
  notification_channels = [google_monitoring_notification_channel.email.name]
}

resource "google_monitoring_notification_channel" "email" {
  display_name = "Email Notification"
  type         = "email"
  
  labels = {
    email_address = "ops-team@example.com"
  }
}
```

### Azure Monitor Alert
```hcl
resource "azurerm_monitor_metric_alert" "blob_capacity" {
  name                = "log-storage-capacity-alert"
  resource_group_name = azurerm_resource_group.rg.name
  scopes              = [azurerm_storage_account.logs.id]
  description         = "Alert when blob storage exceeds 1TB"
  severity            = 2
  frequency           = "PT1H"
  window_size         = "PT24H"

  criteria {
    metric_namespace = "Microsoft.Storage/storageAccounts/blobServices"
    metric_name      = "BlobCapacity"
    aggregation      = "Average"
    operator         = "GreaterThan"
    threshold        = 1000000000000  # 1TB
  }

  action {
    action_group_id = azurerm_monitor_action_group.ops.id
  }
}

resource "azurerm_monitor_action_group" "ops" {
  name                = "ops-action-group"
  resource_group_name = azurerm_resource_group.rg.name
  short_name          = "ops"

  email_receiver {
    name          = "sendtoops"
    email_address = "ops-team@example.com"
  }
}
```

## Dashboard Creation

### AWS CloudWatch Dashboard
```hcl
resource "aws_cloudwatch_dashboard" "log_retention" {
  dashboard_name = "log-retention-dashboard"

  dashboard_body = jsonencode({
    widgets = [
      {
        type = "metric"
        properties = {
          metrics = [
            ["AWS/S3", "BucketSizeBytes", { stat = "Average", period = 86400 }]
          ]
          period = 300
          stat   = "Average"
          region = "us-east-1"
          title  = "S3 Bucket Size"
        }
      },
      {
        type = "metric"
        properties = {
          metrics = [
            ["AWS/S3", "NumberOfObjects", { stat = "Average", period = 86400 }]
          ]
          period = 300
          stat   = "Average"
          region = "us-east-1"
          title  = "Object Count"
        }
      }
    ]
  })
}
```

### GCP Cloud Monitoring Dashboard
```hcl
resource "google_monitoring_dashboard" "log_retention" {
  dashboard_json = jsonencode({
    displayName = "Log Retention Dashboard"
    
    mosaicLayout = {
      columns = 12
      tiles = [
        {
          width  = 6
          height = 4
          widget = {
            title = "Bucket Size"
            xyChart = {
              dataSets = [{
                timeSeriesQuery = {
                  timeSeriesFilter = {
                    filter = "resource.type=\"gcs_bucket\" metric.type=\"storage.googleapis.com/storage/total_bytes\""
                    aggregation = {
                      alignmentPeriod  = "86400s"
                      perSeriesAligner = "ALIGN_MEAN"
                    }
                  }
                }
              }]
            }
          }
        }
      ]
    }
  })
}
```

### Azure Monitor Dashboard
```hcl
resource "azurerm_portal_dashboard" "log_retention" {
  name                = "log-retention-dashboard"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
  
  dashboard_properties = templatefile("${path.module}/dashboard.json", {
    storage_account_id = azurerm_storage_account.logs.id
  })
}
```

## Log Aggregation and Analysis

### AWS - CloudWatch Logs Insights
```python
import boto3

logs = boto3.client('logs')

# Query S3 access logs
query = """
fields @timestamp, @message
| filter @message like /GET/
| stats count() by bin(5m)
"""

response = logs.start_query(
    logGroupName='/aws/s3/access-logs',
    startTime=int((datetime.now() - timedelta(hours=1)).timestamp()),
    endTime=int(datetime.now().timestamp()),
    queryString=query
)
```

### GCP - Cloud Logging
```python
from google.cloud import logging_v2

client = logging_v2.Client()

# Query Cloud Storage access logs
filter_str = """
resource.type="gcs_bucket"
protoPayload.methodName="storage.objects.get"
"""

entries = client.list_entries(filter_=filter_str, max_results=100)
for entry in entries:
    print(entry.payload)
```

### Azure - Log Analytics (KQL)
```python
from azure.monitor.query import LogsQueryClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
client = LogsQueryClient(credential)

query = """
StorageBlobLogs
| where OperationName == "GetBlob"
| summarize count() by bin(TimeGenerated, 5m)
"""

response = client.query_workspace(
    workspace_id="<workspace-id>",
    query=query,
    timespan=timedelta(hours=1)
)
```

## Python Monitoring Utilities

### AWS CloudWatch Metrics
```python
import boto3
from datetime import datetime, timedelta

def get_bucket_metrics(bucket_name, metric_name, days=7):
    cloudwatch = boto3.client('cloudwatch')
    
    response = cloudwatch.get_metric_statistics(
        Namespace='AWS/S3',
        MetricName=metric_name,
        Dimensions=[
            {'Name': 'BucketName', 'Value': bucket_name},
            {'Name': 'StorageType', 'Value': 'StandardStorage'}
        ],
        StartTime=datetime.now() - timedelta(days=days),
        EndTime=datetime.now(),
        Period=86400,  # Daily
        Statistics=['Average']
    )
    
    return response['Datapoints']
```

### GCP Cloud Monitoring
```python
from google.cloud import monitoring_v3
from datetime import datetime, timedelta

def get_bucket_metrics(project_id, bucket_name, metric_type, days=7):
    client = monitoring_v3.MetricServiceClient()
    project_name = f"projects/{project_id}"
    
    interval = monitoring_v3.TimeInterval({
        "end_time": {"seconds": int(datetime.now().timestamp())},
        "start_time": {"seconds": int((datetime.now() - timedelta(days=days)).timestamp())}
    })
    
    results = client.list_time_series(
        request={
            "name": project_name,
            "filter": f'resource.type="gcs_bucket" AND resource.labels.bucket_name="{bucket_name}" AND metric.type="{metric_type}"',
            "interval": interval,
            "view": monitoring_v3.ListTimeSeriesRequest.TimeSeriesView.FULL
        }
    )
    
    return list(results)
```

### Azure Monitor
```python
from azure.monitor.query import MetricsQueryClient
from azure.identity import DefaultAzureCredential
from datetime import datetime, timedelta

def get_storage_metrics(resource_id, metric_name, days=7):
    credential = DefaultAzureCredential()
    client = MetricsQueryClient(credential)
    
    response = client.query_resource(
        resource_uri=resource_id,
        metric_names=[metric_name],
        timespan=timedelta(days=days),
        granularity=timedelta(days=1),
        aggregations=["Average"]
    )
    
    return response
```

## Cost Monitoring

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Cost Service** | Cost Explorer | Cloud Billing | Cost Management |
| **Budget Alerts** | AWS Budgets | Budget Alerts | Budgets |
| **Cost Allocation Tags** | Tags | Labels | Tags |
| **Export** | S3 Export | BigQuery Export | Storage Export |

## Best Practices

### AWS
1. Enable detailed S3 request metrics for production buckets
2. Use CloudWatch Logs Insights for log analysis
3. Set up SNS topics for critical alarms
4. Create composite alarms for complex scenarios
5. Use metric math for custom calculations

### GCP
1. Use Cloud Monitoring for centralized metrics
2. Configure uptime checks for availability
3. Use log-based metrics for custom monitoring
4. Set up notification channels before creating alerts
5. Use Cloud Trace for distributed tracing

### Azure
1. Enable diagnostic settings for all resources
2. Use Log Analytics for centralized logging
3. Create action groups for alert routing
4. Use Application Insights for application monitoring
5. Configure smart detection for anomaly detection

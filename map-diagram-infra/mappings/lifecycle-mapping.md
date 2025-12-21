# Lifecycle Policy Mappings Across Cloud Providers

## Overview
This document provides detailed mappings of object lifecycle management capabilities across AWS S3, GCP Cloud Storage, and Azure Blob Storage.

## Lifecycle Actions Comparison

| Action | AWS S3 | GCP Cloud Storage | Azure Blob Storage |
|--------|--------|-------------------|-------------------|
| **Transition to colder tier** | Transition | SetStorageClass | TierToCool, TierToArchive |
| **Delete object** | Expiration | Delete | Delete |
| **Delete incomplete uploads** | AbortIncompleteMultipartUpload | AbortIncompleteMultipartUpload | N/A (auto cleanup) |
| **Delete old versions** | NoncurrentVersionExpiration | Delete (with condition) | Delete (versionLevel) |
| **Transition old versions** | NoncurrentVersionTransition | SetStorageClass (with condition) | TierToCool/Archive (versionLevel) |

## Condition Types

### AWS S3 Lifecycle Conditions
- `Days` / `Date` - Object age or specific date
- `Prefix` - Object key prefix filter
- `Tag` - Object tag filters
- `ObjectSizeGreaterThan` / `ObjectSizeLessThan` - Size filters
- `NoncurrentDays` - Days since object became noncurrent
- `ExpiredObjectDeleteMarker` - Clean up delete markers

### GCP Cloud Storage Lifecycle Conditions
- `age` - Object age in days
- `createdBefore` - Specific date
- `isLive` - Current version (true) or noncurrent (false)
- `matchesPrefix` - Object name prefix
- `matchesSuffix` - Object name suffix
- `numNewerVersions` - Number of newer versions
- `daysSinceNoncurrentTime` - Days since noncurrent
- `daysSinceCustomTime` - Days since custom time metadata

### Azure Blob Storage Lifecycle Conditions
- `daysAfterModificationGreaterThan` - Days since last modified
- `daysAfterCreationGreaterThan` - Days since creation
- `daysAfterLastAccessTimeGreaterThan` - Days since last access
- `blobTypes` - Block blobs, append blobs, page blobs
- `prefixMatch` - Blob name prefix
- `blobIndexMatch` - Blob index tags

## Complete Lifecycle Policy Examples

### AWS S3 - Comprehensive Log Retention Policy
```hcl
resource "aws_s3_bucket_lifecycle_configuration" "log_retention" {
  bucket = aws_s3_bucket.logs.id

  # Rule 1: Application logs - 365 day retention
  rule {
    id     = "app-logs-retention"
    status = "Enabled"

    filter {
      prefix = "application-logs/"
    }

    transition {
      days          = 30
      storage_class = "STANDARD_IA"
    }

    transition {
      days          = 90
      storage_class = "GLACIER_IR"
    }

    transition {
      days          = 180
      storage_class = "DEEP_ARCHIVE"
    }

    expiration {
      days = 365
    }

    noncurrent_version_transition {
      noncurrent_days = 30
      storage_class   = "GLACIER_IR"
    }

    noncurrent_version_expiration {
      noncurrent_days = 90
    }
  }

  # Rule 2: Access logs - 90 day retention
  rule {
    id     = "access-logs-retention"
    status = "Enabled"

    filter {
      and {
        prefix = "access-logs/"
        tags = {
          Type = "AccessLog"
        }
      }
    }

    transition {
      days          = 30
      storage_class = "GLACIER_IR"
    }

    expiration {
      days = 90
    }
  }

  # Rule 3: Audit logs - 7 year retention (compliance)
  rule {
    id     = "audit-logs-retention"
    status = "Enabled"

    filter {
      prefix = "audit-logs/"
    }

    transition {
      days          = 90
      storage_class = "GLACIER_IR"
    }

    transition {
      days          = 365
      storage_class = "DEEP_ARCHIVE"
    }

    expiration {
      days = 2555  # 7 years
    }
  }

  # Rule 4: Clean up incomplete multipart uploads
  rule {
    id     = "cleanup-incomplete-uploads"
    status = "Enabled"

    abort_incomplete_multipart_upload {
      days_after_initiation = 7
    }
  }

  # Rule 5: Clean up expired delete markers
  rule {
    id     = "cleanup-delete-markers"
    status = "Enabled"

    expiration {
      expired_object_delete_marker = true
    }
  }
}
```

### GCP Cloud Storage - Comprehensive Log Retention Policy
```hcl
resource "google_storage_bucket" "logs" {
  name     = "my-log-bucket"
  location = "US"

  # Rule 1: Application logs - 365 day retention
  lifecycle_rule {
    condition {
      age            = 30
      matches_prefix = ["application-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "NEARLINE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 90
      matches_prefix = ["application-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "COLDLINE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 180
      matches_prefix = ["application-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "ARCHIVE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 365
      matches_prefix = ["application-logs/"]
    }
    action {
      type = "Delete"
    }
  }

  # Rule 2: Access logs - 90 day retention
  lifecycle_rule {
    condition {
      age            = 30
      matches_prefix = ["access-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "COLDLINE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 90
      matches_prefix = ["access-logs/"]
    }
    action {
      type = "Delete"
    }
  }

  # Rule 3: Audit logs - 7 year retention
  lifecycle_rule {
    condition {
      age            = 90
      matches_prefix = ["audit-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "COLDLINE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 365
      matches_prefix = ["audit-logs/"]
    }
    action {
      type          = "SetStorageClass"
      storage_class = "ARCHIVE"
    }
  }

  lifecycle_rule {
    condition {
      age            = 2555  # 7 years
      matches_prefix = ["audit-logs/"]
    }
    action {
      type = "Delete"
    }
  }

  # Rule 4: Clean up old versions
  lifecycle_rule {
    condition {
      num_newer_versions = 3
      is_live            = false
    }
    action {
      type = "Delete"
    }
  }

  # Rule 5: Clean up incomplete multipart uploads
  lifecycle_rule {
    condition {
      age = 7
    }
    action {
      type = "AbortIncompleteMultipartUpload"
    }
  }

  versioning {
    enabled = true
  }
}
```

### Azure Blob Storage - Comprehensive Log Retention Policy
```hcl
resource "azurerm_storage_management_policy" "log_retention" {
  storage_account_id = azurerm_storage_account.logs.id

  # Rule 1: Application logs - 365 day retention
  rule {
    name    = "app-logs-retention"
    enabled = true

    filters {
      prefix_match = ["application-logs"]
      blob_types   = ["blockBlob"]
    }

    actions {
      base_blob {
        tier_to_cool_after_days_since_modification_greater_than    = 30
        tier_to_archive_after_days_since_modification_greater_than = 90
        delete_after_days_since_modification_greater_than          = 365
      }

      snapshot {
        change_tier_to_archive_after_days_since_creation = 30
        delete_after_days_since_creation_greater_than    = 90
      }

      version {
        change_tier_to_archive_after_days_since_creation = 30
        delete_after_days_since_creation                 = 90
      }
    }
  }

  # Rule 2: Access logs - 90 day retention
  rule {
    name    = "access-logs-retention"
    enabled = true

    filters {
      prefix_match = ["access-logs"]
      blob_types   = ["blockBlob"]
    }

    actions {
      base_blob {
        tier_to_archive_after_days_since_modification_greater_than = 30
        delete_after_days_since_modification_greater_than          = 90
      }
    }
  }

  # Rule 3: Audit logs - 7 year retention (2555 days)
  rule {
    name    = "audit-logs-retention"
    enabled = true

    filters {
      prefix_match = ["audit-logs"]
      blob_types   = ["blockBlob"]
    }

    actions {
      base_blob {
        tier_to_cool_after_days_since_modification_greater_than    = 90
        tier_to_archive_after_days_since_modification_greater_than = 365
        delete_after_days_since_modification_greater_than          = 2555
      }
    }
  }

  # Rule 4: Last access time tracking (requires enablement)
  rule {
    name    = "unused-logs-cleanup"
    enabled = true

    filters {
      blob_types = ["blockBlob"]
    }

    actions {
      base_blob {
        tier_to_cool_after_days_since_last_access_time_greater_than = 90
        delete_after_days_since_last_access_time_greater_than       = 180
      }
    }
  }
}
```

## Python Implementation Examples

### AWS - Apply Lifecycle Policy
```python
import boto3

def apply_lifecycle_policy(bucket_name):
    s3 = boto3.client('s3')
    
    lifecycle_config = {
        'Rules': [
            {
                'ID': 'app-logs-retention',
                'Status': 'Enabled',
                'Filter': {'Prefix': 'application-logs/'},
                'Transitions': [
                    {'Days': 30, 'StorageClass': 'STANDARD_IA'},
                    {'Days': 90, 'StorageClass': 'GLACIER_IR'},
                    {'Days': 180, 'StorageClass': 'DEEP_ARCHIVE'}
                ],
                'Expiration': {'Days': 365}
            }
        ]
    }
    
    s3.put_bucket_lifecycle_configuration(
        Bucket=bucket_name,
        LifecycleConfiguration=lifecycle_config
    )
```

### GCP - Apply Lifecycle Policy
```python
from google.cloud import storage

def apply_lifecycle_policy(bucket_name):
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    
    bucket.add_lifecycle_rule({
        'action': {'type': 'SetStorageClass', 'storageClass': 'COLDLINE'},
        'condition': {'age': 90, 'matchesPrefix': ['application-logs/']}
    })
    
    bucket.add_lifecycle_rule({
        'action': {'type': 'Delete'},
        'condition': {'age': 365, 'matchesPrefix': ['application-logs/']}
    })
    
    bucket.patch()
```

### Azure - Apply Lifecycle Policy
```python
from azure.mgmt.storage import StorageManagementClient
from azure.identity import DefaultAzureCredential

def apply_lifecycle_policy(subscription_id, resource_group, account_name):
    credential = DefaultAzureCredential()
    storage_client = StorageManagementClient(credential, subscription_id)
    
    policy = {
        'policy': {
            'rules': [
                {
                    'enabled': True,
                    'name': 'app-logs-retention',
                    'type': 'Lifecycle',
                    'definition': {
                        'filters': {
                            'blobTypes': ['blockBlob'],
                            'prefixMatch': ['application-logs']
                        },
                        'actions': {
                            'baseBlob': {
                                'tierToCool': {'daysAfterModificationGreaterThan': 30},
                                'tierToArchive': {'daysAfterModificationGreaterThan': 90},
                                'delete': {'daysAfterModificationGreaterThan': 365}
                            }
                        }
                    }
                }
            ]
        }
    }
    
    storage_client.management_policies.create_or_update(
        resource_group_name=resource_group,
        account_name=account_name,
        management_policy_name='default',
        properties=policy
    )
```

## Compliance Requirements Mapping

### GDPR (General Data Protection Regulation)
- **Requirement**: Data must be deleted after purpose is fulfilled
- **Implementation**: Set expiration to maximum retention period needed

### HIPAA (Health Insurance Portability and Accountability Act)
- **Requirement**: Retain for 6 years minimum
- **Implementation**: Expiration after 2190+ days, archive after 365 days

### SOC 2 (Service Organization Control 2)
- **Requirement**: Defined retention and deletion policies
- **Implementation**: Document and enforce lifecycle policies

### PCI DSS (Payment Card Industry Data Security Standard)
- **Requirement**: Retain audit logs for at least 1 year
- **Implementation**: Minimum 365-day retention for audit logs

## Cost Optimization Strategy

### Optimal Transition Timeline for Log Data

| Days | AWS | GCP | Azure | Use Case |
|------|-----|-----|-------|----------|
| 0-30 | Standard | Standard | Hot | Active analysis |
| 30-90 | Standard-IA | Nearline | Cool | Occasional access |
| 90-180 | Glacier IR | Coldline | Cool | Rare access |
| 180-365 | Deep Archive | Archive | Archive | Compliance only |
| 365+ | Delete | Delete | Delete | End of retention |

### Cost Comparison (1TB data, 365 days)

**AWS S3**:
- Month 1: $23 (Standard)
- Months 2-3: $12.50 (Standard-IA)
- Months 4-6: $4 (Glacier IR)
- Months 7-12: $1 (Deep Archive)
- **Total**: ~$89/year

**GCP Cloud Storage**:
- Month 1: $20 (Standard)
- Months 2-3: $10 (Nearline)
- Months 4-6: $4 (Coldline)
- Months 7-12: $1.20 (Archive)
- **Total**: ~$81/year

**Azure Blob Storage**:
- Month 1: $18 (Hot)
- Months 2-3: $10 (Cool)
- Months 4-12: $1.80 (Archive)
- **Total**: ~$74/year

## Best Practices

1. **Prefix Organization**: Use consistent prefixes (e.g., `app-logs/`, `access-logs/`)
2. **Gradual Transitions**: Transition through tiers before deletion
3. **Version Management**: Clean up old versions separately
4. **Testing**: Test policies on small datasets first
5. **Monitoring**: Monitor lifecycle transitions and costs
6. **Documentation**: Document retention requirements and policy mappings
7. **Compliance**: Align policies with regulatory requirements
8. **Cost Optimization**: Use coldest tier possible for compliance-only data

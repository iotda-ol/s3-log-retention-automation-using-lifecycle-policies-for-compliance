# Storage Service Mappings Across Cloud Providers

## Overview
This document maps object storage services and their features across AWS, GCP, and Azure.

## Core Storage Services

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Service Name** | Amazon S3 | Cloud Storage | Blob Storage |
| **Bucket/Container** | Bucket | Bucket | Container |
| **Object** | Object | Object | Blob |
| **API Protocol** | S3 API | JSON API / XML API | REST API |

## Storage Classes/Tiers

### AWS S3 Storage Classes
1. **S3 Standard** - Frequent access, low latency
2. **S3 Intelligent-Tiering** - Automatic cost optimization
3. **S3 Standard-IA** - Infrequent access
4. **S3 One Zone-IA** - Single AZ, infrequent access
5. **S3 Glacier Instant Retrieval** - Archive, millisecond retrieval
6. **S3 Glacier Flexible Retrieval** - Archive, minutes-hours retrieval
7. **S3 Glacier Deep Archive** - Long-term archive, 12-hour retrieval

### GCP Cloud Storage Classes
1. **Standard** - Frequent access (equivalent to S3 Standard)
2. **Nearline** - Access once per month (equivalent to S3 Standard-IA)
3. **Coldline** - Access once per quarter (equivalent to S3 Glacier Instant Retrieval)
4. **Archive** - Long-term archive (equivalent to S3 Glacier Deep Archive)

### Azure Blob Storage Tiers
1. **Hot** - Frequent access (equivalent to S3 Standard)
2. **Cool** - Infrequent access (equivalent to S3 Standard-IA)
3. **Cold** - Rarely accessed (equivalent to S3 Glacier Instant Retrieval)
4. **Archive** - Long-term archive (equivalent to S3 Glacier Deep Archive)

## Lifecycle Management

### AWS S3 Lifecycle
```hcl
# Terraform Example
lifecycle_rule {
  id      = "log-retention"
  enabled = true
  
  transition {
    days          = 90
    storage_class = "GLACIER"
  }
  
  expiration {
    days = 365
  }
}
```

### GCP Cloud Storage Lifecycle
```hcl
# Terraform Example
lifecycle_rule {
  condition {
    age = 90
  }
  action {
    type          = "SetStorageClass"
    storage_class = "COLDLINE"
  }
}

lifecycle_rule {
  condition {
    age = 365
  }
  action {
    type = "Delete"
  }
}
```

### Azure Blob Storage Lifecycle
```hcl
# Terraform Example
rule {
  name    = "log-retention"
  enabled = true
  
  filters {
    blob_types = ["blockBlob"]
  }
  
  actions {
    base_blob {
      tier_to_cool_after_days_since_modification_greater_than    = 90
      tier_to_archive_after_days_since_modification_greater_than = 180
      delete_after_days_since_modification_greater_than          = 365
    }
  }
}
```

## Versioning

| Feature | AWS S3 | GCP Cloud Storage | Azure Blob Storage |
|---------|--------|-------------------|-------------------|
| **Versioning Support** | Yes | Yes | Yes (Blob Versioning) |
| **Version ID** | Automatic | Generation Number | Version ID |
| **Suspend Versioning** | Yes | No (can't disable once enabled) | Yes |
| **Delete Marker** | Yes | No | No |

## Encryption

### AWS S3
- **SSE-S3**: Server-side encryption with S3-managed keys
- **SSE-KMS**: Server-side encryption with AWS KMS keys
- **SSE-C**: Server-side encryption with customer-provided keys
- **Client-side**: Encrypt before upload

### GCP Cloud Storage
- **Google-managed keys**: Default encryption
- **Customer-managed encryption keys (CMEK)**: Cloud KMS keys
- **Customer-supplied encryption keys (CSEK)**: Customer-provided keys
- **Client-side**: Encrypt before upload

### Azure Blob Storage
- **Microsoft-managed keys**: Default encryption
- **Customer-managed keys**: Azure Key Vault
- **Customer-provided keys**: Per-request encryption keys
- **Client-side**: Encrypt before upload

## Access Control

### AWS S3
- IAM Policies
- Bucket Policies
- Access Control Lists (ACLs)
- S3 Block Public Access

### GCP Cloud Storage
- Cloud IAM
- ACLs
- Signed URLs
- Bucket Policy Only (Uniform bucket-level access)

### Azure Blob Storage
- Azure RBAC (Role-Based Access Control)
- Shared Access Signatures (SAS)
- Stored Access Policies
- Anonymous read access

## Replication

| Feature | AWS S3 | GCP Cloud Storage | Azure Blob Storage |
|---------|--------|-------------------|-------------------|
| **Cross-Region Replication** | S3 CRR | Cloud Storage Transfer | Geo-redundant storage (GRS) |
| **Same-Region Replication** | S3 SRR | Single region, multi-zone | Zone-redundant storage (ZRS) |
| **Bi-directional** | Yes (S3 Replication) | Yes (Dual-region) | Yes (RA-GRS) |

## Cost Optimization Mapping

### Log Retention Strategy (365 days)

| Days | AWS | GCP | Azure |
|------|-----|-----|-------|
| 0-90 | S3 Standard | Standard | Hot |
| 90-180 | S3 Glacier Instant Retrieval | Coldline | Cool |
| 180-365 | S3 Glacier Deep Archive | Archive | Archive |
| 365+ | Delete | Delete | Delete |

## Python SDK Comparison

### AWS (boto3)
```python
import boto3

s3 = boto3.client('s3')
s3.put_object(Bucket='my-bucket', Key='log.txt', Body=data)
```

### GCP (google-cloud-storage)
```python
from google.cloud import storage

client = storage.Client()
bucket = client.bucket('my-bucket')
blob = bucket.blob('log.txt')
blob.upload_from_string(data)
```

### Azure (azure-storage-blob)
```python
from azure.storage.blob import BlobServiceClient

blob_service_client = BlobServiceClient.from_connection_string(conn_str)
blob_client = blob_service_client.get_blob_client(container='my-container', blob='log.txt')
blob_client.upload_blob(data)
```

## Terraform Provider Resources

### AWS
- `aws_s3_bucket`
- `aws_s3_bucket_lifecycle_configuration`
- `aws_s3_bucket_versioning`
- `aws_s3_bucket_server_side_encryption_configuration`

### GCP
- `google_storage_bucket`
- `google_storage_bucket_lifecycle_rule`
- `google_storage_bucket_versioning`

### Azure
- `azurerm_storage_account`
- `azurerm_storage_container`
- `azurerm_storage_management_policy`

# IAM and Identity Service Mappings Across Cloud Providers

## Overview
This document maps identity and access management services across AWS, GCP, and Azure.

## Core IAM Services

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Service Name** | AWS IAM | Cloud IAM | Azure Active Directory (Entra ID) + RBAC |
| **User Identity** | IAM User | Google Account / Service Account | Azure AD User |
| **Service Identity** | IAM Role | Service Account | Managed Identity |
| **Group** | IAM Group | Google Group | Azure AD Group |
| **Policy** | IAM Policy | IAM Policy | RBAC Role Definition |

## Authentication Methods

### AWS IAM
- **Access Keys**: Programmatic access (Access Key ID + Secret Access Key)
- **IAM Users**: Console access with username/password
- **IAM Roles**: Temporary credentials via STS
- **MFA**: Multi-factor authentication support
- **SAML 2.0**: Federated access
- **OIDC**: OpenID Connect provider support

### GCP Cloud IAM
- **Service Accounts**: JSON key files or workload identity
- **Google Accounts**: Gmail or Google Workspace accounts
- **Workload Identity**: Kubernetes service account binding
- **OAuth 2.0**: Standard authentication
- **SAML 2.0**: Federated access
- **MFA**: Through Google Account settings

### Azure AD
- **Service Principals**: Application registration
- **Managed Identities**: System-assigned or user-assigned
- **Azure AD Users**: Organization accounts
- **MFA**: Azure AD Multi-Factor Authentication
- **SAML/OAuth/OIDC**: Multiple federation options
- **Certificate-based**: X.509 certificate authentication

## Authorization Model

### AWS IAM Policies
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::my-bucket/*"
    }
  ]
}
```

### GCP IAM Policies
```yaml
bindings:
  - role: roles/storage.objectViewer
    members:
      - serviceAccount:my-service@project.iam.gserviceaccount.com
  - role: roles/storage.objectCreator
    members:
      - serviceAccount:my-service@project.iam.gserviceaccount.com
```

### Azure RBAC
```json
{
  "properties": {
    "roleName": "Storage Blob Data Contributor",
    "type": "BuiltInRole",
    "assignableScopes": [
      "/subscriptions/{subscription-id}/resourceGroups/{resource-group}/providers/Microsoft.Storage/storageAccounts/{storage-account}"
    ]
  }
}
```

## Service Identity for Storage Access

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Identity Type** | IAM Role | Service Account | Managed Identity |
| **Creation** | Role with Trust Policy | gcloud or Console | System/User-assigned |
| **Attachment** | Instance Profile / ECS Task Role | Workload Identity binding | VM/App Service association |
| **Credential Rotation** | Automatic (STS) | Automatic | Automatic |

## Terraform Examples

### AWS IAM Role for S3 Access
```hcl
resource "aws_iam_role" "log_writer" {
  name = "log-writer-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "log_writer_policy" {
  name = "log-writer-policy"
  role = aws_iam_role.log_writer.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:PutObjectAcl"
        ]
        Resource = "arn:aws:s3:::my-log-bucket/*"
      }
    ]
  })
}
```

### GCP Service Account for Cloud Storage
```hcl
resource "google_service_account" "log_writer" {
  account_id   = "log-writer"
  display_name = "Log Writer Service Account"
  project      = var.project_id
}

resource "google_storage_bucket_iam_member" "log_writer" {
  bucket = google_storage_bucket.logs.name
  role   = "roles/storage.objectCreator"
  member = "serviceAccount:${google_service_account.log_writer.email}"
}
```

### Azure Managed Identity for Blob Storage
```hcl
resource "azurerm_user_assigned_identity" "log_writer" {
  name                = "log-writer-identity"
  resource_group_name = azurerm_resource_group.rg.name
  location            = azurerm_resource_group.rg.location
}

resource "azurerm_role_assignment" "log_writer" {
  scope                = azurerm_storage_account.logs.id
  role_definition_name = "Storage Blob Data Contributor"
  principal_id         = azurerm_user_assigned_identity.log_writer.principal_id
}
```

## Built-in Roles for Storage

### AWS S3 Managed Policies
- `AmazonS3ReadOnlyAccess` - Read-only access to S3
- `AmazonS3FullAccess` - Full access to S3
- Custom policies for fine-grained control

### GCP Cloud Storage Predefined Roles
- `roles/storage.objectViewer` - Read objects
- `roles/storage.objectCreator` - Create objects
- `roles/storage.objectAdmin` - Full object control
- `roles/storage.admin` - Full bucket control

### Azure Storage Built-in Roles
- `Storage Blob Data Reader` - Read blob data
- `Storage Blob Data Contributor` - Read, write, delete blobs
- `Storage Blob Data Owner` - Full access including ACL management
- `Storage Account Contributor` - Manage storage account

## Python SDK Authentication

### AWS (boto3)
```python
import boto3
from botocore.exceptions import ClientError

# Using IAM role (EC2, Lambda, ECS)
s3 = boto3.client('s3')

# Using access keys (not recommended)
s3 = boto3.client('s3',
    aws_access_key_id='YOUR_ACCESS_KEY',
    aws_secret_access_key='YOUR_SECRET_KEY'
)

# Using assumed role
sts = boto3.client('sts')
assumed_role = sts.assume_role(
    RoleArn='arn:aws:iam::123456789012:role/log-writer',
    RoleSessionName='session1'
)
credentials = assumed_role['Credentials']
s3 = boto3.client('s3',
    aws_access_key_id=credentials['AccessKeyId'],
    aws_secret_access_key=credentials['SecretAccessKey'],
    aws_session_token=credentials['SessionToken']
)
```

### GCP (google-cloud-storage)
```python
from google.cloud import storage
from google.oauth2 import service_account

# Using Application Default Credentials (GCE, GKE, Cloud Run)
client = storage.Client()

# Using service account key file
credentials = service_account.Credentials.from_service_account_file(
    'path/to/service-account-key.json'
)
client = storage.Client(credentials=credentials)

# Using workload identity (GKE)
client = storage.Client()  # Automatically uses workload identity
```

### Azure (azure-storage-blob)
```python
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

# Using managed identity (VM, App Service)
credential = DefaultAzureCredential()
blob_service_client = BlobServiceClient(
    account_url="https://mystorageaccount.blob.core.windows.net",
    credential=credential
)

# Using connection string (not recommended for production)
blob_service_client = BlobServiceClient.from_connection_string(
    "DefaultEndpointsProtocol=https;AccountName=...;AccountKey=...;EndpointSuffix=core.windows.net"
)

# Using specific managed identity
credential = ManagedIdentityCredential(client_id="user-assigned-identity-id")
blob_service_client = BlobServiceClient(
    account_url="https://mystorageaccount.blob.core.windows.net",
    credential=credential
)
```

## Least Privilege Examples

### AWS - Log Writer Role (Write-Only)
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject"
      ],
      "Resource": "arn:aws:s3:::log-bucket/logs/*"
    }
  ]
}
```

### GCP - Log Writer (Write-Only)
Custom role with specific permissions:
```yaml
title: "Log Writer"
description: "Can only write logs to specific bucket prefix"
stage: "GA"
includedPermissions:
  - storage.objects.create
```

### Azure - Log Writer (Write-Only)
Custom role definition:
```json
{
  "Name": "Log Writer",
  "IsCustom": true,
  "Description": "Can write logs to storage account",
  "Actions": [
    "Microsoft.Storage/storageAccounts/blobServices/containers/blobs/write"
  ],
  "NotActions": [],
  "AssignableScopes": [
    "/subscriptions/{subscription-id}/resourceGroups/{resource-group}"
  ]
}
```

## Access Logging

| Feature | AWS | GCP | Azure |
|---------|-----|-----|-------|
| **Service** | CloudTrail | Cloud Audit Logs | Activity Log |
| **Data Events** | S3 data events | Data Access logs | Diagnostic Settings |
| **Management Events** | API calls via CloudTrail | Admin Activity logs | Activity log |
| **Cost** | Paid (data events) | Included | Included (90 days) |

## Best Practices

### AWS
1. Enable MFA for privileged users
2. Use IAM roles instead of access keys
3. Implement least privilege
4. Rotate credentials regularly
5. Use AWS Organizations for multi-account management

### GCP
1. Use service accounts with minimal permissions
2. Enable Workload Identity for GKE
3. Use short-lived tokens
4. Implement organization policies
5. Regular access reviews

### Azure
1. Use managed identities instead of service principals
2. Enable Conditional Access policies
3. Implement Privileged Identity Management (PIM)
4. Use Azure AD groups for role assignments
5. Regular access reviews via Azure AD

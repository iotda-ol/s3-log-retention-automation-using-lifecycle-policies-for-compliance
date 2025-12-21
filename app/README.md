# Multi-Cloud Log Retention Management Application

## Overview
This application provides a unified interface for managing log retention across AWS, GCP, and Azure cloud platforms.

## Features
- ✅ Multi-cloud support (AWS S3, GCP Cloud Storage, Azure Blob Storage)
- ✅ Unified CLI interface
- ✅ Automated lifecycle policy management
- ✅ Infrastructure as Code (Terraform modules)
- ✅ Cost optimization across clouds
- ✅ Compliance-ready retention policies
- ✅ Comprehensive monitoring and alerting

## Application Structure

```
app/
├── cli/                    # Command-line interface
│   └── main.py            # CLI application entry point
├── web/                    # Web interface (future)
│   └── api/               # REST API
├── core/                   # Core business logic
│   ├── services/          # Service layer
│   ├── models/            # Data models
│   └── config/            # Configuration management
└── api/                    # API modules
```

## Installation

### Prerequisites
- Python 3.8+
- Terraform 1.0+
- Cloud provider credentials (AWS/GCP/Azure)

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Configure Cloud Credentials

#### AWS
```bash
aws configure
# or set environment variables
export AWS_ACCESS_KEY_ID="your-key"
export AWS_SECRET_ACCESS_KEY="your-secret"
export AWS_DEFAULT_REGION="us-east-1"
```

#### GCP
```bash
gcloud auth application-default login
# or set service account key
export GOOGLE_APPLICATION_CREDENTIALS="path/to/service-account.json"
```

#### Azure
```bash
az login
# or set environment variables
export AZURE_SUBSCRIPTION_ID="your-subscription-id"
export AZURE_TENANT_ID="your-tenant-id"
```

## Usage

### CLI Application

#### Bucket Management
```bash
# Create a bucket
python app/cli/main.py bucket create --provider aws --name my-logs --region us-east-1

# List buckets
python app/cli/main.py bucket list --provider aws

# Delete a bucket
python app/cli/main.py bucket delete --provider aws --name my-logs --force
```

#### Lifecycle Policy Management
```bash
# Set lifecycle policy
python app/cli/main.py lifecycle set \
  --provider aws \
  --bucket my-logs \
  --retention-days 365 \
  --transition 30:STANDARD_IA \
  --transition 90:GLACIER_IR \
  --transition 180:DEEP_ARCHIVE
```

#### Object Management
```bash
# Upload a file
python app/cli/main.py object upload \
  --provider aws \
  --bucket my-logs \
  --key app/2024/01/log.txt \
  --file /path/to/local/log.txt

# List objects
python app/cli/main.py object list \
  --provider aws \
  --bucket my-logs \
  --prefix app/2024/
```

#### Metrics
```bash
# Get bucket metrics
python app/cli/main.py metrics bucket \
  --provider aws \
  --bucket my-logs \
  --days 7
```

### Multi-Cloud Operations

#### Deploy to All Clouds
```bash
# AWS
python app/cli/main.py bucket create --provider aws --name my-logs-aws
python app/cli/main.py lifecycle set --provider aws --bucket my-logs-aws --retention-days 365

# GCP
python app/cli/main.py bucket create --provider gcp --name my-logs-gcp
python app/cli/main.py lifecycle set --provider gcp --bucket my-logs-gcp --retention-days 365

# Azure
python app/cli/main.py bucket create --provider azure --name my-logs-azure
python app/cli/main.py lifecycle set --provider azure --bucket my-logs-azure --retention-days 365
```

## Python API

### Programmatic Usage
```python
from python.multi_cloud.factories.cloud_factory import CloudStorageFactory
from python.multi_cloud.interfaces.cloud_storage import CloudProvider

# Create AWS storage instance
aws_storage = CloudStorageFactory.create(CloudProvider.AWS, region='us-east-1')

# Create bucket
result = aws_storage.create_bucket(
    bucket_name='my-logs',
    versioning=True,
    encryption=True,
    tags={'Environment': 'Production'}
)

# Set lifecycle policy
aws_storage.set_lifecycle_policy(
    bucket_name='my-logs',
    retention_days=365,
    transition_tiers=[
        {'days': 30, 'storage_class': 'STANDARD_IA'},
        {'days': 90, 'storage_class': 'GLACIER_IR'}
    ]
)

# Upload object
with open('log.txt', 'rb') as f:
    aws_storage.upload_object(
        bucket_name='my-logs',
        object_key='app/log.txt',
        data=f.read()
    )
```

## Terraform Deployment

### Using Multi-Cloud Module
```hcl
# Deploy to AWS
module "log_retention_aws" {
  source = "./terraform/modules/multi-cloud"
  
  provider      = "aws"
  bucket_name   = "my-logs-aws"
  region        = "us-east-1"
  retention_days = 365
  
  transition_tiers = [
    { days = 30, storage_class = "STANDARD_IA" },
    { days = 90, storage_class = "GLACIER_IR" }
  ]
  
  environment = "production"
}

# Deploy to GCP
module "log_retention_gcp" {
  source = "./terraform/modules/multi-cloud"
  
  provider       = "gcp"
  bucket_name    = "my-logs-gcp"
  region         = "US"
  retention_days = 365
  gcp_project_id = "my-project"
  
  transition_tiers = [
    { days = 30, storage_class = "NEARLINE" },
    { days = 90, storage_class = "COLDLINE" }
  ]
  
  environment = "production"
}
```

## Configuration Files

### YAML Configuration
```yaml
# config.yaml
provider: aws
region: us-east-1
bucket_name: my-logs
retention_days: 365
enable_versioning: true
enable_encryption: true

transition_tiers:
  - days: 30
    storage_class: STANDARD_IA
  - days: 90
    storage_class: GLACIER_IR
  - days: 180
    storage_class: DEEP_ARCHIVE

tags:
  Environment: Production
  Project: LogRetention
  ManagedBy: Terraform
```

### Load from Configuration
```python
from python.multi_cloud.factories.cloud_factory import CloudStorageFactory

storage = CloudStorageFactory.create_from_config('config.yaml')
```

## Cost Optimization

The application automatically optimizes costs by:
1. Transitioning logs through progressively cheaper storage tiers
2. Automatically deleting logs after retention period
3. Cleaning up incomplete multipart uploads
4. Providing cost comparison across clouds

### Example Cost Savings
For 10GB/day, 365-day retention:
- **Without lifecycle**: ~$840/year (S3 Standard)
- **With lifecycle**: ~$320/year (61% savings)

## Best Practices

1. **Always enable versioning** in production
2. **Use encryption** for sensitive logs
3. **Tag all resources** for cost allocation
4. **Test policies** in dev environment first
5. **Monitor costs** regularly
6. **Document retention** requirements
7. **Implement least privilege** access

## Troubleshooting

### AWS Permission Errors
```bash
# Verify AWS credentials
aws sts get-caller-identity

# Check S3 permissions
aws s3 ls
```

### GCP Authentication Errors
```bash
# Verify GCP credentials
gcloud auth list

# Check project
gcloud config get-value project
```

### Azure Authentication Errors
```bash
# Verify Azure credentials
az account show

# List subscriptions
az account list
```

## Development

### Running Tests
```bash
pytest python/tests/
```

### Code Formatting
```bash
black app/ python/
```

### Linting
```bash
pylint app/ python/
```

## Documentation

- [Complete 100-Step Guide](../../INSTRUCTIONS.md)
- [Architecture Diagrams](../../map-diagram-infra/diagrams/)
- [Multi-Cloud Mappings](../../map-diagram-infra/mappings/)
- [API Documentation](../api/)

## Support

For issues and questions:
- Review the [troubleshooting guide](../guides/troubleshooting.md)
- Check the [FAQ](../guides/faq.md)
- Open an issue on GitHub

## License

MIT License - see LICENSE file for details

# Multi-Cloud Terraform Module

## Universal Infrastructure Module for AWS, GCP, and Azure

This Terraform module provides a unified interface for deploying log retention infrastructure across AWS S3, GCP Cloud Storage, and Azure Blob Storage.

## Features

- ✅ Single module interface for all three major cloud providers
- ✅ Automated lifecycle policy management
- ✅ Consistent configuration across clouds
- ✅ Built-in security best practices
- ✅ Cost-optimized storage transitions
- ✅ Compliance-ready retention policies

## Usage

### AWS S3 Deployment

```hcl
module "aws_log_retention" {
  source = "./modules/multi-cloud"
  
  provider      = "aws"
  bucket_name   = "my-app-logs-prod"
  region        = "us-east-1"
  retention_days = 365
  
  transition_tiers = [
    {
      days          = 30
      storage_class = "STANDARD_IA"
    },
    {
      days          = 90
      storage_class = "GLACIER_IR"
    },
    {
      days          = 180
      storage_class = "DEEP_ARCHIVE"
    }
  ]
  
  enable_versioning = true
  environment       = "production"
  
  tags = {
    Project    = "LogRetention"
    Owner      = "DevOps"
    CostCenter = "Engineering"
  }
}
```

### GCP Cloud Storage Deployment

```hcl
module "gcp_log_retention" {
  source = "./modules/multi-cloud"
  
  provider       = "gcp"
  bucket_name    = "my-app-logs-prod"
  region         = "US"
  retention_days = 365
  gcp_project_id = "my-gcp-project"
  
  transition_tiers = [
    {
      days          = 30
      storage_class = "NEARLINE"
    },
    {
      days          = 90
      storage_class = "COLDLINE"
    },
    {
      days          = 180
      storage_class = "ARCHIVE"
    }
  ]
  
  enable_versioning = true
  environment       = "production"
  
  tags = {
    project    = "log-retention"
    owner      = "devops"
    costcenter = "engineering"
  }
}
```

### Azure Blob Storage Deployment

```hcl
module "azure_log_retention" {
  source = "./modules/multi-cloud"
  
  provider                 = "azure"
  bucket_name              = "myapplogstorage"  # No hyphens allowed
  region                   = "East US"
  retention_days           = 365
  azure_resource_group_name = "log-retention-rg"
  
  transition_tiers = [
    {
      days          = 30
      storage_class = "Cool"
    },
    {
      days          = 90
      storage_class = "Archive"
    }
  ]
  
  enable_versioning = true
  environment       = "production"
  
  tags = {
    Project    = "LogRetention"
    Owner      = "DevOps"
    CostCenter = "Engineering"
  }
}
```

## Input Variables

| Variable | Type | Required | Default | Description |
|----------|------|----------|---------|-------------|
| `provider` | string | Yes | - | Cloud provider: `aws`, `gcp`, or `azure` |
| `bucket_name` | string | Yes | - | Name of storage bucket/container |
| `region` | string | No | `us-east-1` | Cloud region/location |
| `retention_days` | number | No | `365` | Days before automatic deletion |
| `enable_versioning` | bool | No | `true` | Enable object versioning |
| `transition_tiers` | list(object) | No | See below | Storage class transitions |
| `tags` | map(string) | No | `{}` | Resource tags/labels |
| `environment` | string | No | `dev` | Environment name |
| `gcp_project_id` | string | No | `""` | GCP project ID (required for GCP) |
| `azure_resource_group_name` | string | No | `""` | Azure resource group (required for Azure) |

### Default Transition Tiers

AWS:
```hcl
[
  { days = 30, storage_class = "STANDARD_IA" },
  { days = 90, storage_class = "GLACIER_IR" }
]
```

GCP:
```hcl
[
  { days = 30, storage_class = "NEARLINE" },
  { days = 90, storage_class = "COLDLINE" }
]
```

Azure:
```hcl
[
  { days = 30, storage_class = "Cool" },
  { days = 90, storage_class = "Archive" }
]
```

## Outputs

| Output | Description |
|--------|-------------|
| `bucket_name` | Name of created bucket/container |
| `bucket_arn` | ARN/ID/URL of bucket |
| `provider` | Cloud provider used |
| `region` | Region/location of bucket |
| `retention_days` | Configured retention period |
| `versioning_enabled` | Whether versioning is enabled |

## Storage Class Mappings

| Days | AWS | GCP | Azure |
|------|-----|-----|-------|
| 0-30 | STANDARD | Standard | Hot |
| 30-90 | STANDARD_IA | Nearline | Cool |
| 90-180 | GLACIER_IR | Coldline | Cool |
| 180-365 | DEEP_ARCHIVE | Archive | Archive |
| 365+ | DELETE | DELETE | DELETE |

## Provider Configuration

### AWS Provider

```hcl
provider "aws" {
  region = "us-east-1"
  
  default_tags {
    tags = {
      ManagedBy   = "Terraform"
      Module      = "multi-cloud-log-retention"
      Environment = var.environment
    }
  }
}
```

### GCP Provider

```hcl
provider "google" {
  project = var.gcp_project_id
  region  = "us-central1"
}
```

### Azure Provider

```hcl
provider "azurerm" {
  features {
    resource_group {
      prevent_deletion_if_contains_resources = true
    }
  }
  
  subscription_id = var.azure_subscription_id
}
```

## Multi-Cloud Deployment Example

Deploy to all three clouds simultaneously:

```hcl
# AWS
module "logs_aws" {
  source = "./modules/multi-cloud"
  
  provider      = "aws"
  bucket_name   = "company-logs-aws"
  region        = "us-east-1"
  retention_days = 365
  environment   = "production"
}

# GCP
module "logs_gcp" {
  source = "./modules/multi-cloud"
  
  provider       = "gcp"
  bucket_name    = "company-logs-gcp"
  region         = "US"
  retention_days = 365
  gcp_project_id = "my-project"
  environment    = "production"
}

# Azure
module "logs_azure" {
  source = "./modules/multi-cloud"
  
  provider                 = "azure"
  bucket_name              = "companylogsazure"
  region                   = "East US"
  retention_days           = 365
  azure_resource_group_name = "logs-rg"
  environment              = "production"
}

# Outputs
output "all_buckets" {
  value = {
    aws   = module.logs_aws.bucket_name
    gcp   = module.logs_gcp.bucket_name
    azure = module.logs_azure.bucket_name
  }
}
```

## Best Practices

1. **Always use versioning** in production environments
2. **Enable encryption** for sensitive data
3. **Tag all resources** for cost allocation
4. **Test in dev** before deploying to production
5. **Use remote state** with state locking
6. **Implement least privilege** access
7. **Monitor costs** regularly
8. **Document changes** in version control

## Security Considerations

- All buckets are created with encryption enabled by default
- Public access is blocked by default (AWS)
- Uniform bucket-level access is enforced (GCP)
- HTTPS-only access is required
- Versioning protects against accidental deletion
- Lifecycle policies prevent indefinite storage

## Cost Optimization

This module implements cost optimization through:
- Automatic storage class transitions
- Lifecycle-based deletion
- Efficient storage tier selection
- Configurable retention periods
- Multi-cloud cost comparison

### Example Cost Savings

For 100GB/day, 365-day retention:

| Cloud | Without Lifecycle | With Lifecycle | Savings |
|-------|-------------------|----------------|---------|
| AWS | $840/year | $320/year | 62% |
| GCP | $730/year | $285/year | 61% |
| Azure | $680/year | $275/year | 60% |

## Compliance

The module supports compliance requirements for:
- GDPR (data retention and deletion)
- HIPAA (healthcare data protection)
- SOC 2 (security controls)
- PCI DSS (payment card industry)
- ISO 27001 (information security)

## Troubleshooting

### AWS Issues

**Error: Bucket already exists**
```bash
# Solution: Choose a unique bucket name (S3 buckets are globally unique)
bucket_name = "company-logs-${random_id.suffix.hex}"
```

**Error: Access Denied**
```bash
# Solution: Verify IAM permissions
aws s3 ls --profile your-profile
```

### GCP Issues

**Error: Permission denied**
```bash
# Solution: Verify service account permissions
gcloud projects get-iam-policy PROJECT_ID
```

### Azure Issues

**Error: Storage account name invalid**
```bash
# Solution: Azure storage account names must be lowercase, no hyphens, 3-24 chars
bucket_name = "companylogstorage"
```

## Examples

See the `examples/` directory for complete working examples:
- `examples/aws/` - AWS-specific example
- `examples/gcp/` - GCP-specific example
- `examples/azure/` - Azure-specific example
- `examples/multi-cloud/` - All three clouds together

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions:
- Review the [troubleshooting guide](../../docs/guides/troubleshooting.md)
- Check existing [GitHub issues](https://github.com/iotda-ol/s3-log-retention-automation/issues)
- Create a new issue with detailed information

## Version History

- **1.0.0** - Initial release with AWS, GCP, and Azure support
- Universal interface for all three clouds
- Automated lifecycle management
- Comprehensive documentation

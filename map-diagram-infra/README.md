# Infrastructure Architecture Diagrams and Mappings

This directory contains comprehensive infrastructure architecture diagrams, component mappings, and multi-cloud resource documentation.

## Directory Structure

```
map-diagram-infra/
├── README.md                          # This file
├── diagrams/                          # Visual architecture diagrams
│   ├── aws/                          # AWS-specific diagrams
│   ├── gcp/                          # GCP-specific diagrams
│   ├── azure/                        # Azure-specific diagrams
│   └── multi-cloud/                  # Multi-cloud comparison diagrams
├── mappings/                          # Resource mappings between clouds
│   ├── storage-mapping.md            # Storage service mappings
│   ├── iam-mapping.md                # IAM/Identity mappings
│   ├── monitoring-mapping.md         # Monitoring service mappings
│   └── lifecycle-mapping.md          # Lifecycle policy mappings
├── components/                        # Component specifications
│   ├── storage/                      # Storage components
│   ├── iam/                          # IAM components
│   ├── monitoring/                   # Monitoring components
│   └── automation/                   # Automation components
└── templates/                         # Infrastructure templates
    ├── aws/                          # AWS CloudFormation/Terraform
    ├── gcp/                          # GCP Deployment Manager/Terraform
    └── azure/                        # Azure ARM/Terraform
```

## Multi-Cloud Architecture Overview

This infrastructure supports log retention automation across three major cloud providers:

### AWS (Amazon Web Services)
- **Storage**: S3 Buckets with Lifecycle Policies
- **Identity**: IAM Roles and Policies
- **Monitoring**: CloudWatch Metrics and Alarms
- **Automation**: Lambda Functions

### GCP (Google Cloud Platform)
- **Storage**: Cloud Storage Buckets with Lifecycle Rules
- **Identity**: Cloud IAM Roles and Service Accounts
- **Monitoring**: Cloud Monitoring (Stackdriver)
- **Automation**: Cloud Functions

### Azure (Microsoft Azure)
- **Storage**: Blob Storage with Lifecycle Management
- **Identity**: Azure AD and RBAC
- **Monitoring**: Azure Monitor
- **Automation**: Azure Functions

## Component Mappings

See the `mappings/` directory for detailed component mappings between cloud providers.

## Architecture Diagrams

All architecture diagrams are available in the `diagrams/` directory, organized by cloud provider.

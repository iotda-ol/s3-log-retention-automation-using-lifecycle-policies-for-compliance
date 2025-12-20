# S3 Log Retention Automation Using Lifecycle Policies for Compliance

[![Terraform](https://img.shields.io/badge/Terraform-1.0+-623CE4?logo=terraform)](https://www.terraform.io/)
[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python)](https://www.python.org/)
[![AWS](https://img.shields.io/badge/AWS-S3-FF9900?logo=amazon-aws)](https://aws.amazon.com/s3/)

## 📖 Overview

This repository provides a **comprehensive, production-ready solution** for automated log retention using Amazon S3 Lifecycle policies. The solution demonstrates best practices for compliance-driven log management, implementing automated deletion policies to meet regulatory requirements while minimizing operational overhead.

### Key Features

- 🔄 **Automated Lifecycle Management**: Logs automatically transition between storage classes and expire based on configured policies
- 🏗️ **Modular Terraform Infrastructure**: Highly reusable modules for S3, IAM, logging, and monitoring
- 🐍 **Python Utilities**: Comprehensive tooling for validation, automation, and monitoring
- 📊 **Cost Optimization**: Automatic transition to cheaper storage classes (Glacier, Deep Archive)
- 🔒 **Security Best Practices**: Encryption, access controls, and compliance-ready configurations
- 📈 **Monitoring & Alerting**: CloudWatch dashboards and alarms for operational visibility
- 📚 **Complete Documentation**: 100-step instruction manual from novice to expert

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Applications/Services                   │
└─────────────────┬───────────────────────────────────────────┘
                  │ Logs
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    S3 Log Bucket                             │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  Lifecycle Policy:                                   │    │
│  │  • Day 0-90:  S3 Standard                           │    │
│  │  • Day 90-365: Glacier                              │    │
│  │  • Day 365:    Automatic Deletion                   │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  Features:                                                   │
│  • Server-side encryption (SSE-S3/KMS)                      │
│  • Versioning enabled                                       │
│  • Block public access                                      │
│  • Access logging                                           │
└─────────────────┬───────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│              CloudWatch Monitoring                           │
│  • Size & object count metrics                              │
│  • Alarms for thresholds                                    │
│  • SNS notifications                                        │
│  • Custom dashboards                                        │
└─────────────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- AWS Account with appropriate permissions
- Terraform >= 1.0
- Python >= 3.8
- AWS CLI configured

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/iotda-ol/s3-log-retention-automation-using-lifecycle-policies-for-compliance.git
   cd s3-log-retention-automation-using-lifecycle-policies-for-compliance
   ```

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your environment**
   ```bash
   cd terraform/environments/dev
   cp terraform.tfvars.example terraform.tfvars
   # Edit terraform.tfvars with your settings
   ```

4. **Deploy infrastructure**
   ```bash
   # Using the deployment script
   ./scripts/deployment/deploy.sh -e dev
   
   # Or manually
   cd terraform/environments/dev
   terraform init
   terraform plan
   terraform apply
   ```

## 📁 Project Structure

```
s3-log-retention-automation/
├── INSTRUCTIONS.md                    # Complete 100-step manual
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── .gitignore                        # Git ignore rules
│
├── docs/                             # Documentation
│   ├── guides/                       # Step-by-step guides
│   │   ├── 01_novice_guide.md       # Steps 1-25
│   │   ├── 02_beginner_guide.md     # Steps 26-45
│   │   ├── 03_intermediate_guide.md # Steps 46-70
│   │   ├── 04_advanced_guide.md     # Steps 71-90
│   │   └── 05_expert_guide.md       # Steps 91-100
│   ├── architecture/                 # Architecture diagrams
│   └── api/                          # API documentation
│
├── terraform/                        # Infrastructure as Code
│   ├── main.tf                       # Root configuration
│   ├── variables.tf                  # Variable definitions
│   ├── outputs.tf                    # Output definitions
│   ├── versions.tf                   # Provider versions
│   │
│   ├── modules/                      # Reusable modules
│   │   ├── s3_bucket/               # S3 bucket module
│   │   ├── lifecycle_policy/        # Lifecycle policy module
│   │   ├── iam/                     # IAM roles and policies
│   │   ├── logging/                 # Logging configuration
│   │   └── monitoring/              # CloudWatch monitoring
│   │
│   └── environments/                 # Environment configs
│       ├── dev/                      # Development
│       ├── staging/                  # Staging
│       └── prod/                     # Production
│
├── python/                           # Python utilities
│   ├── utils/                        # Utility functions
│   │   ├── s3_utils.py              # S3 operations
│   │   └── cost_calculator.py       # Cost calculations
│   ├── validators/                   # Configuration validators
│   │   └── config_validator.py      # Validation logic
│   ├── automation/                   # Automation scripts
│   │   └── deploy_lifecycle.py      # Deployment automation
│   ├── monitoring/                   # Monitoring tools
│   │   └── metrics_collector.py     # Metrics collection
│   └── tests/                        # Unit tests
│
├── config/                           # Configuration files
│   ├── dev/                          # Dev configs
│   ├── staging/                      # Staging configs
│   └── prod/                         # Production configs
│
├── scripts/                          # Utility scripts
│   ├── deployment/                   # Deployment scripts
│   │   └── deploy.sh                # Main deployment script
│   ├── maintenance/                  # Maintenance scripts
│   └── validation/                   # Validation scripts
│       └── validate_deployment.sh   # Deployment validation
│
└── examples/                         # Usage examples
    ├── basic/                        # Basic examples
    └── advanced/                     # Advanced examples
```

## 🎯 Usage Examples

### Calculate Storage Costs

```bash
python python/utils/cost_calculator.py \
  --volume-gb 10 \
  --retention-days 365 \
  --transition-days 90
```

### Validate Configuration

```bash
python python/validators/config_validator.py \
  --bucket-name my-app-logs-dev \
  --retention-days 365 \
  --transition-days 90
```

### Collect Metrics

```bash
python python/monitoring/metrics_collector.py \
  --bucket my-app-logs-dev \
  --days 7 \
  --region us-east-1
```

### Deploy with Automation

```bash
python python/automation/deploy_lifecycle.py \
  --environment dev \
  --auto-approve
```

## 📚 Complete Documentation

For detailed instructions, see [INSTRUCTIONS.md](INSTRUCTIONS.md) which provides:

- **Steps 1-25**: Novice level (environment setup, basic concepts)
- **Steps 26-45**: Beginner level (basic Terraform implementation)
- **Steps 46-70**: Intermediate level (Python utilities, automation)
- **Steps 71-90**: Advanced level (production deployment, optimization)
- **Steps 91-100**: Expert level (advanced scenarios, continuous improvement)

## 🔧 Configuration

### Environment Variables

Create a `.env` file:

```bash
AWS_REGION=us-east-1
AWS_PROFILE=default
ENVIRONMENT=dev
```

### Terraform Variables

Key variables in `terraform.tfvars`:

```hcl
environment             = "dev"
bucket_name            = "my-app-logs-dev"
retention_days         = 365
transition_to_glacier_days = 90
enable_versioning      = true
enable_monitoring      = true
```

## 🔒 Security

- ✅ Encryption at rest (SSE-S3 or KMS)
- ✅ Encryption in transit (HTTPS only)
- ✅ Block all public access
- ✅ IAM least privilege policies
- ✅ Access logging enabled
- ✅ Versioning for data protection
- ✅ Optional Object Lock for compliance

## 💰 Cost Optimization

The solution implements multiple cost optimization strategies:

1. **Lifecycle Transitions**: Automatically move to cheaper storage classes
2. **Intelligent-Tiering**: Optional automatic cost optimization
3. **Expiration Policies**: Delete logs after retention period
4. **Cost Calculator**: Estimate and compare costs

Example savings with lifecycle policies:
- **Standard Only**: $82.80/year (10GB/day, 365 days)
- **With Lifecycle**: $31.90/year
- **Savings**: ~61%

## 📊 Monitoring

Built-in CloudWatch monitoring includes:

- Bucket size metrics
- Object count tracking
- Request metrics
- Custom dashboards
- Configurable alarms
- SNS notifications

## 🧪 Testing

```bash
# Run Python tests
cd python
pytest tests/

# Validate Terraform
./scripts/validation/validate_deployment.sh

# Test deployment (dry-run)
cd terraform/environments/dev
terraform plan
```

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:

- 📖 Check the [INSTRUCTIONS.md](INSTRUCTIONS.md) manual
- 🐛 Open an [issue](https://github.com/iotda-ol/s3-log-retention-automation-using-lifecycle-policies-for-compliance/issues)
- 📧 Contact the DevOps team

## 🎓 Learning Resources

- [AWS S3 Documentation](https://docs.aws.amazon.com/s3/)
- [Terraform AWS Provider](https://registry.terraform.io/providers/hashicorp/aws/latest/docs)
- [S3 Lifecycle Configuration](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)

## ⚡ Key Benefits

- **Compliance**: Meet regulatory retention requirements automatically
- **Cost Savings**: Reduce storage costs by 50-70% with lifecycle policies
- **Automation**: Zero manual intervention required
- **Scalability**: Handle any log volume
- **Security**: Enterprise-grade security controls
- **Observability**: Complete visibility into log retention

---

**Built with ❤️ for compliance and operational excellence**

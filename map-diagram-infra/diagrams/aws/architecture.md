# AWS Architecture Diagram - Log Retention Automation

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          AWS Cloud Environment                               │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────┐    │
│  │                    Application Layer                                │    │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐           │    │
│  │  │  EC2     │  │  Lambda  │  │   ECS    │  │  EKS     │           │    │
│  │  │ Instances│  │ Functions│  │  Tasks   │  │  Pods    │           │    │
│  │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘           │    │
│  │       │             │             │             │                   │    │
│  │       └─────────────┴─────────────┴─────────────┘                   │    │
│  │                           │                                          │    │
│  │                           │ Write Logs                               │    │
│  └───────────────────────────┼──────────────────────────────────────────┘    │
│                              │                                               │
│  ┌───────────────────────────▼──────────────────────────────────────────┐   │
│  │                    IAM Layer                                          │   │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────┐                │   │
│  │  │ Log Writer  │  │ Log Reader   │  │   Admin     │                │   │
│  │  │    Role     │  │     Role     │  │    Role     │                │   │
│  │  │ (PutObject) │  │ (GetObject)  │  │ (FullAccess)│                │   │
│  │  └─────────────┘  └──────────────┘  └─────────────┘                │   │
│  └────────────────────────────────────────────────────────────────────────┘   │
│                              │                                               │
│  ┌───────────────────────────▼──────────────────────────────────────────┐   │
│  │                   Storage Layer (S3)                                  │   │
│  │                                                                       │   │
│  │  ┌────────────────────────────────────────────────────────────────┐  │   │
│  │  │  Primary Log Bucket (my-app-logs-prod)                         │  │   │
│  │  │                                                                 │  │   │
│  │  │  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓   │  │   │
│  │  │  ┃ Lifecycle Policy Configuration                          ┃   │  │   │
│  │  │  ┃                                                          ┃   │  │   │
│  │  │  ┃  Day 0-30:    S3 Standard                              ┃   │  │   │
│  │  │  ┃  Day 30-90:   S3 Standard-IA (Infrequent Access)       ┃   │  │   │
│  │  │  ┃  Day 90-180:  S3 Glacier Instant Retrieval             ┃   │  │   │
│  │  │  ┃  Day 180-365: S3 Glacier Deep Archive                  ┃   │  │   │
│  │  │  ┃  Day 365+:    Automatic Deletion                        ┃   │  │   │
│  │  │  ┃                                                          ┃   │  │   │
│  │  │  ┃  Old Versions: Delete after 90 days                     ┃   │  │   │
│  │  │  ┃  Incomplete Multipart: Abort after 7 days               ┃   │  │   │
│  │  │  ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛   │  │   │
│  │  │                                                                 │  │   │
│  │  │  Security Features:                                             │  │   │
│  │  │  ✓ Versioning Enabled                                           │  │   │
│  │  │  ✓ Server-Side Encryption (SSE-S3/KMS)                         │  │   │
│  │  │  ✓ Block Public Access                                          │  │   │
│  │  │  ✓ Bucket Policy (Least Privilege)                             │  │   │
│  │  │  ✓ Access Logging Enabled                                       │  │   │
│  │  │  ✓ Object Lock (Optional - Compliance Mode)                    │  │   │
│  │  └────────────────┬────────────────────────────────────────────────┘  │   │
│  │                   │                                                   │   │
│  │                   │ Logs to                                          │   │
│  │                   ▼                                                   │   │
│  │  ┌────────────────────────────────────────────────────────────────┐  │   │
│  │  │  Access Log Bucket (my-app-logs-prod-access-logs)             │  │   │
│  │  │  • Stores S3 access logs                                       │  │   │
│  │  │  • 90-day retention                                            │  │   │
│  │  │  • Glacier transition after 30 days                            │  │   │
│  │  └────────────────────────────────────────────────────────────────┘  │   │
│  └───────────────────────────────────────────────────────────────────────┘   │
│                              │                                               │
│                              │ Metrics & Events                              │
│                              ▼                                               │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                   Monitoring Layer (CloudWatch)                      │    │
│  │                                                                      │    │
│  │  ┌──────────────────┐  ┌──────────────────┐  ┌─────────────────┐   │    │
│  │  │    Metrics       │  │     Alarms       │  │   Dashboards    │   │    │
│  │  │                  │  │                  │  │                 │   │    │
│  │  │ • BucketSize     │  │ • Size > 1TB    │  │ • Bucket Size   │   │    │
│  │  │ • ObjectCount    │  │ • Object > 1M   │  │ • Object Count  │   │    │
│  │  │ • 4xxErrors      │  │ • Error Rate    │  │ • Request Rate  │   │    │
│  │  │ • 5xxErrors      │  │                  │  │ • Cost Trends   │   │    │
│  │  │ • AllRequests    │  │                  │  │                 │   │    │
│  │  └──────────────────┘  └────────┬─────────┘  └─────────────────┘   │    │
│  │                                 │                                   │    │
│  └─────────────────────────────────┼───────────────────────────────────┘    │
│                                    │                                         │
│                                    │ Notifications                           │
│                                    ▼                                         │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                   Notification Layer (SNS)                           │    │
│  │                                                                      │    │
│  │  ┌───────────────────────────────────────────────────────────────┐  │    │
│  │  │  SNS Topic: log-retention-alerts                              │  │    │
│  │  │                                                                │  │    │
│  │  │  Subscribers:                                                  │  │    │
│  │  │  • Email: ops-team@example.com                                │  │    │
│  │  │  • Lambda: alert-processor                                    │  │    │
│  │  │  • SQS: alert-queue                                           │  │    │
│  │  └───────────────────────────────────────────────────────────────┘  │    │
│  └──────────────────────────────────────────────────────────────────────┘    │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐   │
│  │                   Automation Layer (Lambda)                           │   │
│  │                                                                       │   │
│  │  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────────┐    │   │
│  │  │ Policy Updater  │  │ Cost Analyzer   │  │ Compliance Check │    │   │
│  │  │   Function      │  │    Function     │  │     Function     │    │   │
│  │  └─────────────────┘  └─────────────────┘  └──────────────────┘    │   │
│  └──────────────────────────────────────────────────────────────────────┘   │
│                                                                              │
└──────────────────────────────────────────────────────────────────────────────┘
```

## Terraform Module Structure

```
terraform/modules/
├── s3_bucket/
│   ├── main.tf              # S3 bucket resource
│   ├── variables.tf         # Input variables
│   └── outputs.tf           # Bucket ARN, ID, etc.
│
├── lifecycle_policy/
│   ├── main.tf              # Lifecycle configuration
│   ├── variables.tf         # Retention periods
│   └── outputs.tf           # Policy ID
│
├── iam/
│   ├── main.tf              # IAM roles and policies
│   ├── variables.tf         # Role configurations
│   └── outputs.tf           # Role ARNs
│
├── logging/
│   ├── main.tf              # Access logging setup
│   ├── variables.tf         # Logging configuration
│   └── outputs.tf           # Log bucket info
│
└── monitoring/
    ├── main.tf              # CloudWatch resources
    ├── variables.tf         # Alarm thresholds
    └── outputs.tf           # SNS topic ARNs
```

## Data Flow

1. **Log Ingestion**: Applications write logs to S3 using IAM roles
2. **Storage**: Logs stored in S3 Standard initially
3. **Lifecycle Management**: S3 automatically transitions objects through storage classes
4. **Monitoring**: CloudWatch tracks bucket metrics
5. **Alerting**: CloudWatch Alarms trigger SNS notifications
6. **Access Logging**: S3 logs all access to separate bucket
7. **Compliance**: Object Lock ensures immutability (if enabled)

## Security Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Security Controls                         │
│                                                              │
│  ┌────────────────┐     ┌────────────────┐                 │
│  │  Encryption    │     │  Access Control │                 │
│  │                │     │                 │                 │
│  │ • SSE-S3       │     │ • IAM Policies  │                 │
│  │ • SSE-KMS      │     │ • Bucket Policy │                 │
│  │ • SSL/TLS      │     │ • ACLs          │                 │
│  └────────────────┘     │ • Block Public  │                 │
│                         └────────────────┘                  │
│  ┌────────────────┐     ┌────────────────┐                 │
│  │  Compliance    │     │  Monitoring     │                 │
│  │                │     │                 │                 │
│  │ • Versioning   │     │ • CloudTrail    │                 │
│  │ • Object Lock  │     │ • Access Logs   │                 │
│  │ • Lifecycle    │     │ • CloudWatch    │                 │
│  └────────────────┘     └────────────────┘                  │
└─────────────────────────────────────────────────────────────┘
```

## Cost Optimization Flow

```
Log Created (S3 Standard - $0.023/GB/month)
      │
      ├─ Day 30 ──> S3 Standard-IA ($0.0125/GB/month)
      │
      ├─ Day 90 ──> Glacier IR ($0.004/GB/month)
      │
      ├─ Day 180 ─> Glacier Deep Archive ($0.00099/GB/month)
      │
      └─ Day 365 ─> Delete (Compliance requirement met)
```

## Resource Tags

All resources are tagged with:
- `Project`: S3 Log Retention Automation
- `Environment`: dev/staging/prod
- `ManagedBy`: Terraform
- `CostCenter`: Engineering
- `Compliance`: GDPR/HIPAA/SOC2

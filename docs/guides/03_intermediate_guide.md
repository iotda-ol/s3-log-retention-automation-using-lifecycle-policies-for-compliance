# Intermediate Level Guide (Steps 46-70)
## Python Utilities, Automation, and Multi-Cloud Integration

### Step 46: Review Python Multi-Cloud Package Structure
- Explore `python/multi_cloud/` directory organization
- Understand the factory pattern implementation
- Review interface-based design
- Study provider-specific implementations

### Step 47: Install Multi-Cloud Python Dependencies
```bash
pip install boto3 google-cloud-storage azure-storage-blob
pip install click rich pyyaml requests
pip install pytest pytest-cov black pylint
```

### Step 48: Test Multi-Cloud Storage Interface
```python
from python.multi_cloud import CloudStorageFactory, CloudProvider

# Test AWS
aws = CloudStorageFactory.create(CloudProvider.AWS)
print("AWS Storage instance created")

# Test GCP
gcp = CloudStorageFactory.create(
    CloudProvider.GCP,
    project_id='my-project'
)
print("GCP Storage instance created")

# Test Azure
azure = CloudStorageFactory.create(
    CloudProvider.AZURE,
    subscription_id='my-subscription-id'
)
print("Azure Storage instance created")
```

### Step 49: Create Bucket Using Python CLI
```bash
# AWS
python app/cli/main.py bucket create \
  --provider aws \
  --name my-app-logs-dev \
  --region us-east-1 \
  --tag Environment=dev \
  --tag Project=LogRetention

# GCP
python app/cli/main.py bucket create \
  --provider gcp \
  --name my-app-logs-dev-gcp \
  --region US

# Azure
python app/cli/main.py bucket create \
  --provider azure \
  --name myapplogsdev
```

### Step 50: Review S3 Utility Functions
- Navigate to `python/utils/s3_utils.py`
- Review upload, download, list functions
- Understand boto3 integration
- Test utility functions

### Step 51: Test Multi-Cloud Upload
```bash
# Create a sample log file
echo "Sample log entry" > /tmp/test-log.txt

# Upload to AWS
python app/cli/main.py object upload \
  --provider aws \
  --bucket my-app-logs-dev \
  --key logs/2024/01/test.log \
  --file /tmp/test-log.txt

# Upload to GCP
python app/cli/main.py object upload \
  --provider gcp \
  --bucket my-app-logs-dev-gcp \
  --key logs/2024/01/test.log \
  --file /tmp/test-log.txt
```

### Step 52: Set Lifecycle Policies Across Clouds
```bash
# AWS - Full lifecycle with multiple transitions
python app/cli/main.py lifecycle set \
  --provider aws \
  --bucket my-app-logs-dev \
  --retention-days 365 \
  --transition 30:STANDARD_IA \
  --transition 90:GLACIER_IR \
  --transition 180:DEEP_ARCHIVE

# GCP - Transitions to archive
python app/cli/main.py lifecycle set \
  --provider gcp \
  --bucket my-app-logs-dev-gcp \
  --retention-days 365 \
  --transition 30:NEARLINE \
  --transition 90:COLDLINE \
  --transition 180:ARCHIVE

# Azure - Cool and Archive tiers
python app/cli/main.py lifecycle set \
  --provider azure \
  --bucket myapplogsdev \
  --retention-days 365 \
  --transition 30:Cool \
  --transition 90:Archive
```

### Step 53: Create Configuration File
```yaml
# config/dev/log-retention-config.yaml
provider: aws
region: us-east-1
bucket_name: my-app-logs-dev
retention_days: 90

transition_tiers:
  - days: 30
    storage_class: STANDARD_IA
  - days: 60
    storage_class: GLACIER_IR

tags:
  Environment: dev
  Project: LogRetention
  ManagedBy: Python
  CostCenter: Engineering
```

### Step 54: Load Configuration in Python
```python
from python.multi_cloud import CloudStorageFactory

# Load from YAML config
storage = CloudStorageFactory.create_from_config('config/dev/log-retention-config.yaml')

# Create bucket with config settings
result = storage.create_bucket(...)
```

### Step 55: Implement Cost Calculator for Multi-Cloud
```python
# python/utils/multi_cloud_cost_calculator.py
class MultiCloudCostCalculator:
    def calculate_monthly_cost(self, provider, volume_gb, retention_days):
        """Calculate storage cost across clouds"""
        if provider == 'aws':
            return self._calculate_aws_cost(volume_gb, retention_days)
        elif provider == 'gcp':
            return self._calculate_gcp_cost(volume_gb, retention_days)
        elif provider == 'azure':
            return self._calculate_azure_cost(volume_gb, retention_days)
    
    def compare_costs(self, volume_gb, retention_days):
        """Compare costs across all clouds"""
        return {
            'aws': self.calculate_monthly_cost('aws', volume_gb, retention_days),
            'gcp': self.calculate_monthly_cost('gcp', volume_gb, retention_days),
            'azure': self.calculate_monthly_cost('azure', volume_gb, retention_days)
        }
```

### Step 56: Review Automation Scripts
- Navigate to `python/automation/`
- Review `deploy_lifecycle.py`
- Understand multi-cloud deployment automation
- Study error handling and rollback mechanisms

### Step 57: Deploy to Multiple Clouds Simultaneously
```python
# python/automation/multi_cloud_deploy.py
from python.multi_cloud import CloudStorageFactory, CloudProvider

def deploy_to_all_clouds(bucket_config):
    providers = [CloudProvider.AWS, CloudProvider.GCP, CloudProvider.AZURE]
    results = {}
    
    for provider in providers:
        try:
            storage = CloudStorageFactory.create(provider, **bucket_config[provider.value])
            result = storage.create_bucket(**bucket_config['common'])
            results[provider.value] = {'success': True, 'data': result}
        except Exception as e:
            results[provider.value] = {'success': False, 'error': str(e)}
    
    return results
```

### Step 58: Implement Monitoring Across Clouds
```python
# Get metrics from all clouds
from python.multi_cloud import CloudStorageFactory, CloudProvider

def get_all_metrics(bucket_names):
    metrics = {}
    
    for provider in CloudProvider:
        storage = CloudStorageFactory.create(provider)
        metrics[provider.value] = storage.get_bucket_metrics(
            bucket_name=bucket_names[provider.value],
            days=7
        )
    
    return metrics
```

### Step 59: Create Unified Dashboard
- Aggregate metrics from AWS CloudWatch, GCP Cloud Monitoring, Azure Monitor
- Display in unified format
- Compare storage usage across clouds
- Identify cost optimization opportunities

### Step 60: Test Terraform Multi-Cloud Module
```hcl
# terraform/environments/dev/main.tf
module "aws_logs" {
  source = "../../modules/multi-cloud"
  
  provider      = "aws"
  bucket_name   = "my-logs-aws-dev"
  region        = "us-east-1"
  retention_days = 90
  environment   = "dev"
}

module "gcp_logs" {
  source = "../../modules/multi-cloud"
  
  provider       = "gcp"
  bucket_name    = "my-logs-gcp-dev"
  region         = "US"
  retention_days = 90
  gcp_project_id = var.gcp_project_id
  environment    = "dev"
}
```

### Steps 61-70: Advanced Multi-Cloud Operations

#### Step 61: Implement Cross-Cloud Replication
- Set up replication from AWS to GCP for DR
- Configure Azure as tertiary backup
- Test failover scenarios

#### Step 62: Create Multi-Cloud Backup Strategy
- Primary: AWS S3 (hot data)
- Secondary: GCP Cloud Storage (warm data)
- Tertiary: Azure Blob Storage (cold archive)

#### Step 63: Implement Cloud-Agnostic Log Ingestion
```python
class UniversalLogIngester:
    def ingest_log(self, log_data, metadata):
        # Determine best cloud based on cost/latency
        target_cloud = self.select_optimal_cloud(metadata)
        storage = CloudStorageFactory.create(target_cloud)
        storage.upload_object(...)
```

#### Step 64: Set Up Cloud Cost Alerts
- Configure budget alerts in AWS Budgets
- Set up billing alerts in GCP
- Configure Azure Cost Management alerts

#### Step 65: Implement Compliance Scanning
```python
def scan_compliance(provider, bucket_name):
    storage = CloudStorageFactory.create(provider)
    
    # Check encryption
    # Check versioning
    # Check lifecycle policies
    # Check access controls
    # Generate compliance report
```

#### Step 66: Create Multi-Cloud Migration Tool
```python
def migrate_objects(source_provider, dest_provider, bucket_names):
    source = CloudStorageFactory.create(source_provider)
    dest = CloudStorageFactory.create(dest_provider)
    
    objects = source.list_objects(bucket_names['source'])
    for obj in objects:
        data = source.download_object(bucket_names['source'], obj['key'])
        dest.upload_object(bucket_names['dest'], obj['key'], data)
```

#### Step 67: Implement Multi-Cloud Disaster Recovery
- Document RTO (Recovery Time Objective): 4 hours
- Document RPO (Recovery Point Objective): 1 hour
- Test failover from AWS to GCP
- Test failback procedures

#### Step 68: Optimize Multi-Cloud Networking
- Set up AWS Direct Connect
- Configure GCP Cloud Interconnect
- Set up Azure ExpressRoute
- Compare latency and costs

#### Step 69: Create Multi-Cloud Security Framework
- Implement consistent encryption across clouds
- Unified IAM/RBAC policies
- Cross-cloud audit logging
- Security posture assessment

#### Step 70: Document Multi-Cloud Architecture
- Create architecture decision records (ADRs)
- Document cloud selection criteria
- Maintain runbooks for each cloud
- Create troubleshooting guides

## Multi-Cloud Best Practices

### Cost Optimization
1. Use cheapest cloud for each workload type
2. Leverage spot/preemptible instances
3. Right-size resources
4. Use reserved capacity where applicable
5. Regular cost reviews

### Security
1. Encrypt data at rest and in transit
2. Implement least privilege access
3. Regular security audits
4. Automated compliance scanning
5. Multi-factor authentication everywhere

### Reliability
1. Multi-region deployments
2. Cross-cloud backup
3. Automated failover
4. Regular DR testing
5. Monitoring and alerting

### Operational Excellence
1. Infrastructure as Code (Terraform)
2. Automated deployments
3. Centralized logging
4. Unified monitoring
5. Regular reviews and improvements

## Next Steps
- Proceed to Advanced Level (Steps 71-90)
- Implement production deployments
- Set up CI/CD pipelines
- Advanced cost optimization

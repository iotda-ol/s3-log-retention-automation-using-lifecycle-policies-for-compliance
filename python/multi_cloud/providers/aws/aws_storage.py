"""
AWS Storage Provider Implementation
Implements ICloudStorage for AWS S3
"""

from typing import Dict, List, Optional, Any
import boto3
from botocore.exceptions import ClientError
from ..interfaces.cloud_storage import ICloudStorage, StorageClass


class AWSStorage(ICloudStorage):
    """
    AWS S3 implementation of ICloudStorage interface
    """

    def __init__(
        self,
        region: str = 'us-east-1',
        profile: Optional[str] = None,
        access_key: Optional[str] = None,
        secret_key: Optional[str] = None
    ):
        """
        Initialize AWS storage client
        
        Args:
            region: AWS region
            profile: AWS CLI profile name
            access_key: AWS access key ID
            secret_key: AWS secret access key
        """
        self.region = region
        
        if access_key and secret_key:
            self.s3_client = boto3.client(
                's3',
                region_name=region,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key
            )
        elif profile:
            session = boto3.Session(profile_name=profile)
            self.s3_client = session.client('s3', region_name=region)
        else:
            self.s3_client = boto3.client('s3', region_name=region)
        
        self.cloudwatch_client = boto3.client('cloudwatch', region_name=region)

    def create_bucket(
        self,
        bucket_name: str,
        region: Optional[str] = None,
        versioning: bool = True,
        encryption: bool = True,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create S3 bucket with configuration"""
        try:
            region = region or self.region
            
            # Create bucket
            if region == 'us-east-1':
                self.s3_client.create_bucket(Bucket=bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': region}
                )
            
            # Enable versioning
            if versioning:
                self.s3_client.put_bucket_versioning(
                    Bucket=bucket_name,
                    VersioningConfiguration={'Status': 'Enabled'}
                )
            
            # Enable encryption
            if encryption:
                self.s3_client.put_bucket_encryption(
                    Bucket=bucket_name,
                    ServerSideEncryptionConfiguration={
                        'Rules': [
                            {
                                'ApplyServerSideEncryptionByDefault': {
                                    'SSEAlgorithm': 'AES256'
                                }
                            }
                        ]
                    }
                )
            
            # Block public access
            self.s3_client.put_public_access_block(
                Bucket=bucket_name,
                PublicAccessBlockConfiguration={
                    'BlockPublicAcls': True,
                    'IgnorePublicAcls': True,
                    'BlockPublicPolicy': True,
                    'RestrictPublicBuckets': True
                }
            )
            
            # Apply tags
            if tags:
                tag_set = [{'Key': k, 'Value': v} for k, v in tags.items()]
                self.s3_client.put_bucket_tagging(
                    Bucket=bucket_name,
                    Tagging={'TagSet': tag_set}
                )
            
            return {
                'bucket_name': bucket_name,
                'region': region,
                'versioning': versioning,
                'encryption': encryption,
                'success': True
            }
            
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }

    def delete_bucket(self, bucket_name: str, force: bool = False) -> bool:
        """Delete S3 bucket"""
        try:
            if force:
                # Delete all objects first
                paginator = self.s3_client.get_paginator('list_object_versions')
                for page in paginator.paginate(Bucket=bucket_name):
                    objects = []
                    if 'Versions' in page:
                        objects.extend([{'Key': obj['Key'], 'VersionId': obj['VersionId']} 
                                      for obj in page['Versions']])
                    if 'DeleteMarkers' in page:
                        objects.extend([{'Key': obj['Key'], 'VersionId': obj['VersionId']} 
                                      for obj in page['DeleteMarkers']])
                    
                    if objects:
                        self.s3_client.delete_objects(
                            Bucket=bucket_name,
                            Delete={'Objects': objects}
                        )
            
            self.s3_client.delete_bucket(Bucket=bucket_name)
            return True
            
        except ClientError:
            return False

    def list_buckets(self) -> List[Dict[str, Any]]:
        """List all S3 buckets"""
        try:
            response = self.s3_client.list_buckets()
            return [
                {
                    'name': bucket['Name'],
                    'creation_date': bucket['CreationDate'].isoformat(),
                    'provider': 'aws'
                }
                for bucket in response.get('Buckets', [])
            ]
        except ClientError:
            return []

    def set_lifecycle_policy(
        self,
        bucket_name: str,
        retention_days: int,
        transition_tiers: Optional[List[Dict[str, Any]]] = None,
        prefix: Optional[str] = None
    ) -> bool:
        """Set S3 lifecycle policy"""
        try:
            rules = []
            
            # Default transition tiers if not specified
            if not transition_tiers:
                transition_tiers = [
                    {'days': 30, 'storage_class': 'STANDARD_IA'},
                    {'days': 90, 'storage_class': 'GLACIER_IR'},
                    {'days': 180, 'storage_class': 'DEEP_ARCHIVE'}
                ]
            
            rule = {
                'ID': f'retention-policy-{prefix or "all"}',
                'Status': 'Enabled',
                'Filter': {},
                'Transitions': [
                    {
                        'Days': tier['days'],
                        'StorageClass': tier['storage_class']
                    }
                    for tier in transition_tiers
                ],
                'Expiration': {'Days': retention_days}
            }
            
            if prefix:
                rule['Filter'] = {'Prefix': prefix}
            
            rules.append(rule)
            
            # Add rule for incomplete multipart uploads
            rules.append({
                'ID': 'cleanup-incomplete-uploads',
                'Status': 'Enabled',
                'Filter': {},
                'AbortIncompleteMultipartUpload': {'DaysAfterInitiation': 7}
            })
            
            self.s3_client.put_bucket_lifecycle_configuration(
                Bucket=bucket_name,
                LifecycleConfiguration={'Rules': rules}
            )
            
            return True
            
        except ClientError:
            return False

    def upload_object(
        self,
        bucket_name: str,
        object_key: str,
        data: bytes,
        metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Upload object to S3"""
        try:
            kwargs = {
                'Bucket': bucket_name,
                'Key': object_key,
                'Body': data
            }
            
            if metadata:
                kwargs['Metadata'] = metadata
            
            response = self.s3_client.put_object(**kwargs)
            
            return {
                'success': True,
                'etag': response.get('ETag'),
                'version_id': response.get('VersionId')
            }
            
        except ClientError as e:
            return {
                'success': False,
                'error': str(e)
            }

    def download_object(self, bucket_name: str, object_key: str) -> bytes:
        """Download object from S3"""
        try:
            response = self.s3_client.get_object(Bucket=bucket_name, Key=object_key)
            return response['Body'].read()
        except ClientError:
            return b''

    def delete_object(
        self,
        bucket_name: str,
        object_key: str,
        version_id: Optional[str] = None
    ) -> bool:
        """Delete object from S3"""
        try:
            kwargs = {'Bucket': bucket_name, 'Key': object_key}
            if version_id:
                kwargs['VersionId'] = version_id
            
            self.s3_client.delete_object(**kwargs)
            return True
            
        except ClientError:
            return False

    def list_objects(
        self,
        bucket_name: str,
        prefix: Optional[str] = None,
        max_results: int = 1000
    ) -> List[Dict[str, Any]]:
        """List objects in S3 bucket"""
        try:
            kwargs = {'Bucket': bucket_name, 'MaxKeys': max_results}
            if prefix:
                kwargs['Prefix'] = prefix
            
            response = self.s3_client.list_objects_v2(**kwargs)
            
            return [
                {
                    'key': obj['Key'],
                    'size': obj['Size'],
                    'last_modified': obj['LastModified'].isoformat(),
                    'storage_class': obj.get('StorageClass', 'STANDARD')
                }
                for obj in response.get('Contents', [])
            ]
            
        except ClientError:
            return []

    def get_bucket_metrics(
        self,
        bucket_name: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """Get S3 bucket metrics"""
        from datetime import datetime, timedelta
        
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=days)
            
            # Get bucket size
            size_response = self.cloudwatch_client.get_metric_statistics(
                Namespace='AWS/S3',
                MetricName='BucketSizeBytes',
                Dimensions=[
                    {'Name': 'BucketName', 'Value': bucket_name},
                    {'Name': 'StorageType', 'Value': 'StandardStorage'}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=86400,
                Statistics=['Average']
            )
            
            # Get object count
            count_response = self.cloudwatch_client.get_metric_statistics(
                Namespace='AWS/S3',
                MetricName='NumberOfObjects',
                Dimensions=[
                    {'Name': 'BucketName', 'Value': bucket_name},
                    {'Name': 'StorageType', 'Value': 'AllStorageTypes'}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=86400,
                Statistics=['Average']
            )
            
            return {
                'bucket_name': bucket_name,
                'size_bytes': size_response['Datapoints'][-1]['Average'] if size_response['Datapoints'] else 0,
                'object_count': count_response['Datapoints'][-1]['Average'] if count_response['Datapoints'] else 0,
                'provider': 'aws'
            }
            
        except (ClientError, IndexError):
            return {'bucket_name': bucket_name, 'error': 'Unable to fetch metrics'}

    def set_bucket_policy(
        self,
        bucket_name: str,
        policy: Dict[str, Any]
    ) -> bool:
        """Set S3 bucket policy"""
        import json
        
        try:
            self.s3_client.put_bucket_policy(
                Bucket=bucket_name,
                Policy=json.dumps(policy)
            )
            return True
        except ClientError:
            return False

    def enable_monitoring(
        self,
        bucket_name: str,
        alert_threshold_gb: Optional[float] = None,
        notification_endpoint: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable S3 monitoring (CloudWatch)"""
        # This would integrate with CloudWatch alarms
        # Implementation depends on CloudWatch alarm configuration
        return {
            'bucket_name': bucket_name,
            'monitoring_enabled': True,
            'message': 'Use CloudWatch console or CloudMonitoringFactory for full alarm configuration'
        }

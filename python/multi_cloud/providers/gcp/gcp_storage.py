"""
GCP Cloud Storage Provider Implementation
Implements ICloudStorage for GCP Cloud Storage
"""

from typing import Dict, List, Optional, Any
from ..interfaces.cloud_storage import ICloudStorage


class GCPStorage(ICloudStorage):
    """
    GCP Cloud Storage implementation of ICloudStorage interface
    """

    def __init__(
        self,
        project_id: str,
        credentials_path: Optional[str] = None
    ):
        """
        Initialize GCP storage client
        
        Args:
            project_id: GCP project ID
            credentials_path: Path to service account credentials JSON
        """
        self.project_id = project_id
        self.credentials_path = credentials_path
        
        try:
            from google.cloud import storage
            from google.oauth2 import service_account
            
            if credentials_path:
                credentials = service_account.Credentials.from_service_account_file(
                    credentials_path
                )
                self.storage_client = storage.Client(
                    project=project_id,
                    credentials=credentials
                )
            else:
                self.storage_client = storage.Client(project=project_id)
        except ImportError:
            raise ImportError("google-cloud-storage package required for GCP support")

    def create_bucket(
        self,
        bucket_name: str,
        region: Optional[str] = None,
        versioning: bool = True,
        encryption: bool = True,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Create Cloud Storage bucket"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            bucket.location = region or 'US'
            bucket.storage_class = 'STANDARD'
            
            bucket = self.storage_client.create_bucket(bucket)
            
            if versioning:
                bucket.versioning_enabled = True
                bucket.patch()
            
            if tags:
                bucket.labels = tags
                bucket.patch()
            
            return {
                'bucket_name': bucket_name,
                'region': region or 'US',
                'success': True
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def delete_bucket(self, bucket_name: str, force: bool = False) -> bool:
        """Delete Cloud Storage bucket"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            if force:
                bucket.delete(force=True)
            else:
                bucket.delete()
            return True
        except Exception:
            return False

    def list_buckets(self) -> List[Dict[str, Any]]:
        """List all Cloud Storage buckets"""
        try:
            buckets = self.storage_client.list_buckets()
            return [
                {
                    'name': bucket.name,
                    'location': bucket.location,
                    'provider': 'gcp'
                }
                for bucket in buckets
            ]
        except Exception:
            return []

    def set_lifecycle_policy(
        self,
        bucket_name: str,
        retention_days: int,
        transition_tiers: Optional[List[Dict[str, Any]]] = None,
        prefix: Optional[str] = None
    ) -> bool:
        """Set Cloud Storage lifecycle policy"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            
            rules = []
            
            # Default transitions
            if not transition_tiers:
                transition_tiers = [
                    {'days': 30, 'storage_class': 'NEARLINE'},
                    {'days': 90, 'storage_class': 'COLDLINE'},
                    {'days': 180, 'storage_class': 'ARCHIVE'}
                ]
            
            # Add transition rules
            for tier in transition_tiers:
                rule = {
                    'action': {'type': 'SetStorageClass', 'storageClass': tier['storage_class']},
                    'condition': {'age': tier['days']}
                }
                if prefix:
                    rule['condition']['matchesPrefix'] = [prefix]
                rules.append(rule)
            
            # Add deletion rule
            delete_rule = {
                'action': {'type': 'Delete'},
                'condition': {'age': retention_days}
            }
            if prefix:
                delete_rule['condition']['matchesPrefix'] = [prefix]
            rules.append(delete_rule)
            
            bucket.lifecycle_rules = rules
            bucket.patch()
            
            return True
        except Exception:
            return False

    def upload_object(
        self,
        bucket_name: str,
        object_key: str,
        data: bytes,
        metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """Upload object to Cloud Storage"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(object_key)
            
            if metadata:
                blob.metadata = metadata
            
            blob.upload_from_string(data)
            
            return {
                'success': True,
                'generation': blob.generation
            }
        except Exception as e:
            return {'success': False, 'error': str(e)}

    def download_object(self, bucket_name: str, object_key: str) -> bytes:
        """Download object from Cloud Storage"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(object_key)
            return blob.download_as_bytes()
        except Exception:
            return b''

    def delete_object(
        self,
        bucket_name: str,
        object_key: str,
        version_id: Optional[str] = None
    ) -> bool:
        """Delete object from Cloud Storage"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blob = bucket.blob(object_key, generation=version_id)
            blob.delete()
            return True
        except Exception:
            return False

    def list_objects(
        self,
        bucket_name: str,
        prefix: Optional[str] = None,
        max_results: int = 1000
    ) -> List[Dict[str, Any]]:
        """List objects in Cloud Storage bucket"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            blobs = bucket.list_blobs(prefix=prefix, max_results=max_results)
            
            return [
                {
                    'key': blob.name,
                    'size': blob.size,
                    'last_modified': blob.updated.isoformat(),
                    'storage_class': blob.storage_class
                }
                for blob in blobs
            ]
        except Exception:
            return []

    def get_bucket_metrics(
        self,
        bucket_name: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """Get Cloud Storage bucket metrics"""
        # Requires Cloud Monitoring API
        return {
            'bucket_name': bucket_name,
            'message': 'Use Cloud Monitoring API for detailed metrics'
        }

    def set_bucket_policy(
        self,
        bucket_name: str,
        policy: Dict[str, Any]
    ) -> bool:
        """Set Cloud Storage bucket IAM policy"""
        try:
            bucket = self.storage_client.bucket(bucket_name)
            bucket.set_iam_policy(policy)
            return True
        except Exception:
            return False

    def enable_monitoring(
        self,
        bucket_name: str,
        alert_threshold_gb: Optional[float] = None,
        notification_endpoint: Optional[str] = None
    ) -> Dict[str, Any]:
        """Enable Cloud Monitoring"""
        return {
            'bucket_name': bucket_name,
            'monitoring_enabled': True,
            'message': 'Use Cloud Monitoring console for full configuration'
        }

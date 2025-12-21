"""
Multi-Cloud Storage Interface
Provides a unified interface for cloud storage operations across AWS, GCP, and Azure
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from enum import Enum


class CloudProvider(Enum):
    """Supported cloud providers"""
    AWS = "aws"
    GCP = "gcp"
    AZURE = "azure"


class StorageClass(Enum):
    """Universal storage class mapping"""
    STANDARD = "standard"
    INFREQUENT_ACCESS = "infrequent_access"
    ARCHIVE_INSTANT = "archive_instant"
    ARCHIVE_DEEP = "archive_deep"


class ICloudStorage(ABC):
    """
    Abstract interface for cloud storage operations
    All cloud providers must implement this interface
    """

    @abstractmethod
    def create_bucket(
        self,
        bucket_name: str,
        region: Optional[str] = None,
        versioning: bool = True,
        encryption: bool = True,
        tags: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Create a storage bucket/container
        
        Args:
            bucket_name: Name of the bucket
            region: Cloud region (provider-specific)
            versioning: Enable versioning
            encryption: Enable encryption
            tags: Resource tags
            
        Returns:
            Dict with bucket information
        """
        pass

    @abstractmethod
    def delete_bucket(self, bucket_name: str, force: bool = False) -> bool:
        """
        Delete a storage bucket/container
        
        Args:
            bucket_name: Name of the bucket
            force: Force delete even if not empty
            
        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def list_buckets(self) -> List[Dict[str, Any]]:
        """
        List all buckets/containers
        
        Returns:
            List of bucket information dictionaries
        """
        pass

    @abstractmethod
    def set_lifecycle_policy(
        self,
        bucket_name: str,
        retention_days: int,
        transition_tiers: Optional[List[Dict[str, Any]]] = None,
        prefix: Optional[str] = None
    ) -> bool:
        """
        Set lifecycle policy for automatic retention management
        
        Args:
            bucket_name: Name of the bucket
            retention_days: Total retention period before deletion
            transition_tiers: List of storage class transitions
            prefix: Object prefix filter
            
        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def upload_object(
        self,
        bucket_name: str,
        object_key: str,
        data: bytes,
        metadata: Optional[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        """
        Upload an object to storage
        
        Args:
            bucket_name: Name of the bucket
            object_key: Object key/path
            data: Object data
            metadata: Object metadata
            
        Returns:
            Dict with upload information
        """
        pass

    @abstractmethod
    def download_object(
        self,
        bucket_name: str,
        object_key: str
    ) -> bytes:
        """
        Download an object from storage
        
        Args:
            bucket_name: Name of the bucket
            object_key: Object key/path
            
        Returns:
            Object data as bytes
        """
        pass

    @abstractmethod
    def delete_object(
        self,
        bucket_name: str,
        object_key: str,
        version_id: Optional[str] = None
    ) -> bool:
        """
        Delete an object from storage
        
        Args:
            bucket_name: Name of the bucket
            object_key: Object key/path
            version_id: Specific version to delete
            
        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def list_objects(
        self,
        bucket_name: str,
        prefix: Optional[str] = None,
        max_results: int = 1000
    ) -> List[Dict[str, Any]]:
        """
        List objects in a bucket
        
        Args:
            bucket_name: Name of the bucket
            prefix: Filter by prefix
            max_results: Maximum number of results
            
        Returns:
            List of object information dictionaries
        """
        pass

    @abstractmethod
    def get_bucket_metrics(
        self,
        bucket_name: str,
        days: int = 7
    ) -> Dict[str, Any]:
        """
        Get bucket metrics (size, object count, etc.)
        
        Args:
            bucket_name: Name of the bucket
            days: Number of days of metrics
            
        Returns:
            Dict with metrics data
        """
        pass

    @abstractmethod
    def set_bucket_policy(
        self,
        bucket_name: str,
        policy: Dict[str, Any]
    ) -> bool:
        """
        Set access policy for bucket
        
        Args:
            bucket_name: Name of the bucket
            policy: Policy document (provider-specific format)
            
        Returns:
            True if successful
        """
        pass

    @abstractmethod
    def enable_monitoring(
        self,
        bucket_name: str,
        alert_threshold_gb: Optional[float] = None,
        notification_endpoint: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Enable monitoring and alerting for bucket
        
        Args:
            bucket_name: Name of the bucket
            alert_threshold_gb: Size threshold for alerts
            notification_endpoint: Email or webhook endpoint
            
        Returns:
            Dict with monitoring configuration
        """
        pass


class ICloudMonitoring(ABC):
    """
    Abstract interface for cloud monitoring operations
    """

    @abstractmethod
    def create_metric_alarm(
        self,
        alarm_name: str,
        metric_name: str,
        threshold: float,
        comparison_operator: str,
        evaluation_periods: int,
        notification_endpoint: str
    ) -> Dict[str, Any]:
        """
        Create a metric-based alarm
        """
        pass

    @abstractmethod
    def create_dashboard(
        self,
        dashboard_name: str,
        widgets: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create a monitoring dashboard
        """
        pass

    @abstractmethod
    def get_metrics(
        self,
        metric_name: str,
        resource_id: str,
        start_time: str,
        end_time: str
    ) -> List[Dict[str, Any]]:
        """
        Retrieve metric data
        """
        pass


class ICloudIAM(ABC):
    """
    Abstract interface for cloud IAM operations
    """

    @abstractmethod
    def create_service_identity(
        self,
        identity_name: str,
        description: str
    ) -> Dict[str, Any]:
        """
        Create a service identity (role/service account/managed identity)
        """
        pass

    @abstractmethod
    def attach_policy(
        self,
        identity_name: str,
        permissions: List[str],
        resource_arn: str
    ) -> bool:
        """
        Attach permissions to an identity
        """
        pass

    @abstractmethod
    def create_access_key(
        self,
        identity_name: str
    ) -> Dict[str, str]:
        """
        Create access credentials for an identity
        """
        pass

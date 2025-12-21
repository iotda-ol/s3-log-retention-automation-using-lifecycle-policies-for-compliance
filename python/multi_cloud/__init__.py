"""
Multi-Cloud Storage Package
Provides unified interface for AWS, GCP, and Azure storage operations
"""

from .interfaces.cloud_storage import (
    ICloudStorage,
    ICloudMonitoring,
    ICloudIAM,
    CloudProvider,
    StorageClass
)

from .factories.cloud_factory import (
    CloudStorageFactory,
    CloudMonitoringFactory,
    CloudIAMFactory
)

__version__ = "1.0.0"
__author__ = "DevOps Team"

__all__ = [
    'ICloudStorage',
    'ICloudMonitoring',
    'ICloudIAM',
    'CloudProvider',
    'StorageClass',
    'CloudStorageFactory',
    'CloudMonitoringFactory',
    'CloudIAMFactory'
]

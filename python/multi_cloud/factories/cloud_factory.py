"""
Multi-Cloud Factory
Creates cloud provider instances based on configuration
"""

from typing import Optional
from .interfaces.cloud_storage import (
    ICloudStorage,
    ICloudMonitoring,
    ICloudIAM,
    CloudProvider
)
from .providers.aws.aws_storage import AWSStorage
from .providers.gcp.gcp_storage import GCPStorage
from .providers.azure.azure_storage import AzureStorage


class CloudStorageFactory:
    """
    Factory class for creating cloud storage provider instances
    """

    @staticmethod
    def create(
        provider: CloudProvider,
        **kwargs
    ) -> ICloudStorage:
        """
        Create a cloud storage provider instance
        
        Args:
            provider: Cloud provider enum
            **kwargs: Provider-specific configuration
                AWS: region, profile, access_key, secret_key
                GCP: project_id, credentials_path
                Azure: subscription_id, tenant_id, client_id, client_secret
                
        Returns:
            ICloudStorage implementation for the specified provider
            
        Raises:
            ValueError: If provider is not supported
        """
        if provider == CloudProvider.AWS:
            return AWSStorage(
                region=kwargs.get('region', 'us-east-1'),
                profile=kwargs.get('profile'),
                access_key=kwargs.get('access_key'),
                secret_key=kwargs.get('secret_key')
            )
        
        elif provider == CloudProvider.GCP:
            return GCPStorage(
                project_id=kwargs.get('project_id'),
                credentials_path=kwargs.get('credentials_path')
            )
        
        elif provider == CloudProvider.AZURE:
            return AzureStorage(
                subscription_id=kwargs.get('subscription_id'),
                tenant_id=kwargs.get('tenant_id'),
                client_id=kwargs.get('client_id'),
                client_secret=kwargs.get('client_secret')
            )
        
        else:
            raise ValueError(f"Unsupported cloud provider: {provider}")

    @staticmethod
    def create_from_config(config_path: str) -> ICloudStorage:
        """
        Create a cloud storage provider instance from configuration file
        
        Args:
            config_path: Path to configuration file (YAML or JSON)
            
        Returns:
            ICloudStorage implementation based on configuration
        """
        import yaml
        import json
        from pathlib import Path
        
        config_file = Path(config_path)
        
        if config_file.suffix in ['.yaml', '.yml']:
            with open(config_file, 'r') as f:
                config = yaml.safe_load(f)
        elif config_file.suffix == '.json':
            with open(config_file, 'r') as f:
                config = json.load(f)
        else:
            raise ValueError(f"Unsupported config file format: {config_file.suffix}")
        
        provider_str = config.get('provider', '').lower()
        provider = CloudProvider(provider_str)
        
        return CloudStorageFactory.create(provider, **config)


class CloudMonitoringFactory:
    """
    Factory class for creating cloud monitoring provider instances
    """

    @staticmethod
    def create(provider: CloudProvider, **kwargs) -> ICloudMonitoring:
        """
        Create a cloud monitoring provider instance
        
        Args:
            provider: Cloud provider enum
            **kwargs: Provider-specific configuration
            
        Returns:
            ICloudMonitoring implementation for the specified provider
        """
        if provider == CloudProvider.AWS:
            from .providers.aws.aws_monitoring import AWSMonitoring
            return AWSMonitoring(**kwargs)
        
        elif provider == CloudProvider.GCP:
            from .providers.gcp.gcp_monitoring import GCPMonitoring
            return GCPMonitoring(**kwargs)
        
        elif provider == CloudProvider.AZURE:
            from .providers.azure.azure_monitoring import AzureMonitoring
            return AzureMonitoring(**kwargs)
        
        else:
            raise ValueError(f"Unsupported cloud provider: {provider}")


class CloudIAMFactory:
    """
    Factory class for creating cloud IAM provider instances
    """

    @staticmethod
    def create(provider: CloudProvider, **kwargs) -> ICloudIAM:
        """
        Create a cloud IAM provider instance
        
        Args:
            provider: Cloud provider enum
            **kwargs: Provider-specific configuration
            
        Returns:
            ICloudIAM implementation for the specified provider
        """
        if provider == CloudProvider.AWS:
            from .providers.aws.aws_iam import AWSIAM
            return AWSIAM(**kwargs)
        
        elif provider == CloudProvider.GCP:
            from .providers.gcp.gcp_iam import GCPIAM
            return GCPIAM(**kwargs)
        
        elif provider == CloudProvider.AZURE:
            from .providers.azure.azure_iam import AzureIAM
            return AzureIAM(**kwargs)
        
        else:
            raise ValueError(f"Unsupported cloud provider: {provider}")

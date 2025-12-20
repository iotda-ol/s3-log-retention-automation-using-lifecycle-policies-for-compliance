"""
S3 Utilities Module
Provides reusable functions for S3 operations
"""

import boto3
import logging
from typing import List, Dict, Optional
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class S3Utils:
    """Utility class for S3 operations"""

    def __init__(self, region_name: str = "us-east-1"):
        """
        Initialize S3 client

        Args:
            region_name: AWS region name
        """
        self.s3_client = boto3.client("s3", region_name=region_name)
        self.s3_resource = boto3.resource("s3", region_name=region_name)

    def create_bucket(self, bucket_name: str, region: Optional[str] = None) -> bool:
        """
        Create S3 bucket

        Args:
            bucket_name: Name of the bucket to create
            region: AWS region (optional)

        Returns:
            True if successful, False otherwise
        """
        try:
            if region and region != "us-east-1":
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={"LocationConstraint": region},
                )
            else:
                self.s3_client.create_bucket(Bucket=bucket_name)

            logger.info(f"Bucket {bucket_name} created successfully")
            return True
        except ClientError as e:
            logger.error(f"Error creating bucket {bucket_name}: {e}")
            return False

    def upload_file(
        self, file_path: str, bucket_name: str, object_key: str
    ) -> bool:
        """
        Upload file to S3 bucket

        Args:
            file_path: Local file path
            bucket_name: S3 bucket name
            object_key: S3 object key

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.upload_file(file_path, bucket_name, object_key)
            logger.info(f"File {file_path} uploaded to {bucket_name}/{object_key}")
            return True
        except ClientError as e:
            logger.error(f"Error uploading file: {e}")
            return False

    def download_file(
        self, bucket_name: str, object_key: str, file_path: str
    ) -> bool:
        """
        Download file from S3 bucket

        Args:
            bucket_name: S3 bucket name
            object_key: S3 object key
            file_path: Local file path to save

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.download_file(bucket_name, object_key, file_path)
            logger.info(f"File {bucket_name}/{object_key} downloaded to {file_path}")
            return True
        except ClientError as e:
            logger.error(f"Error downloading file: {e}")
            return False

    def list_objects(
        self, bucket_name: str, prefix: str = "", max_keys: int = 1000
    ) -> List[Dict]:
        """
        List objects in S3 bucket

        Args:
            bucket_name: S3 bucket name
            prefix: Object key prefix filter
            max_keys: Maximum number of keys to return

        Returns:
            List of object metadata dictionaries
        """
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=bucket_name, Prefix=prefix, MaxKeys=max_keys
            )
            objects = response.get("Contents", [])
            logger.info(f"Found {len(objects)} objects in {bucket_name}")
            return objects
        except ClientError as e:
            logger.error(f"Error listing objects: {e}")
            return []

    def delete_object(self, bucket_name: str, object_key: str) -> bool:
        """
        Delete object from S3 bucket

        Args:
            bucket_name: S3 bucket name
            object_key: S3 object key

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.delete_object(Bucket=bucket_name, Key=object_key)
            logger.info(f"Object {bucket_name}/{object_key} deleted")
            return True
        except ClientError as e:
            logger.error(f"Error deleting object: {e}")
            return False

    def get_bucket_size(self, bucket_name: str) -> int:
        """
        Calculate total size of bucket in bytes

        Args:
            bucket_name: S3 bucket name

        Returns:
            Total size in bytes
        """
        try:
            bucket = self.s3_resource.Bucket(bucket_name)
            total_size = sum(obj.size for obj in bucket.objects.all())
            logger.info(f"Bucket {bucket_name} size: {total_size} bytes")
            return total_size
        except ClientError as e:
            logger.error(f"Error calculating bucket size: {e}")
            return 0

    def get_lifecycle_configuration(self, bucket_name: str) -> Optional[Dict]:
        """
        Get lifecycle configuration for bucket

        Args:
            bucket_name: S3 bucket name

        Returns:
            Lifecycle configuration dictionary or None
        """
        try:
            response = self.s3_client.get_bucket_lifecycle_configuration(
                Bucket=bucket_name
            )
            logger.info(f"Retrieved lifecycle config for {bucket_name}")
            return response
        except ClientError as e:
            if e.response["Error"]["Code"] == "NoSuchLifecycleConfiguration":
                logger.warning(f"No lifecycle configuration for {bucket_name}")
                return None
            logger.error(f"Error getting lifecycle configuration: {e}")
            return None

    def put_lifecycle_configuration(
        self, bucket_name: str, lifecycle_rules: List[Dict]
    ) -> bool:
        """
        Set lifecycle configuration for bucket

        Args:
            bucket_name: S3 bucket name
            lifecycle_rules: List of lifecycle rule dictionaries

        Returns:
            True if successful, False otherwise
        """
        try:
            self.s3_client.put_bucket_lifecycle_configuration(
                Bucket=bucket_name, LifecycleConfiguration={"Rules": lifecycle_rules}
            )
            logger.info(f"Lifecycle configuration set for {bucket_name}")
            return True
        except ClientError as e:
            logger.error(f"Error setting lifecycle configuration: {e}")
            return False

"""
CloudWatch Metrics Collector
Collects and displays S3 bucket metrics
"""

import boto3
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class MetricsCollector:
    """Collect CloudWatch metrics for S3 buckets"""

    def __init__(self, region_name: str = "us-east-1"):
        """
        Initialize metrics collector

        Args:
            region_name: AWS region
        """
        self.cloudwatch = boto3.client("cloudwatch", region_name=region_name)
        self.s3 = boto3.client("s3", region_name=region_name)

    def get_bucket_size(
        self, bucket_name: str, days: int = 1, storage_type: str = "StandardStorage"
    ) -> List[Dict]:
        """
        Get bucket size metrics

        Args:
            bucket_name: S3 bucket name
            days: Number of days of data to retrieve
            storage_type: Storage type (StandardStorage, GlacierStorage, etc.)

        Returns:
            List of metric data points
        """
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=days)

            response = self.cloudwatch.get_metric_statistics(
                Namespace="AWS/S3",
                MetricName="BucketSizeBytes",
                Dimensions=[
                    {"Name": "BucketName", "Value": bucket_name},
                    {"Name": "StorageType", "Value": storage_type},
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=86400,  # 1 day
                Statistics=["Average"],
            )

            datapoints = response.get("Datapoints", [])
            datapoints.sort(key=lambda x: x["Timestamp"])

            logger.info(f"Retrieved {len(datapoints)} size datapoints for {bucket_name}")
            return datapoints

        except Exception as e:
            logger.error(f"Error getting bucket size metrics: {e}")
            return []

    def get_object_count(self, bucket_name: str, days: int = 1) -> List[Dict]:
        """
        Get object count metrics

        Args:
            bucket_name: S3 bucket name
            days: Number of days of data to retrieve

        Returns:
            List of metric data points
        """
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=days)

            response = self.cloudwatch.get_metric_statistics(
                Namespace="AWS/S3",
                MetricName="NumberOfObjects",
                Dimensions=[
                    {"Name": "BucketName", "Value": bucket_name},
                    {"Name": "StorageType", "Value": "AllStorageTypes"},
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=86400,
                Statistics=["Average"],
            )

            datapoints = response.get("Datapoints", [])
            datapoints.sort(key=lambda x: x["Timestamp"])

            logger.info(f"Retrieved {len(datapoints)} object count datapoints for {bucket_name}")
            return datapoints

        except Exception as e:
            logger.error(f"Error getting object count metrics: {e}")
            return []

    def get_request_metrics(
        self, bucket_name: str, metric_name: str, days: int = 1
    ) -> List[Dict]:
        """
        Get request metrics (AllRequests, GetRequests, PutRequests, etc.)

        Args:
            bucket_name: S3 bucket name
            metric_name: Metric name (AllRequests, GetRequests, PutRequests, etc.)
            days: Number of days of data to retrieve

        Returns:
            List of metric data points
        """
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=days)

            response = self.cloudwatch.get_metric_statistics(
                Namespace="AWS/S3",
                MetricName=metric_name,
                Dimensions=[{"Name": "BucketName", "Value": bucket_name}],
                StartTime=start_time,
                EndTime=end_time,
                Period=3600,  # 1 hour
                Statistics=["Sum"],
            )

            datapoints = response.get("Datapoints", [])
            datapoints.sort(key=lambda x: x["Timestamp"])

            logger.info(f"Retrieved {len(datapoints)} {metric_name} datapoints for {bucket_name}")
            return datapoints

        except Exception as e:
            logger.error(f"Error getting request metrics: {e}")
            return []

    def format_bytes(self, bytes_value: float) -> str:
        """
        Format bytes to human-readable format

        Args:
            bytes_value: Size in bytes

        Returns:
            Formatted string (e.g., "1.5 GB")
        """
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if bytes_value < 1024.0:
                return f"{bytes_value:.2f} {unit}"
            bytes_value /= 1024.0
        return f"{bytes_value:.2f} PB"

    def print_metrics_summary(self, bucket_name: str, days: int = 7):
        """
        Print metrics summary for a bucket

        Args:
            bucket_name: S3 bucket name
            days: Number of days to analyze
        """
        print(f"\n{'='*60}")
        print(f"Metrics Summary for: {bucket_name}")
        print(f"Period: Last {days} days")
        print(f"{'='*60}\n")

        # Bucket size
        size_data = self.get_bucket_size(bucket_name, days)
        if size_data:
            latest_size = size_data[-1]["Average"]
            print(f"Current Size: {self.format_bytes(latest_size)}")
            print(f"  (Standard Storage)")

        # Object count
        count_data = self.get_object_count(bucket_name, days)
        if count_data:
            latest_count = int(count_data[-1]["Average"])
            print(f"Object Count: {latest_count:,}")

        # Request metrics
        all_requests = self.get_request_metrics(bucket_name, "AllRequests", days)
        if all_requests:
            total_requests = sum(dp["Sum"] for dp in all_requests)
            print(f"\nTotal Requests (last {days} days): {int(total_requests):,}")

        print(f"{'='*60}\n")


def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Collect S3 bucket metrics")
    parser.add_argument("--bucket", required=True, help="S3 bucket name")
    parser.add_argument("--days", type=int, default=7, help="Number of days to analyze")
    parser.add_argument("--region", default="us-east-1", help="AWS region")

    args = parser.parse_args()

    collector = MetricsCollector(region_name=args.region)
    collector.print_metrics_summary(args.bucket, args.days)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()

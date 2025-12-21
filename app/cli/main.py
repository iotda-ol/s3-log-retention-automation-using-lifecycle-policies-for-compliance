"""
Log Retention Management CLI Application
Provides command-line interface for managing log retention across multiple cloud providers
"""

import click
from rich.console import Console
from rich.table import Table
from rich import print as rprint
from typing import Optional
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

from python.multi_cloud.factories.cloud_factory import CloudStorageFactory
from python.multi_cloud.interfaces.cloud_storage import CloudProvider

console = Console()


@click.group()
@click.version_option(version='1.0.0')
def cli():
    """
    Log Retention Management System
    
    Multi-cloud log retention automation tool supporting AWS, GCP, and Azure.
    """
    pass


@cli.group()
def bucket():
    """Bucket/Container management commands"""
    pass


@bucket.command('create')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--name', required=True, help='Bucket/container name')
@click.option('--region', help='Cloud region')
@click.option('--versioning/--no-versioning', default=True, help='Enable versioning')
@click.option('--encryption/--no-encryption', default=True, help='Enable encryption')
@click.option('--tag', multiple=True, help='Tags in format key=value')
def create_bucket(provider, name, region, versioning, encryption, tag):
    """Create a new storage bucket/container"""
    try:
        # Parse tags
        tags = {}
        for t in tag:
            if '=' in t:
                key, value = t.split('=', 1)
                tags[key] = value
        
        # Create storage instance
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        # Create bucket
        with console.status(f"[bold green]Creating bucket '{name}' in {provider}..."):
            result = storage.create_bucket(
                bucket_name=name,
                region=region,
                versioning=versioning,
                encryption=encryption,
                tags=tags if tags else None
            )
        
        if result.get('success'):
            rprint(f"[bold green]✓[/bold green] Bucket '{name}' created successfully!")
            rprint(f"  Provider: {provider}")
            rprint(f"  Region: {result.get('region', 'N/A')}")
            rprint(f"  Versioning: {'Enabled' if versioning else 'Disabled'}")
            rprint(f"  Encryption: {'Enabled' if encryption else 'Disabled'}")
        else:
            rprint(f"[bold red]✗[/bold red] Failed to create bucket: {result.get('error')}")
            sys.exit(1)
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@bucket.command('list')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
def list_buckets(provider):
    """List all buckets/containers"""
    try:
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        with console.status(f"[bold green]Fetching buckets from {provider}..."):
            buckets = storage.list_buckets()
        
        if buckets:
            table = Table(title=f"{provider.upper()} Buckets")
            table.add_column("Name", style="cyan")
            table.add_column("Region/Location", style="magenta")
            table.add_column("Provider", style="green")
            
            for bucket in buckets:
                table.add_row(
                    bucket.get('name', 'N/A'),
                    bucket.get('region', bucket.get('location', 'N/A')),
                    bucket.get('provider', provider)
                )
            
            console.print(table)
            rprint(f"\n[bold]Total: {len(buckets)} bucket(s)[/bold]")
        else:
            rprint(f"[yellow]No buckets found in {provider}[/yellow]")
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@bucket.command('delete')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--name', required=True, help='Bucket/container name')
@click.option('--force', is_flag=True, help='Force delete (remove all objects first)')
@click.confirmation_option(prompt='Are you sure you want to delete this bucket?')
def delete_bucket(provider, name, force):
    """Delete a storage bucket/container"""
    try:
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        with console.status(f"[bold red]Deleting bucket '{name}' from {provider}..."):
            success = storage.delete_bucket(bucket_name=name, force=force)
        
        if success:
            rprint(f"[bold green]✓[/bold green] Bucket '{name}' deleted successfully!")
        else:
            rprint(f"[bold red]✗[/bold red] Failed to delete bucket '{name}'")
            sys.exit(1)
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@cli.group()
def lifecycle():
    """Lifecycle policy management commands"""
    pass


@lifecycle.command('set')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--bucket', required=True, help='Bucket/container name')
@click.option('--retention-days', type=int, required=True,
              help='Total retention period in days before deletion')
@click.option('--transition', multiple=True,
              help='Transition in format: days:storage_class (e.g., 30:STANDARD_IA)')
@click.option('--prefix', help='Object prefix filter')
def set_lifecycle(provider, bucket, retention_days, transition, prefix):
    """Set lifecycle policy for automated retention management"""
    try:
        # Parse transitions
        transition_tiers = []
        for t in transition:
            if ':' in t:
                days, storage_class = t.split(':', 1)
                transition_tiers.append({
                    'days': int(days),
                    'storage_class': storage_class
                })
        
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        with console.status(f"[bold green]Setting lifecycle policy for '{bucket}'..."):
            success = storage.set_lifecycle_policy(
                bucket_name=bucket,
                retention_days=retention_days,
                transition_tiers=transition_tiers if transition_tiers else None,
                prefix=prefix
            )
        
        if success:
            rprint(f"[bold green]✓[/bold green] Lifecycle policy set successfully!")
            rprint(f"  Bucket: {bucket}")
            rprint(f"  Retention: {retention_days} days")
            if transition_tiers:
                rprint(f"  Transitions: {len(transition_tiers)} tier(s)")
            if prefix:
                rprint(f"  Prefix: {prefix}")
        else:
            rprint(f"[bold red]✗[/bold red] Failed to set lifecycle policy")
            sys.exit(1)
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@cli.group()
def object():
    """Object management commands"""
    pass


@object.command('upload')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--bucket', required=True, help='Bucket/container name')
@click.option('--key', required=True, help='Object key/path')
@click.option('--file', type=click.Path(exists=True), required=True,
              help='Local file to upload')
def upload_object(provider, bucket, key, file):
    """Upload a file to storage"""
    try:
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        # Read file
        with open(file, 'rb') as f:
            data = f.read()
        
        with console.status(f"[bold green]Uploading '{file}' to '{bucket}/{key}'..."):
            result = storage.upload_object(
                bucket_name=bucket,
                object_key=key,
                data=data
            )
        
        if result.get('success'):
            rprint(f"[bold green]✓[/bold green] File uploaded successfully!")
            rprint(f"  Bucket: {bucket}")
            rprint(f"  Key: {key}")
            rprint(f"  Size: {len(data)} bytes")
        else:
            rprint(f"[bold red]✗[/bold red] Upload failed: {result.get('error')}")
            sys.exit(1)
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@object.command('list')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--bucket', required=True, help='Bucket/container name')
@click.option('--prefix', help='Filter by prefix')
@click.option('--max-results', type=int, default=100, help='Maximum number of results')
def list_objects(provider, bucket, prefix, max_results):
    """List objects in a bucket"""
    try:
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        with console.status(f"[bold green]Fetching objects from '{bucket}'..."):
            objects = storage.list_objects(
                bucket_name=bucket,
                prefix=prefix,
                max_results=max_results
            )
        
        if objects:
            table = Table(title=f"Objects in {bucket}")
            table.add_column("Key", style="cyan")
            table.add_column("Size", style="magenta")
            table.add_column("Last Modified", style="green")
            table.add_column("Storage Class", style="yellow")
            
            for obj in objects:
                size_mb = obj.get('size', 0) / (1024 * 1024)
                table.add_row(
                    obj.get('key', 'N/A'),
                    f"{size_mb:.2f} MB",
                    obj.get('last_modified', 'N/A')[:19],
                    obj.get('storage_class', 'N/A')
                )
            
            console.print(table)
            rprint(f"\n[bold]Total: {len(objects)} object(s)[/bold]")
        else:
            rprint(f"[yellow]No objects found in {bucket}[/yellow]")
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


@cli.group()
def metrics():
    """Metrics and monitoring commands"""
    pass


@metrics.command('bucket')
@click.option('--provider', type=click.Choice(['aws', 'gcp', 'azure']), required=True,
              help='Cloud provider')
@click.option('--bucket', required=True, help='Bucket/container name')
@click.option('--days', type=int, default=7, help='Number of days of metrics')
def bucket_metrics(provider, bucket, days):
    """Get bucket metrics"""
    try:
        cloud_provider = CloudProvider(provider)
        storage = CloudStorageFactory.create(cloud_provider)
        
        with console.status(f"[bold green]Fetching metrics for '{bucket}'..."):
            metrics = storage.get_bucket_metrics(bucket_name=bucket, days=days)
        
        rprint(f"\n[bold]Metrics for {bucket}[/bold]")
        rprint(f"  Provider: {provider}")
        
        if 'size_bytes' in metrics:
            size_gb = metrics['size_bytes'] / (1024**3)
            rprint(f"  Size: {size_gb:.2f} GB")
        
        if 'object_count' in metrics:
            rprint(f"  Objects: {metrics['object_count']:,.0f}")
        
        if 'message' in metrics:
            rprint(f"  Note: {metrics['message']}")
            
    except Exception as e:
        rprint(f"[bold red]✗[/bold red] Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    cli()

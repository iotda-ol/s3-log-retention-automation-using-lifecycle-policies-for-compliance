# Multi-Cloud Storage Module
# Universal module that works across AWS, GCP, and Azure

terraform {
  required_version = ">= 1.0"
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.0"
    }
  }
}

# AWS S3 Bucket
resource "aws_s3_bucket" "this" {
  count  = var.provider == "aws" ? 1 : 0
  bucket = var.bucket_name
  
  tags = merge(
    var.tags,
    {
      Provider = "AWS"
      Module   = "multi-cloud-storage"
    }
  )
}

resource "aws_s3_bucket_versioning" "this" {
  count  = var.provider == "aws" && var.enable_versioning ? 1 : 0
  bucket = aws_s3_bucket.this[0].id
  
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "this" {
  count  = var.provider == "aws" ? 1 : 0
  bucket = aws_s3_bucket.this[0].id

  rule {
    id     = "log-retention"
    status = "Enabled"

    dynamic "transition" {
      for_each = var.transition_tiers
      content {
        days          = transition.value.days
        storage_class = transition.value.storage_class
      }
    }

    expiration {
      days = var.retention_days
    }
  }
}

# GCP Cloud Storage Bucket
resource "google_storage_bucket" "this" {
  count    = var.provider == "gcp" ? 1 : 0
  name     = var.bucket_name
  location = var.region
  
  uniform_bucket_level_access = true
  
  versioning {
    enabled = var.enable_versioning
  }
  
  dynamic "lifecycle_rule" {
    for_each = var.transition_tiers
    content {
      condition {
        age = lifecycle_rule.value.days
      }
      action {
        type          = "SetStorageClass"
        storage_class = lifecycle_rule.value.storage_class
      }
    }
  }
  
  lifecycle_rule {
    condition {
      age = var.retention_days
    }
    action {
      type = "Delete"
    }
  }
  
  labels = merge(
    var.tags,
    {
      provider = "gcp"
      module   = "multi-cloud-storage"
    }
  )
}

# Azure Storage Account and Container
resource "azurerm_storage_account" "this" {
  count                    = var.provider == "azure" ? 1 : 0
  name                     = replace(var.bucket_name, "-", "")  # Azure doesn't allow hyphens
  resource_group_name      = var.azure_resource_group_name
  location                 = var.region
  account_tier             = "Standard"
  account_replication_type = "LRS"
  
  blob_properties {
    versioning_enabled = var.enable_versioning
  }
  
  tags = merge(
    var.tags,
    {
      Provider = "Azure"
      Module   = "multi-cloud-storage"
    }
  )
}

resource "azurerm_storage_container" "this" {
  count                 = var.provider == "azure" ? 1 : 0
  name                  = "logs"
  storage_account_name  = azurerm_storage_account.this[0].name
  container_access_type = "private"
}

resource "azurerm_storage_management_policy" "this" {
  count              = var.provider == "azure" ? 1 : 0
  storage_account_id = azurerm_storage_account.this[0].id

  rule {
    name    = "log-retention"
    enabled = true
    
    filters {
      blob_types = ["blockBlob"]
    }
    
    actions {
      base_blob {
        dynamic "tier_to_cool_after_days_since_modification_greater_than" {
          for_each = [for tier in var.transition_tiers : tier if tier.storage_class == "Cool"]
          content {
            value = tier_to_cool_after_days_since_modification_greater_than.value.days
          }
        }
        
        dynamic "tier_to_archive_after_days_since_modification_greater_than" {
          for_each = [for tier in var.transition_tiers : tier if tier.storage_class == "Archive"]
          content {
            value = tier_to_archive_after_days_since_modification_greater_than.value.days
          }
        }
        
        delete_after_days_since_modification_greater_than = var.retention_days
      }
    }
  }
}

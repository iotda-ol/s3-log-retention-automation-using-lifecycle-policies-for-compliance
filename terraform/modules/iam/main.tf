# IAM Module
# Creates IAM roles and policies for S3 log bucket access

# IAM role for log writing applications
resource "aws_iam_role" "log_writer" {
  count = var.create_log_writer_role ? 1 : 0

  name               = "${var.environment}-${var.bucket_name}-log-writer"
  assume_role_policy = data.aws_iam_policy_document.log_writer_assume_role[0].json

  tags = merge(
    var.tags,
    {
      Name        = "${var.environment}-log-writer-role"
      Environment = var.environment
    }
  )
}

# Assume role policy for log writer
data "aws_iam_policy_document" "log_writer_assume_role" {
  count = var.create_log_writer_role ? 1 : 0

  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = var.log_writer_service_principals
    }

    dynamic "principals" {
      for_each = length(var.log_writer_iam_arns) > 0 ? [1] : []
      content {
        type        = "AWS"
        identifiers = var.log_writer_iam_arns
      }
    }
  }
}

# Policy for writing logs to S3
resource "aws_iam_role_policy" "log_writer_policy" {
  count = var.create_log_writer_role ? 1 : 0

  name   = "${var.environment}-log-writer-policy"
  role   = aws_iam_role.log_writer[0].id
  policy = data.aws_iam_policy_document.log_writer_permissions.json
}

data "aws_iam_policy_document" "log_writer_permissions" {
  statement {
    sid    = "AllowLogWriting"
    effect = "Allow"

    actions = [
      "s3:PutObject",
      "s3:PutObjectAcl",
    ]

    resources = [
      "${var.bucket_arn}/*"
    ]
  }

  statement {
    sid    = "AllowBucketListing"
    effect = "Allow"

    actions = [
      "s3:ListBucket",
      "s3:GetBucketLocation",
    ]

    resources = [
      var.bucket_arn
    ]
  }
}

# IAM role for log reading (analytics, audit)
resource "aws_iam_role" "log_reader" {
  count = var.create_log_reader_role ? 1 : 0

  name               = "${var.environment}-${var.bucket_name}-log-reader"
  assume_role_policy = data.aws_iam_policy_document.log_reader_assume_role[0].json

  tags = merge(
    var.tags,
    {
      Name        = "${var.environment}-log-reader-role"
      Environment = var.environment
    }
  )
}

data "aws_iam_policy_document" "log_reader_assume_role" {
  count = var.create_log_reader_role ? 1 : 0

  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "AWS"
      identifiers = var.log_reader_iam_arns
    }
  }
}

resource "aws_iam_role_policy" "log_reader_policy" {
  count = var.create_log_reader_role ? 1 : 0

  name   = "${var.environment}-log-reader-policy"
  role   = aws_iam_role.log_reader[0].id
  policy = data.aws_iam_policy_document.log_reader_permissions.json
}

data "aws_iam_policy_document" "log_reader_permissions" {
  statement {
    sid    = "AllowLogReading"
    effect = "Allow"

    actions = [
      "s3:GetObject",
      "s3:GetObjectVersion",
    ]

    resources = [
      "${var.bucket_arn}/*"
    ]
  }

  statement {
    sid    = "AllowBucketListing"
    effect = "Allow"

    actions = [
      "s3:ListBucket",
      "s3:ListBucketVersions",
      "s3:GetBucketLocation",
    ]

    resources = [
      var.bucket_arn
    ]
  }
}

# S3 bucket policy
resource "aws_s3_bucket_policy" "log_bucket_policy" {
  bucket = var.bucket_id
  policy = data.aws_iam_policy_document.bucket_policy.json
}

data "aws_iam_policy_document" "bucket_policy" {
  # Enforce encryption in transit
  statement {
    sid    = "DenyInsecureTransport"
    effect = "Deny"

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    actions = [
      "s3:*"
    ]

    resources = [
      var.bucket_arn,
      "${var.bucket_arn}/*"
    ]

    condition {
      test     = "Bool"
      variable = "aws:SecureTransport"
      values   = ["false"]
    }
  }

  # Enforce encryption at rest
  statement {
    sid    = "DenyUnencryptedObjectUploads"
    effect = "Deny"

    principals {
      type        = "*"
      identifiers = ["*"]
    }

    actions = [
      "s3:PutObject"
    ]

    resources = [
      "${var.bucket_arn}/*"
    ]

    condition {
      test     = "StringNotEquals"
      variable = "s3:x-amz-server-side-encryption"
      values   = var.kms_key_id != "" ? ["aws:kms"] : ["AES256"]
    }
  }

  # Additional custom policy statements
  dynamic "statement" {
    for_each = var.additional_bucket_policy_statements
    content {
      sid       = statement.value.sid
      effect    = statement.value.effect
      actions   = statement.value.actions
      resources = statement.value.resources

      principals {
        type        = statement.value.principals.type
        identifiers = statement.value.principals.identifiers
      }

      dynamic "condition" {
        for_each = lookup(statement.value, "conditions", [])
        content {
          test     = condition.value.test
          variable = condition.value.variable
          values   = condition.value.values
        }
      }
    }
  }
}

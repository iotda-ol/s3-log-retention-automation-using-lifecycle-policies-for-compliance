variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
}

variable "bucket_name" {
  description = "Name of the S3 bucket (for naming IAM resources)"
  type        = string
}

variable "bucket_id" {
  description = "ID of the S3 bucket"
  type        = string
}

variable "bucket_arn" {
  description = "ARN of the S3 bucket"
  type        = string
}

variable "kms_key_id" {
  description = "KMS key ID for encryption validation"
  type        = string
  default     = ""
}

variable "create_log_writer_role" {
  description = "Whether to create IAM role for log writers"
  type        = bool
  default     = true
}

variable "log_writer_service_principals" {
  description = "Service principals that can assume log writer role"
  type        = list(string)
  default     = ["ec2.amazonaws.com"]
}

variable "log_writer_iam_arns" {
  description = "IAM ARNs that can assume log writer role"
  type        = list(string)
  default     = []
}

variable "create_log_reader_role" {
  description = "Whether to create IAM role for log readers"
  type        = bool
  default     = true
}

variable "log_reader_iam_arns" {
  description = "IAM ARNs that can assume log reader role"
  type        = list(string)
  default     = []
}

variable "additional_bucket_policy_statements" {
  description = "Additional bucket policy statements"
  type = list(object({
    sid       = string
    effect    = string
    actions   = list(string)
    resources = list(string)
    principals = object({
      type        = string
      identifiers = list(string)
    })
    conditions = optional(list(object({
      test     = string
      variable = string
      values   = list(string)
    })), [])
  }))
  default = []
}

variable "tags" {
  description = "Additional tags for IAM resources"
  type        = map(string)
  default     = {}
}

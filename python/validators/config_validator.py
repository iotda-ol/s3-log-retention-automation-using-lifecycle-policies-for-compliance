"""
Configuration Validator Module
Validates Terraform configurations and lifecycle policies
"""

import json
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigValidator:
    """Validates configuration files"""

    def __init__(self):
        self.errors = []
        self.warnings = []

    def validate_bucket_name(self, bucket_name: str) -> bool:
        """
        Validate S3 bucket naming rules

        Args:
            bucket_name: S3 bucket name to validate

        Returns:
            True if valid, False otherwise
        """
        # S3 bucket naming rules
        if not bucket_name:
            self.errors.append("Bucket name cannot be empty")
            return False

        if len(bucket_name) < 3 or len(bucket_name) > 63:
            self.errors.append("Bucket name must be between 3 and 63 characters")
            return False

        if not bucket_name[0].islower() and not bucket_name[0].isdigit():
            self.errors.append("Bucket name must start with lowercase letter or number")
            return False

        if not bucket_name[-1].islower() and not bucket_name[-1].isdigit():
            self.errors.append("Bucket name must end with lowercase letter or number")
            return False

        # Check for valid characters
        valid_chars = set("abcdefghijklmnopqrstuvwxyz0123456789-")
        if not set(bucket_name).issubset(valid_chars):
            self.errors.append(
                "Bucket name can only contain lowercase letters, numbers, and hyphens"
            )
            return False

        # Check for consecutive hyphens
        if "--" in bucket_name:
            self.errors.append("Bucket name cannot contain consecutive hyphens")
            return False

        # Check for IP address format
        parts = bucket_name.split(".")
        if len(parts) == 4 and all(part.isdigit() for part in parts):
            self.errors.append("Bucket name cannot be formatted as an IP address")
            return False

        return True

    def validate_retention_policy(
        self, retention_days: int, transition_days: List[int]
    ) -> bool:
        """
        Validate lifecycle retention policy

        Args:
            retention_days: Days until expiration
            transition_days: List of transition days

        Returns:
            True if valid, False otherwise
        """
        valid = True

        if retention_days <= 0:
            self.errors.append("Retention days must be greater than 0")
            valid = False

        # Check transition days are in ascending order
        for i, days in enumerate(transition_days):
            if days <= 0:
                self.errors.append(f"Transition days must be greater than 0: {days}")
                valid = False

            if days >= retention_days:
                self.errors.append(
                    f"Transition days ({days}) must be less than retention days ({retention_days})"
                )
                valid = False

            if i > 0 and days <= transition_days[i - 1]:
                self.errors.append("Transition days must be in ascending order")
                valid = False

        # Minimum days for Glacier transitions
        glacier_min_days = 30
        for days in transition_days:
            if days < glacier_min_days:
                self.warnings.append(
                    f"AWS recommends at least {glacier_min_days} days before Glacier transition (got {days})"
                )

        return valid

    def validate_lifecycle_rule(self, rule: Dict) -> bool:
        """
        Validate a single lifecycle rule

        Args:
            rule: Lifecycle rule dictionary

        Returns:
            True if valid, False otherwise
        """
        valid = True

        # Required fields
        if "id" not in rule:
            self.errors.append("Lifecycle rule missing 'id' field")
            valid = False

        if "status" not in rule:
            self.errors.append("Lifecycle rule missing 'status' field")
            valid = False
        elif rule["status"] not in ["Enabled", "Disabled"]:
            self.errors.append(
                f"Invalid status: {rule['status']} (must be 'Enabled' or 'Disabled')"
            )
            valid = False

        # Validate transitions
        if "transitions" in rule:
            transition_days = []
            for transition in rule["transitions"]:
                if "days" not in transition:
                    self.errors.append("Transition missing 'days' field")
                    valid = False
                    continue

                transition_days.append(transition["days"])

                if "storage_class" not in transition:
                    self.errors.append("Transition missing 'storage_class' field")
                    valid = False
                    continue

                valid_classes = [
                    "GLACIER",
                    "DEEP_ARCHIVE",
                    "INTELLIGENT_TIERING",
                    "STANDARD_IA",
                    "ONEZONE_IA",
                ]
                if transition["storage_class"] not in valid_classes:
                    self.errors.append(
                        f"Invalid storage class: {transition['storage_class']}"
                    )
                    valid = False

            # Validate expiration if present
            if "expiration_days" in rule:
                expiration_days = rule["expiration_days"]
                if not self.validate_retention_policy(expiration_days, transition_days):
                    valid = False

        return valid

    def validate_terraform_vars(self, vars_file: Path) -> bool:
        """
        Validate Terraform variables file

        Args:
            vars_file: Path to terraform.tfvars file

        Returns:
            True if valid, False otherwise
        """
        try:
            # Simple parser for tfvars (not HCL parser, just basic validation)
            with open(vars_file, "r") as f:
                content = f.read()

            # Check for required variables
            required_vars = ["environment", "bucket_name", "retention_days"]
            for var in required_vars:
                if var not in content:
                    self.errors.append(f"Missing required variable: {var}")
                    return False

            logger.info(f"Terraform vars file {vars_file} is valid")
            return True

        except FileNotFoundError:
            self.errors.append(f"File not found: {vars_file}")
            return False
        except Exception as e:
            self.errors.append(f"Error reading file: {e}")
            return False

    def get_validation_report(self) -> Tuple[bool, List[str], List[str]]:
        """
        Get validation report

        Returns:
            Tuple of (is_valid, errors, warnings)
        """
        is_valid = len(self.errors) == 0
        return is_valid, self.errors.copy(), self.warnings.copy()

    def reset(self):
        """Reset errors and warnings"""
        self.errors = []
        self.warnings = []


def main():
    """Example usage"""
    import argparse

    parser = argparse.ArgumentParser(description="Validate configuration")
    parser.add_argument("--bucket-name", help="Validate bucket name")
    parser.add_argument(
        "--retention-days", type=int, help="Retention days for policy validation"
    )
    parser.add_argument(
        "--transition-days",
        type=int,
        nargs="+",
        help="Transition days for policy validation",
    )

    args = parser.parse_args()

    validator = ConfigValidator()

    if args.bucket_name:
        print(f"\nValidating bucket name: {args.bucket_name}")
        is_valid = validator.validate_bucket_name(args.bucket_name)
        is_valid_overall, errors, warnings = validator.get_validation_report()

        if is_valid_overall:
            print("✓ Bucket name is valid")
        else:
            print("✗ Bucket name is invalid:")
            for error in errors:
                print(f"  - {error}")

        validator.reset()

    if args.retention_days and args.transition_days:
        print(
            f"\nValidating retention policy: {args.retention_days} days with transitions at {args.transition_days}"
        )
        is_valid = validator.validate_retention_policy(
            args.retention_days, args.transition_days
        )
        is_valid_overall, errors, warnings = validator.get_validation_report()

        if is_valid_overall:
            print("✓ Retention policy is valid")
        else:
            print("✗ Retention policy is invalid:")
            for error in errors:
                print(f"  - {error}")

        if warnings:
            print("Warnings:")
            for warning in warnings:
                print(f"  - {warning}")


if __name__ == "__main__":
    main()

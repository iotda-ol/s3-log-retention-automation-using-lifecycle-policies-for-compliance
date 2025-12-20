"""
Deployment Automation Script
Automates Terraform deployment with validation
"""

import subprocess
import sys
import logging
from pathlib import Path
from typing import List, Optional

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


class TerraformDeployer:
    """Automate Terraform deployment"""

    def __init__(self, environment: str, terraform_dir: Path):
        """
        Initialize deployer

        Args:
            environment: Environment name (dev, staging, prod)
            terraform_dir: Path to Terraform directory
        """
        self.environment = environment
        self.terraform_dir = terraform_dir
        self.env_dir = terraform_dir / "environments" / environment

        if not self.env_dir.exists():
            raise ValueError(f"Environment directory not found: {self.env_dir}")

    def run_command(self, command: List[str], cwd: Optional[Path] = None) -> bool:
        """
        Run shell command

        Args:
            command: Command and arguments as list
            cwd: Working directory

        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Running: {' '.join(command)}")
            result = subprocess.run(
                command, cwd=cwd or self.env_dir, check=True, capture_output=True, text=True
            )
            if result.stdout:
                print(result.stdout)
            return True
        except subprocess.CalledProcessError as e:
            logger.error(f"Command failed: {e}")
            if e.stderr:
                print(e.stderr, file=sys.stderr)
            return False

    def validate_terraform(self) -> bool:
        """
        Validate Terraform configuration

        Returns:
            True if valid, False otherwise
        """
        logger.info("Validating Terraform configuration...")
        return self.run_command(["terraform", "validate"])

    def format_terraform(self) -> bool:
        """
        Format Terraform files

        Returns:
            True if successful, False otherwise
        """
        logger.info("Formatting Terraform files...")
        return self.run_command(["terraform", "fmt", "-recursive"], cwd=self.terraform_dir)

    def init_terraform(self) -> bool:
        """
        Initialize Terraform

        Returns:
            True if successful, False otherwise
        """
        logger.info("Initializing Terraform...")
        return self.run_command(["terraform", "init"])

    def plan_terraform(self, out_file: Optional[str] = None) -> bool:
        """
        Run Terraform plan

        Args:
            out_file: Optional output file for plan

        Returns:
            True if successful, False otherwise
        """
        logger.info("Planning Terraform deployment...")
        command = ["terraform", "plan"]
        if out_file:
            command.extend(["-out", out_file])
        return self.run_command(command)

    def apply_terraform(self, plan_file: Optional[str] = None, auto_approve: bool = False) -> bool:
        """
        Apply Terraform changes

        Args:
            plan_file: Optional plan file to apply
            auto_approve: Auto-approve changes

        Returns:
            True if successful, False otherwise
        """
        logger.info("Applying Terraform changes...")
        command = ["terraform", "apply"]
        if plan_file:
            command.append(plan_file)
        elif auto_approve:
            command.append("-auto-approve")
        return self.run_command(command)

    def deploy(self, auto_approve: bool = False) -> bool:
        """
        Full deployment workflow

        Args:
            auto_approve: Auto-approve Terraform apply

        Returns:
            True if successful, False otherwise
        """
        logger.info(f"Starting deployment for environment: {self.environment}")

        # Step 1: Format
        if not self.format_terraform():
            logger.error("Formatting failed")
            return False

        # Step 2: Initialize
        if not self.init_terraform():
            logger.error("Initialization failed")
            return False

        # Step 3: Validate
        if not self.validate_terraform():
            logger.error("Validation failed")
            return False

        # Step 4: Plan
        if not self.plan_terraform():
            logger.error("Planning failed")
            return False

        # Step 5: Apply
        if auto_approve:
            if not self.apply_terraform(auto_approve=True):
                logger.error("Apply failed")
                return False
        else:
            logger.info("Review the plan above. Run with --auto-approve to apply.")
            return True

        logger.info("Deployment completed successfully!")
        return True


def main():
    """CLI entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Deploy S3 log retention infrastructure")
    parser.add_argument(
        "--environment",
        "-e",
        required=True,
        choices=["dev", "staging", "prod"],
        help="Environment to deploy",
    )
    parser.add_argument(
        "--terraform-dir",
        "-t",
        type=Path,
        default=Path(__file__).parent.parent.parent / "terraform",
        help="Path to Terraform directory",
    )
    parser.add_argument(
        "--auto-approve",
        "-y",
        action="store_true",
        help="Auto-approve Terraform apply",
    )

    args = parser.parse_args()

    try:
        deployer = TerraformDeployer(args.environment, args.terraform_dir)
        success = deployer.deploy(auto_approve=args.auto_approve)
        sys.exit(0 if success else 1)
    except Exception as e:
        logger.error(f"Deployment failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()

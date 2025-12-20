#!/bin/bash
# Deployment Script for S3 Log Retention Infrastructure

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Usage function
usage() {
    echo "Usage: $0 -e ENVIRONMENT [-y]"
    echo "  -e ENVIRONMENT  Environment to deploy (dev|staging|prod)"
    echo "  -y              Auto-approve Terraform apply"
    exit 1
}

# Parse arguments
AUTO_APPROVE=""
ENVIRONMENT=""

while getopts "e:yh" opt; do
    case $opt in
        e) ENVIRONMENT="$OPTARG" ;;
        y) AUTO_APPROVE="-auto-approve" ;;
        h) usage ;;
        *) usage ;;
    esac
done

# Validate environment
if [[ ! "$ENVIRONMENT" =~ ^(dev|staging|prod)$ ]]; then
    echo -e "${RED}Error: Invalid environment. Must be dev, staging, or prod${NC}"
    usage
fi

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"
TERRAFORM_DIR="$PROJECT_ROOT/terraform/environments/$ENVIRONMENT"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}S3 Log Retention Deployment${NC}"
echo -e "${GREEN}========================================${NC}"
echo "Environment: $ENVIRONMENT"
echo "Terraform Directory: $TERRAFORM_DIR"
echo ""

# Check if Terraform directory exists
if [ ! -d "$TERRAFORM_DIR" ]; then
    echo -e "${RED}Error: Terraform directory not found: $TERRAFORM_DIR${NC}"
    exit 1
fi

# Navigate to Terraform directory
cd "$TERRAFORM_DIR"

# Step 1: Format Terraform files
echo -e "${YELLOW}Step 1: Formatting Terraform files...${NC}"
terraform fmt -recursive "$PROJECT_ROOT/terraform" || {
    echo -e "${RED}Error: Terraform format failed${NC}"
    exit 1
}
echo -e "${GREEN}✓ Formatting complete${NC}"
echo ""

# Step 2: Initialize Terraform
echo -e "${YELLOW}Step 2: Initializing Terraform...${NC}"
terraform init || {
    echo -e "${RED}Error: Terraform init failed${NC}"
    exit 1
}
echo -e "${GREEN}✓ Initialization complete${NC}"
echo ""

# Step 3: Validate Terraform configuration
echo -e "${YELLOW}Step 3: Validating Terraform configuration...${NC}"
terraform validate || {
    echo -e "${RED}Error: Terraform validation failed${NC}"
    exit 1
}
echo -e "${GREEN}✓ Validation complete${NC}"
echo ""

# Step 4: Run Terraform plan
echo -e "${YELLOW}Step 4: Planning Terraform deployment...${NC}"
terraform plan || {
    echo -e "${RED}Error: Terraform plan failed${NC}"
    exit 1
}
echo -e "${GREEN}✓ Planning complete${NC}"
echo ""

# Step 5: Apply Terraform configuration
if [ -n "$AUTO_APPROVE" ]; then
    echo -e "${YELLOW}Step 5: Applying Terraform configuration...${NC}"
    terraform apply $AUTO_APPROVE || {
        echo -e "${RED}Error: Terraform apply failed${NC}"
        exit 1
    }
    echo -e "${GREEN}✓ Deployment complete!${NC}"
else
    echo -e "${YELLOW}Review the plan above.${NC}"
    echo -e "${YELLOW}Run with -y flag to auto-approve, or run 'terraform apply' manually.${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}Deployment Complete${NC}"
echo -e "${GREEN}========================================${NC}"

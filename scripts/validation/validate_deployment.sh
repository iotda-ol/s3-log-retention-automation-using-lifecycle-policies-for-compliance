#!/bin/bash
# Validation Script for S3 Log Retention Infrastructure

set -e

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$(dirname "$SCRIPT_DIR")")"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}S3 Log Retention Validation${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# Track validation status
VALIDATION_PASSED=0

# 1. Check Python dependencies
echo -e "${YELLOW}1. Checking Python dependencies...${NC}"
if command -v python3 &> /dev/null; then
    python3 -c "import boto3, yaml" 2>/dev/null && {
        echo -e "${GREEN}✓ Python dependencies installed${NC}"
    } || {
        echo -e "${RED}✗ Missing Python dependencies${NC}"
        VALIDATION_PASSED=1
    }
else
    echo -e "${RED}✗ Python3 not found${NC}"
    VALIDATION_PASSED=1
fi
echo ""

# 2. Check Terraform installation
echo -e "${YELLOW}2. Checking Terraform installation...${NC}"
if command -v terraform &> /dev/null; then
    TERRAFORM_VERSION=$(terraform version | head -n1)
    echo -e "${GREEN}✓ Terraform installed: $TERRAFORM_VERSION${NC}"
else
    echo -e "${RED}✗ Terraform not found${NC}"
    VALIDATION_PASSED=1
fi
echo ""

# 3. Check AWS CLI
echo -e "${YELLOW}3. Checking AWS CLI...${NC}"
if command -v aws &> /dev/null; then
    AWS_VERSION=$(aws --version 2>&1)
    echo -e "${GREEN}✓ AWS CLI installed: $AWS_VERSION${NC}"
    
    # Check AWS credentials
    aws sts get-caller-identity &> /dev/null && {
        echo -e "${GREEN}✓ AWS credentials configured${NC}"
    } || {
        echo -e "${RED}✗ AWS credentials not configured${NC}"
        VALIDATION_PASSED=1
    }
else
    echo -e "${RED}✗ AWS CLI not found${NC}"
    VALIDATION_PASSED=1
fi
echo ""

# 4. Validate Terraform configurations
echo -e "${YELLOW}4. Validating Terraform configurations...${NC}"
for ENV in dev staging prod; do
    TERRAFORM_DIR="$PROJECT_ROOT/terraform/environments/$ENV"
    if [ -d "$TERRAFORM_DIR" ]; then
        echo "  Validating $ENV environment..."
        cd "$TERRAFORM_DIR"
        terraform init -backend=false &> /dev/null && terraform validate &> /dev/null && {
            echo -e "  ${GREEN}✓ $ENV environment valid${NC}"
        } || {
            echo -e "  ${RED}✗ $ENV environment validation failed${NC}"
            VALIDATION_PASSED=1
        }
    fi
done
echo ""

# 5. Check directory structure
echo -e "${YELLOW}5. Checking directory structure...${NC}"
REQUIRED_DIRS=(
    "terraform/modules/s3_bucket"
    "terraform/modules/lifecycle_policy"
    "terraform/modules/iam"
    "terraform/modules/logging"
    "terraform/modules/monitoring"
    "python/utils"
    "python/validators"
    "python/automation"
    "python/monitoring"
    "docs/guides"
)

for DIR in "${REQUIRED_DIRS[@]}"; do
    if [ -d "$PROJECT_ROOT/$DIR" ]; then
        echo -e "  ${GREEN}✓ $DIR${NC}"
    else
        echo -e "  ${RED}✗ $DIR not found${NC}"
        VALIDATION_PASSED=1
    fi
done
echo ""

# 6. Check required files
echo -e "${YELLOW}6. Checking required files...${NC}"
REQUIRED_FILES=(
    "INSTRUCTIONS.md"
    "README.md"
    "requirements.txt"
    ".gitignore"
)

for FILE in "${REQUIRED_FILES[@]}"; do
    if [ -f "$PROJECT_ROOT/$FILE" ]; then
        echo -e "  ${GREEN}✓ $FILE${NC}"
    else
        echo -e "  ${RED}✗ $FILE not found${NC}"
        VALIDATION_PASSED=1
    fi
done
echo ""

# Final result
echo -e "${GREEN}========================================${NC}"
if [ $VALIDATION_PASSED -eq 0 ]; then
    echo -e "${GREEN}✓ All validations passed!${NC}"
    echo -e "${GREEN}========================================${NC}"
    exit 0
else
    echo -e "${RED}✗ Some validations failed${NC}"
    echo -e "${RED}========================================${NC}"
    exit 1
fi

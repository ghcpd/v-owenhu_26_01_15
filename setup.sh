#!/bin/bash
# setup.sh - Environment Setup Script for Linux/macOS
# Secure Audit Tool Dependency Security Testing

set -e

echo "=========================================="
echo "Secure Audit Tool - Environment Setup"
echo "=========================================="
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
PYTHON_VERSION=$(python3 --version 2>&1 | cut -d' ' -f2)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    echo -e "${RED}Error: Python 3.8+ is required. Found: $PYTHON_VERSION${NC}"
    exit 1
fi
echo -e "${GREEN}Python version: $PYTHON_VERSION - OK${NC}"
echo ""

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
if [ -d "venv" ]; then
    echo "Virtual environment already exists. Removing..."
    rm -rf venv
fi
python3 -m venv venv
echo -e "${GREEN}Virtual environment created.${NC}"
echo ""

# Activate virtual environment
echo -e "${YELLOW}Activating virtual environment...${NC}"
source venv/bin/activate
echo -e "${GREEN}Virtual environment activated.${NC}"
echo ""

# Upgrade pip
echo -e "${YELLOW}Upgrading pip...${NC}"
pip install --upgrade pip
echo ""

# Install secure dependencies
echo -e "${YELLOW}Installing secure dependencies...${NC}"
pip install -r requirements.txt
echo -e "${GREEN}Secure dependencies installed.${NC}"
echo ""

# Create logs directory
echo -e "${YELLOW}Creating logs directory...${NC}"
mkdir -p logs
echo -e "${GREEN}Logs directory created.${NC}"
echo ""

# Verify installations
echo -e "${YELLOW}Verifying installations...${NC}"
echo ""
echo "Installed packages:"
pip list
echo ""

# Test secure imports
echo -e "${YELLOW}Testing secure imports...${NC}"
python3 -c "
import sys
print(f'Python: {sys.version}')
import cryptography
print(f'cryptography: {cryptography.__version__}')
import jwt
print(f'PyJWT: {jwt.__version__}')
import requests
print(f'requests: {requests.__version__}')
print('All secure imports successful!')
"
echo ""

echo "=========================================="
echo -e "${GREEN}Setup completed successfully!${NC}"
echo "=========================================="
echo ""
echo "To activate the environment manually:"
echo "  source venv/bin/activate"
echo ""
echo "To run the auto test:"
echo "  python auto_test.py"
echo ""
echo "To run manual tests:"
echo "  ./run_test.sh"

#!/bin/bash
# Setup script for Linux/macOS environments
# This script sets up the Python virtual environment and installs dependencies

set -e  # Exit on error

echo "================================================"
echo "Secure Audit Tool - Environment Setup"
echo "================================================"
echo ""

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8 or higher"
    exit 1
fi

# Display Python version
PYTHON_VERSION=$(python3 --version)
echo "Found: $PYTHON_VERSION"
echo ""

# Create virtual environment
echo "Creating Python virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing secure dependencies from requirements.txt..."
pip install -r requirements.txt

# Verify installations
echo ""
echo "Verifying installations..."
echo "----------------------------------------"
pip list | grep -E "cryptography|requests|PyJWT"
echo "----------------------------------------"
echo ""

# Create local_data directory if it doesn't exist
mkdir -p ./local_data

echo ""
echo "================================================"
echo "Setup Complete!"
echo "================================================"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the secured application:"
echo "  python input.py"
echo ""
echo "To run tests:"
echo "  ./run_test.sh"
echo ""
echo "To run automatic validation:"
echo "  python auto_test.py"
echo ""

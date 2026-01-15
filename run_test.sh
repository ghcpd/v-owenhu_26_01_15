#!/bin/bash
# Test runner script for Linux/macOS
# Runs both the original (backup) and secured versions for comparison

set -e

echo "================================================"
echo "Running Dependency Security Tests"
echo "================================================"
echo ""

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
else
    echo "WARNING: Virtual environment not found. Using system Python."
    echo "Run ./setup.sh first to create the environment."
fi

echo ""
echo "Python version:"
python --version
echo ""

echo "Installed security-critical packages:"
pip list | grep -E "cryptography|requests|PyJWT"
echo ""

# Test 1: Run the original (insecure) version
echo "================================================"
echo "TEST 1: Running input_backup.py (original)"
echo "================================================"
if python input_backup.py; then
    echo "✓ input_backup.py executed (with vulnerable dependencies)"
else
    echo "✗ input_backup.py failed (expected - dependencies may be missing)"
fi
echo ""

# Test 2: Run the secured version
echo "================================================"
echo "TEST 2: Running input.py (secured)"
echo "================================================"
if python input.py; then
    echo "✓ input.py executed successfully (with secure dependencies)"
else
    echo "✗ input.py failed"
    exit 1
fi
echo ""

echo "================================================"
echo "Manual Test Complete"
echo "================================================"
echo ""
echo "For automated testing with full validation, run:"
echo "  python auto_test.py"
echo ""

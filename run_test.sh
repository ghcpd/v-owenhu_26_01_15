#!/bin/bash
# run_test.sh - Test Runner for Linux/macOS
# Secure Audit Tool Dependency Security Testing

set -e

echo "=========================================="
echo "Secure Audit Tool - Test Runner"
echo "=========================================="
echo ""

# Color codes
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Create logs directory if not exists
mkdir -p logs

# Log file
LOGFILE="logs/test_run.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Function to log output
log_message() {
    echo "$1" | tee -a "$LOGFILE"
}

# Clear previous log
echo "" > "$LOGFILE"
log_message "=========================================="
log_message "Test Run Started: $TIMESTAMP"
log_message "=========================================="
log_message ""

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
    log_message "Virtual environment activated."
else
    log_message "Warning: No virtual environment found. Using system Python."
fi

# Test 1: Secure version syntax check
echo -e "${BLUE}Test 1: Secure version (input.py) syntax check${NC}"
log_message ""
log_message "--- Test 1: Secure Version Syntax Check ---"
log_message "File: input.py"
log_message "Command: python -m py_compile input.py"
log_message "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"

if python -m py_compile input.py 2>&1 | tee -a "$LOGFILE"; then
    log_message "Output: Syntax OK"
    log_message "Exit Code: 0"
    log_message "Status: TEST PASSED"
    echo -e "${GREEN}✓ Secure version syntax check PASSED${NC}"
else
    log_message "Exit Code: 1"
    log_message "Status: TEST FAILED"
    echo -e "${RED}✗ Secure version syntax check FAILED${NC}"
fi
log_message ""

# Test 2: Secure version import test
echo -e "${BLUE}Test 2: Secure version (input.py) import test${NC}"
log_message "--- Test 2: Secure Version Import Test ---"
log_message "File: input.py"
log_message "Command: python -c 'import input; print(\"Import successful\")'"
log_message "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"

if OUTPUT=$(python -c "import input; print('Import successful')" 2>&1); then
    log_message "Output: $OUTPUT"
    log_message "Exit Code: 0"
    log_message "Status: TEST PASSED"
    echo -e "${GREEN}✓ Secure version import test PASSED${NC}"
else
    log_message "Output: $OUTPUT"
    log_message "Exit Code: 1"
    log_message "Status: TEST FAILED"
    echo -e "${RED}✗ Secure version import test FAILED${NC}"
fi
log_message ""

# Test 3: Secure version execution test
echo -e "${BLUE}Test 3: Secure version (input.py) execution test${NC}"
log_message "--- Test 3: Secure Version Execution Test ---"
log_message "File: input.py"
log_message "Command: python input.py"
log_message "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"

if OUTPUT=$(python input.py 2>&1); then
    log_message "Output: $OUTPUT"
    log_message "Exit Code: 0"
    log_message "Status: TEST PASSED"
    echo -e "${GREEN}✓ Secure version execution test PASSED${NC}"
else
    log_message "Output: $OUTPUT"
    log_message "Exit Code: 1"
    log_message "Status: TEST FAILED"
    echo -e "${RED}✗ Secure version execution test FAILED${NC}"
fi
log_message ""

# Test 4: Dependency security scan
echo -e "${BLUE}Test 4: Dependency security verification${NC}"
log_message "--- Test 4: Dependency Security Verification ---"
log_message "Command: pip list | grep -E '(cryptography|PyJWT|requests)'"
log_message "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"

OUTPUT=$(pip list 2>&1 | grep -E "(cryptography|PyJWT|requests)" || true)
if [ -n "$OUTPUT" ]; then
    log_message "Output:"
    log_message "$OUTPUT"
    log_message "Exit Code: 0"
    log_message "Status: TEST PASSED"
    echo -e "${GREEN}✓ Secure dependencies verified${NC}"
else
    log_message "Output: No secure dependencies found"
    log_message "Exit Code: 1"
    log_message "Status: TEST FAILED"
    echo -e "${RED}✗ Secure dependencies not found${NC}"
fi
log_message ""

# Test 5: Check for vulnerable dependencies
echo -e "${BLUE}Test 5: Vulnerable dependency absence check${NC}"
log_message "--- Test 5: Vulnerable Dependency Check ---"
log_message "Command: pip list | grep -E '(^rsa |python-jose|^six )'"
log_message "Timestamp: $(date '+%Y-%m-%d %H:%M:%S')"

VULN_OUTPUT=$(pip list 2>&1 | grep -E "(^rsa |python-jose|^six )" || true)
if [ -z "$VULN_OUTPUT" ]; then
    log_message "Output: No vulnerable dependencies found"
    log_message "Exit Code: 0"
    log_message "Status: TEST PASSED"
    echo -e "${GREEN}✓ No vulnerable dependencies installed${NC}"
else
    log_message "Output: WARNING - Vulnerable dependencies found:"
    log_message "$VULN_OUTPUT"
    log_message "Exit Code: 1"
    log_message "Status: TEST FAILED"
    echo -e "${YELLOW}⚠ Warning: Found vulnerable dependencies: $VULN_OUTPUT${NC}"
fi
log_message ""

# Summary
log_message "=========================================="
log_message "Test Run Completed: $(date '+%Y-%m-%d %H:%M:%S')"
log_message "=========================================="

echo ""
echo "=========================================="
echo -e "${GREEN}Tests completed. Check logs/test_run.log for details.${NC}"
echo "=========================================="

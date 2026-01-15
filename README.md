# Secure Audit Tool - Dependency Security Remediation

## Overview

This project demonstrates dependency security auditing and remediation for a Python application. The original `input.py` contained several dependency security vulnerabilities that have been identified, analyzed, and fixed.

## Generated Files

| File | Purpose |
|------|---------|
| `input.py` | **Secured** version with all dependency vulnerabilities fixed |
| `input_backup.py` | **Original** vulnerable version (backup for comparison) |
| `report.json` | Detailed security audit report with all findings |
| `requirements.txt` | Secure dependencies for the fixed version |
| `requirements_insecure.txt` | Original vulnerable dependencies (for testing only) |
| `Dockerfile` | Container configuration for isolated testing |
| `setup.sh` | Environment setup script for Linux/macOS |
| `run_test.sh` | Test runner for Linux/macOS |
| `run_test.bat` | Test runner for Windows |
| `auto_test.py` | Automatic environment detection and validation script |
| `logs/test_run.log` | Test execution logs with timestamps |
| `logs/test_results.json` | Structured test results |

## Identified Dependency Security Risks

### Critical Severity

1. **`rsa` Library (CVE-2020-13757)**
   - **Risk**: Timing attack vulnerability in signature verification
   - **Impact**: Attackers can potentially forge RSA signatures
   - **Fix**: Replaced with `cryptography` library

2. **`python-jose` Library (CVE-2022-29217, CVE-2024-33663)**
   - **Risk**: Algorithm confusion attacks allowing JWT signature bypass
   - **Impact**: Authentication bypass, identity token forgery
   - **Fix**: Replaced with `PyJWT` library

### High Severity

3. **`six` Library (Python 2 Compatibility)**
   - **Risk**: Enables use of unsupported Python 2 runtime (EOL: 2020-01-01)
   - **Impact**: Exposure to unpatched Python 2 vulnerabilities
   - **Fix**: Removed, enforced Python 3.8+ requirement

4. **`requests` with `allow_redirects=True`**
   - **Risk**: Authorization header leakage on redirects (SSRF/credential theft)
   - **Impact**: Bearer tokens can be sent to malicious redirect targets
   - **Fix**: Disabled auto-redirects, implemented domain allowlist

### Medium Severity

5. **`urllib3` Unused Import**
   - **Risk**: Unnecessary attack surface
   - **Impact**: Low, but increases maintenance burden
   - **Fix**: Removed unused import

## Environment Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- (Optional) Docker for containerized testing

### Windows Setup

```cmd
REM Create and activate virtual environment
python -m venv venv
venv\Scripts\activate

REM Install secure dependencies
pip install -r requirements.txt

REM Create logs directory
mkdir logs
```

### Linux/macOS Setup

```bash
# Run the setup script
chmod +x setup.sh
./setup.sh

# Or manually:
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
mkdir -p logs
```

### Docker Setup

```bash
# Build the secure image
docker build -t secure-audit-tool .

# Run the container
docker run --rm secure-audit-tool
```

## Running Tests

### Using run_test Scripts

**Windows:**
```cmd
run_test.bat
```

**Linux/macOS:**
```bash
chmod +x run_test.sh
./run_test.sh
```

### Using auto_test.py (Recommended)

The `auto_test.py` script automatically:
1. Detects your operating system (Windows/Linux/Docker)
2. Sets up the appropriate environment
3. Installs required dependencies
4. Tests both the secure (`input.py`) and original (`input_backup.py`) versions
5. Compares security patterns between versions
6. Generates comprehensive logs

```bash
# Windows
python auto_test.py

# Linux/macOS
python3 auto_test.py

# Docker
docker run --rm secure-audit-tool python auto_test.py
```

## Interpreting Test Results

### Log File Location

After running tests, check: `logs/test_run.log`

### Log Entry Format

Each log entry includes:
- **Timestamp**: When the test was executed
- **File**: Which file was tested (`input.py` or `input_backup.py`)
- **Command**: The test command that was run
- **Output**: Command output
- **Exit Code**: 0 for success, non-zero for failure
- **Status**: `TEST PASSED` or `TEST FAILED`

### Final Status

At the end of the log, look for:
- **`TEST PASSED`**: All dependency security vulnerabilities have been successfully mitigated
- **`TEST FAILED`**: Some issues remain; review individual test results

### Example Log Output

```
================================================================================
Timestamp: 2026-01-15 10:30:45
File: input.py
Command: py_compile
Exit Code: 0
Output: Syntax OK
Status: TEST PASSED
================================================================================
```

## Security Comparison

| Aspect | Original (input_backup.py) | Secured (input.py) |
|--------|---------------------------|-------------------|
| RSA Library | `rsa` (vulnerable) | `cryptography` (secure) |
| JWT Library | `python-jose` (CVE) | `PyJWT` (patched) |
| Python 2 Support | Yes (`six`) | No (Python 3.8+) |
| Redirect Handling | Auto-follow with auth | Manual with validation |
| Unused Imports | `urllib3` | None |

## Detailed Security Report

See `report.json` for comprehensive details including:
- CVE identifiers
- Affected code locations
- Exploitability analysis
- Remediation strategies
- Transitive dependency risks

## Troubleshooting

### Import Errors

If you see import errors when running `input.py`:
```bash
pip install -r requirements.txt
```

### Virtual Environment Issues

Windows:
```cmd
python -m venv venv --clear
venv\Scripts\activate
pip install -r requirements.txt
```

Linux/macOS:
```bash
python3 -m venv venv --clear
source venv/bin/activate
pip install -r requirements.txt
```

### Docker Build Failures

Ensure Docker is running and try:
```bash
docker build --no-cache -t secure-audit-tool .
```

## License

This security audit and remediation project is provided for educational purposes.

## References

- [CVE-2020-13757](https://nvd.nist.gov/vuln/detail/CVE-2020-13757) - rsa timing attack
- [CVE-2022-29217](https://nvd.nist.gov/vuln/detail/CVE-2022-29217) - python-jose algorithm confusion
- [Python 2 EOL](https://www.python.org/doc/sunset-python-2/) - Python 2 End of Life
- [OWASP Dependency Check](https://owasp.org/www-project-dependency-check/)

# Dependency Security Hardening

## What was fixed
- Replaced legacy python-rsa verification with cryptography primitives in [input.py](input.py#L7-L34) to avoid PKCS#1 v1.5 padding-oracle weaknesses present in [input_backup.py](input_backup.py#L3-L18).
- Stopped bearer-token redirects and enforced HTTPS with timeouts for policy fetches in [input.py](input.py#L36-L55) to prevent credential leakage seen in [input_backup.py](input_backup.py#L20-L24).
- Pinned python-jose and added optional audience/issuer verification in [input.py](input.py#L57-L67) to reduce JWT misuse risk compared to [input_backup.py](input_backup.py#L26-L28).
- Removed unused urllib3/six dependencies (attack surface reduction) and pinned all dependencies in [requirements.txt](requirements.txt).
- Full issue-by-issue rationale is captured in [report.json](report.json).

## Generated files
- [input_backup.py](input_backup.py): Snapshot of the original code.
- [input.py](input.py): Secured implementation.
- [requirements.txt](requirements.txt): Pinned dependency versions.
- [Dockerfile](Dockerfile): Container build using python:3.12-slim.
- [setup.sh](setup.sh): Linux/macOS venv creation and dependency install.
- [run_test.sh](run_test.sh): Linux/macOS test runner; accepts optional target file argument.
- [run_test.bat](run_test.bat): Windows test runner; accepts optional target file argument.
- [auto_test.py](auto_test.py): Auto environment detection and dual-run validator for backup and secured code; logs to logs/test_run.log.
- [report.json](report.json): Dependency security issues and mitigations.

## Setup (Linux/macOS)
1. Ensure Python 3.12+ is available.
2. Run `./setup.sh` to create .venv and install pinned dependencies.

## Setup (Windows)
1. Ensure Python 3.12+ is available in PATH.
2. Run `run_test.bat input.py` once to bootstrap .venv and dependencies (installs quietly).

## Running tests manually
- Linux/macOS: `./run_test.sh input.py` (or `input_backup.py`).
- Windows: `run_test.bat input.py` (or `input_backup.py`).

## Automatic validation
- `python auto_test.py` detects Windows/Linux/Docker, prepares the environment, runs both [input_backup.py](input_backup.py) and [input.py](input.py), and writes logs to [logs/test_run.log](logs/test_run.log).

## Logs
- Each log entry includes timestamp, file, command, output, exit_code, and ends with TEST PASSED or TEST FAILED.
- Inspect [logs/test_run.log](logs/test_run.log) after running auto_test.py or the test scripts to verify outcomes.

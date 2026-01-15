# 🔐 Secure Dependency Audit for `input.py`

## 📁 Generated Files & Purpose
| File | Purpose |
|------|---------|
| `input.py` | 🔧 Hardened implementation using `cryptography` + `PyJWT`, safe requests usage, no hard-coded secrets. |
| `input_backup.py` | 🗄️ Original code snapshot (pre-mitigation) for back-compat testing. |
| `requirements.txt` | 📦 Pinned secure dependencies for the hardened code. |
| `requirements_legacy.txt` | 📦 Pinned legacy deps to run `input_backup.py` in an isolated venv (legacy surface kept out of production venv). |
| `Dockerfile` | 🐳 Reproducible container with secure deps (Python 3.12-slim). |
| `setup.sh` | 🛠️ POSIX setup helper (`VENV_DIR`, `REQS` env vars supported). |
| `run_test.sh` | ▶️ POSIX test runner; installs deps if needed; respects `SETUP_ONLY`, `VENV_DIR`, `REQS`. |
| `run_test.bat` | ▶️ Windows test runner; installs deps if needed; respects `SETUP_ONLY`, `VENV_DIR`, `REQS`. |
| `auto_test.py` | 🤖 Auto-detects OS/Docker, sets up envs (legacy + secure), runs both scripts, logs to `logs/test_run.log`. |
| `logs/test_run.log` | 🧾 Pretty-printed execution log with timestamps, commands, outputs, exit codes, and `TEST PASSED/FAILED` lines. |
| `report.json` | 📋 Detailed dependency security findings, severities, and mitigations. |

## ⚠️ Dependency Security Risks (Summary)
- **`rsa` (python-rsa)**: Legacy crypto lib with known CVEs (e.g., timing/padding oracles). Even verify-only usage is a policy risk. ✅ Mitigated by switching to `cryptography` with explicit hash allowlist.
- **`requests` + redirects**: Auto-redirects with Bearer tokens can leak creds cross-host (CVE-2018-18074 class), no timeouts. ✅ Mitigated by disabling redirects by default, same-host guard, timeouts, externalized token.
- **Hard-coded secret**: `secret-token-123` embedded in code. ✅ Mitigated by reading `POLICY_API_TOKEN` env var / function parameter.
- **`python-jose`**: Broader attack surface, transitive deps (`ecdsa`) with past CVEs; minimal header checks. ✅ Mitigated by `PyJWT` with header alg enforcement.
- **Unpinned `urllib3` / unused imports**: Potential CRLF/ReDoS issues in old versions. ✅ Removed direct import; pinned `urllib3==2.2.3` via requirements.
- **Unnecessary `six`**: Extra supply-chain surface. ✅ Replaced with `sys.version_info`.

See `report.json` for full details, affected lines, severity, and remediation rationale.

## 🚀 Setup Instructions
### 🐧 Linux/macOS
```bash
chmod +x setup.sh run_test.sh
./setup.sh                 # uses VENV_DIR=.venv, REQS=requirements.txt by default
```
Variables you can override:
- `VENV_DIR=.venv_secure` (custom venv path)
- `REQS=requirements_legacy.txt` (to prep legacy env)
- `PYTHON_BIN=python3.12` (alternate interpreter)

### 🪟 Windows
```bat
run_test.bat SETUP_ONLY=1   REM sets up venv (.venv) & installs requirements.txt
```
Override via environment variables before calling `run_test.bat`:
- `SET VENV_DIR=.venv_secure`
- `SET REQS=requirements_legacy.txt`

## ✅ Running Dependency-Related Tests
### POSIX
```bash
./run_test.sh              # installs deps (if needed) and runs secured input.py
SETUP_ONLY=1 ./run_test.sh # just set up env
```

### Windows
```bat
run_test.bat               REM installs deps (if needed) and runs secured input.py
SET SETUP_ONLY=1 & run_test.bat  REM just set up env
```

## 🤖 Automatic Validation (`auto_test.py`)
- Detects OS/Docker, sets up **two isolated venvs**: `.venv_legacy` (for `input_backup.py`) and `.venv` (for `input.py`).
- Uses existing scripts (`setup.sh` / `run_test.bat`) with `VENV_DIR`, `REQS`, `SETUP_ONLY` env vars.
- Runs both scripts and logs results to `logs/test_run.log`.

Run:
```bash
python auto_test.py  # Windows/macOS/Linux
```

### 🧾 Interpreting `logs/test_run.log`
Each entry includes:
- `timestamp`, `file` (script or phase label), `command`, `exit_code`, `output`
- Followed by a line: `TEST PASSED` or `TEST FAILED`

> Earlier failures (e.g., missing legacy deps) are retained for auditability. The final entries show successful runs for both `input_backup.py:LEGACY` and `input.py:SECURE`.

## 🔧 Notes on Dependency Choices
- **Secure stack**: `requests==2.32.3`, `urllib3==2.2.3`, `cryptography==43.0.1`, `PyJWT==2.9.0`
- **Legacy compatibility** (isolated): `rsa==4.9`, `python-jose==3.3.0`, `six==1.16.0`, `requests==2.32.3`, `urllib3==2.2.3`
- Keep legacy deps out of production runtime; use them only for regression tests.

## 🐳 Docker
Build and run:
```bash
docker build -t secure-audit .
docker run --rm secure-audit
```
The image uses Python 3.12-slim, installs `requirements.txt`, and runs `input.py` by default.

---
For detailed issue descriptions and rationale, consult `report.json`.

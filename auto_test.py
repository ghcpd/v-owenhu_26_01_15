import json
import os
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Union

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "test_run.log"
ROOT = Path(__file__).parent

IS_WINDOWS = os.name == "nt"
IS_DOCKER = Path("/.dockerenv").exists()

LEGACY_VENV = ".venv_legacy"
SECURE_VENV = ".venv"
LEGACY_REQS = "requirements_legacy.txt"
SECURE_REQS = "requirements.txt"


def timestamp() -> str:
    return datetime.now(timezone.utc).isoformat()


def ensure_dirs() -> None:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    (ROOT / "local_data").mkdir(parents=True, exist_ok=True)


def shlex_join(cmd: List[str]) -> str:
    try:
        import shlex

        return shlex.join(cmd)
    except Exception:
        return " ".join(cmd)


def run_command(cmd: Union[str, List[str]], env=None, cwd=None):
    """Run a command capturing stdout/stderr and return CompletedProcess."""
    if isinstance(cmd, list):
        cmd_display = shlex_join(cmd)
    else:
        cmd_display = cmd
    result = subprocess.run(
        cmd,
        shell=isinstance(cmd, str),
        capture_output=True,
        text=True,
        cwd=cwd,
        env=env,
    )
    return cmd_display, result


def log_result(file_name: str, command: str, result: subprocess.CompletedProcess) -> None:
    entry = {
        "timestamp": timestamp(),
        "file": file_name,
        "command": command,
        "exit_code": result.returncode,
        "output": result.stdout + result.stderr,
    }
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, indent=2))
        fh.write("\n")
        status_line = "TEST PASSED" if result.returncode == 0 else "TEST FAILED"
        fh.write(status_line + "\n\n")


def venv_python(venv_dir: str) -> str:
    if IS_WINDOWS:
        candidate = ROOT / venv_dir / "Scripts" / "python.exe"
    else:
        candidate = ROOT / venv_dir / "bin" / "python"
    return str(candidate) if candidate.exists() else sys.executable


def setup_environment(venv_dir: str, reqs: str, label: str) -> None:
    env = {**os.environ, "VENV_DIR": venv_dir, "REQS": reqs, "SETUP_ONLY": "1"}
    if IS_WINDOWS:
        cmd = f"SET VENV_DIR={venv_dir}&& SET REQS={reqs}&& SET SETUP_ONLY=1&& call run_test.bat"
        command_display, result = run_command(cmd, env=env)
    else:
        setup_script = ROOT / "setup.sh"
        if setup_script.exists():
            command_display, result = run_command(["bash", str(setup_script)], env=env)
        else:
            command_display, result = run_command(["bash", "run_test.sh"], env=env)
    log_result(f"ENV_SETUP_{label}", command_display, result)
    if result.returncode != 0:
        raise SystemExit(f"Environment setup failed for {label}; see logs/test_run.log")


def run_script(script_path: Path, venv_dir: str, label: str) -> None:
    cmd = [venv_python(venv_dir), str(script_path)]
    command_display, result = run_command(cmd)
    log_result(f"{script_path.name}:{label}", command_display, result)
    if result.returncode != 0:
        raise SystemExit(f"Test failed for {script_path.name} ({label}); see logs/test_run.log")


def main() -> None:
    ensure_dirs()
    # Legacy environment for original file
    setup_environment(LEGACY_VENV, LEGACY_REQS, "LEGACY")
    run_script(ROOT / "input_backup.py", LEGACY_VENV, "LEGACY")

    # Secure environment for hardened file
    setup_environment(SECURE_VENV, SECURE_REQS, "SECURE")
    run_script(ROOT / "input.py", SECURE_VENV, "SECURE")

    print("All tests completed; see logs/test_run.log")


if __name__ == "__main__":
    main()

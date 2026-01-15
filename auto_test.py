import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

LOG_PATH = Path("logs/test_run.log")


def detect_environment():
    if os.path.exists("/.dockerenv"):
        return "docker"
    if os.name == "nt":
        return "windows"
    return "linux"


def ensure_setup(env):
    if env == "windows":
        if not Path(".venv").exists():
            subprocess.run(["python", "-m", "venv", ".venv"], check=True)
        python_cmd = str(Path(".venv") / "Scripts" / "python.exe")
        subprocess.run([python_cmd, "-m", "pip", "install", "--upgrade", "pip"], check=True)
        subprocess.run([python_cmd, "-m", "pip", "install", "--no-deps", "--no-cache-dir", "-r", "requirements.txt"], check=True)
        return python_cmd

    # linux or docker
    if not Path(".venv").exists():
        subprocess.run(["bash", "setup.sh"], check=True)
    python_cmd = str(Path(".venv") / "bin" / "python")
    return python_cmd


def log_result(label, cmd, result):
    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).isoformat()
    status = "TEST PASSED" if result.returncode == 0 else "TEST FAILED"
    output = (result.stdout or "") + (result.stderr or "")
    with LOG_PATH.open("a", encoding="utf-8") as log_file:
        log_file.write(f"[{timestamp}] file={label} cmd={' '.join(cmd)}\n")
        if output.strip():
            log_file.write(output.strip() + "\n")
        log_file.write(f"exit_code={result.returncode}\n")
        log_file.write(f"{status}\n\n")


def run_target(python_cmd, target):
    cmd = [python_cmd, target]
    result = subprocess.run(cmd, capture_output=True, text=True)
    log_result(target, cmd, result)
    return result.returncode


def main():
    env = detect_environment()
    python_cmd = ensure_setup(env)
    failures = 0
    for target in ("input_backup.py", "input.py"):
        failures += int(run_target(python_cmd, target) != 0)
    if failures:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

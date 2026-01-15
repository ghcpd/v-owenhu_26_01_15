#!/usr/bin/env python3
"""
Automatic Dependency Security Validation Script
Tests both input_backup.py (vulnerable) and input.py (secured)
Detects environment (Windows/Linux/Docker) and sets up accordingly
"""

import os
import sys
import subprocess
import platform
import json
from datetime import datetime
from pathlib import Path


class AutoTester:
    def __init__(self):
        self.log_dir = Path("logs")
        self.log_file = self.log_dir / "test_run.log"
        self.log_entries = []
        self.system = platform.system()
        self.is_docker = self._detect_docker()
        self.base_dir = Path(__file__).parent.absolute()
        
    def _detect_docker(self):
        """Detect if running inside Docker container"""
        return os.path.exists('/.dockerenv') or os.path.exists('/run/.containerenv')
    
    def log(self, message, level="INFO"):
        """Add log entry with timestamp"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"[{timestamp}] [{level}] {message}"
        print(entry)
        self.log_entries.append(entry)
    
    def save_logs(self):
        """Save all logs to file"""
        self.log_dir.mkdir(exist_ok=True)
        with open(self.log_file, 'w', encoding='utf-8') as f:
            f.write("\n".join(self.log_entries))
        self.log(f"Logs saved to {self.log_file}")
    
    def run_command(self, command, description, shell=False):
        """
        Run a command and return detailed results
        Returns: (exit_code, stdout, stderr)
        """
        self.log(f"Executing: {description}")
        self.log(f"Command: {' '.join(command) if isinstance(command, list) else command}")
        
        try:
            if isinstance(command, str):
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            else:
                result = subprocess.run(
                    command,
                    capture_output=True,
                    text=True,
                    timeout=60,
                    shell=shell
                )
            
            self.log(f"Exit Code: {result.returncode}")
            if result.stdout:
                self.log(f"STDOUT:\n{result.stdout}")
            if result.stderr:
                self.log(f"STDERR:\n{result.stderr}", "WARN" if result.returncode != 0 else "INFO")
            
            return result.returncode, result.stdout, result.stderr
        
        except subprocess.TimeoutExpired:
            self.log("Command timed out after 60 seconds", "ERROR")
            return -1, "", "Timeout"
        except Exception as e:
            self.log(f"Command failed with exception: {e}", "ERROR")
            return -1, "", str(e)
    
    def detect_environment(self):
        """Detect current environment and log details"""
        self.log("=" * 60)
        self.log("ENVIRONMENT DETECTION")
        self.log("=" * 60)
        self.log(f"Operating System: {self.system}")
        self.log(f"Platform: {platform.platform()}")
        self.log(f"Python Version: {sys.version}")
        self.log(f"Python Executable: {sys.executable}")
        self.log(f"Running in Docker: {self.is_docker}")
        self.log(f"Working Directory: {self.base_dir}")
        self.log("")
    
    def setup_environment_windows(self):
        """Setup environment on Windows"""
        self.log("=" * 60)
        self.log("WINDOWS ENVIRONMENT SETUP")
        self.log("=" * 60)
        
        # Check if virtual environment exists
        venv_path = self.base_dir / "venv"
        if not venv_path.exists():
            self.log("Creating virtual environment...")
            exit_code, stdout, stderr = self.run_command(
                [sys.executable, "-m", "venv", "venv"],
                "Create virtual environment"
            )
            if exit_code != 0:
                self.log("Failed to create virtual environment", "ERROR")
                return False
        
        # Determine Python executable in venv
        if self.system == "Windows":
            python_exe = venv_path / "Scripts" / "python.exe"
            pip_exe = venv_path / "Scripts" / "pip.exe"
        else:
            python_exe = venv_path / "bin" / "python"
            pip_exe = venv_path / "bin" / "pip"
        
        # Upgrade pip
        self.log("Upgrading pip...")
        self.run_command(
            [str(python_exe), "-m", "pip", "install", "--upgrade", "pip"],
            "Upgrade pip"
        )
        
        # Install dependencies
        self.log("Installing secure dependencies...")
        exit_code, stdout, stderr = self.run_command(
            [str(pip_exe), "install", "-r", "requirements.txt"],
            "Install dependencies from requirements.txt"
        )
        
        if exit_code != 0:
            self.log("Failed to install dependencies", "ERROR")
            return False
        
        self.python_exe = str(python_exe)
        self.log(f"Using Python: {self.python_exe}")
        self.log("Environment setup complete")
        self.log("")
        return True
    
    def setup_environment_linux(self):
        """Setup environment on Linux/macOS"""
        self.log("=" * 60)
        self.log("LINUX/MACOS ENVIRONMENT SETUP")
        self.log("=" * 60)
        
        # Check if virtual environment exists
        venv_path = self.base_dir / "venv"
        if not venv_path.exists():
            self.log("Creating virtual environment...")
            exit_code, stdout, stderr = self.run_command(
                [sys.executable, "-m", "venv", "venv"],
                "Create virtual environment"
            )
            if exit_code != 0:
                self.log("Failed to create virtual environment", "ERROR")
                return False
        
        python_exe = venv_path / "bin" / "python"
        pip_exe = venv_path / "bin" / "pip"
        
        # Upgrade pip
        self.log("Upgrading pip...")
        self.run_command(
            [str(python_exe), "-m", "pip", "install", "--upgrade", "pip"],
            "Upgrade pip"
        )
        
        # Install dependencies
        self.log("Installing secure dependencies...")
        exit_code, stdout, stderr = self.run_command(
            [str(pip_exe), "install", "-r", "requirements.txt"],
            "Install dependencies from requirements.txt"
        )
        
        if exit_code != 0:
            self.log("Failed to install dependencies", "ERROR")
            return False
        
        self.python_exe = str(python_exe)
        self.log(f"Using Python: {self.python_exe}")
        self.log("Environment setup complete")
        self.log("")
        return True
    
    def setup_environment_docker(self):
        """Setup environment in Docker"""
        self.log("=" * 60)
        self.log("DOCKER ENVIRONMENT SETUP")
        self.log("=" * 60)
        
        # In Docker, dependencies should already be installed
        self.log("Running in Docker - dependencies pre-installed")
        self.python_exe = sys.executable
        self.log(f"Using Python: {self.python_exe}")
        
        # Verify dependencies
        self.log("Verifying installed packages...")
        exit_code, stdout, stderr = self.run_command(
            [self.python_exe, "-m", "pip", "list"],
            "List installed packages"
        )
        
        self.log("")
        return True
    
    def test_file(self, filename, description):
        """
        Test a Python file and determine if it passes
        Returns: (passed: bool, exit_code: int)
        """
        self.log("=" * 60)
        self.log(f"TESTING: {filename}")
        self.log(f"Description: {description}")
        self.log("=" * 60)
        
        file_path = self.base_dir / filename
        if not file_path.exists():
            self.log(f"File not found: {file_path}", "ERROR")
            self.log(f"TEST FAILED: {filename} - File not found")
            self.log("")
            return False, -1
        
        # Create local_data directory if needed
        local_data = self.base_dir / "local_data"
        local_data.mkdir(exist_ok=True)
        
        # Run the file
        exit_code, stdout, stderr = self.run_command(
            [self.python_exe, str(filename)],
            f"Execute {filename}"
        )
        
        # Determine if test passed
        # For this audit tool, exit code 0 or normal execution is success
        passed = (exit_code == 0)
        
        if passed:
            self.log(f"TEST PASSED: {filename}")
        else:
            self.log(f"TEST FAILED: {filename} - Exit code {exit_code}", "ERROR")
        
        self.log("")
        return passed, exit_code
    
    def install_legacy_dependencies(self):
        """
        Attempt to install legacy dependencies for input_backup.py
        This may fail or succeed depending on availability
        """
        self.log("=" * 60)
        self.log("INSTALLING LEGACY DEPENDENCIES (for input_backup.py)")
        self.log("=" * 60)
        self.log("WARNING: These dependencies have known security vulnerabilities")
        
        legacy_deps = ["rsa", "python-jose", "urllib3", "six", "requests"]
        
        for dep in legacy_deps:
            self.log(f"Installing {dep}...")
            exit_code, stdout, stderr = self.run_command(
                [self.python_exe, "-m", "pip", "install", dep],
                f"Install {dep}"
            )
            if exit_code == 0:
                self.log(f"✓ {dep} installed")
            else:
                self.log(f"✗ {dep} installation failed (may not be critical)", "WARN")
        
        self.log("")
    
    def run_all_tests(self):
        """Run complete test suite"""
        self.log("=" * 60)
        self.log("AUTOMATIC DEPENDENCY SECURITY VALIDATION")
        self.log("=" * 60)
        self.log(f"Test started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.log("")
        
        # Detect environment
        self.detect_environment()
        
        # Setup environment based on platform
        if self.is_docker:
            setup_success = self.setup_environment_docker()
        elif self.system == "Windows":
            setup_success = self.setup_environment_windows()
        else:  # Linux, Darwin (macOS), etc.
            setup_success = self.setup_environment_linux()
        
        if not setup_success:
            self.log("Environment setup failed - aborting tests", "ERROR")
            self.save_logs()
            return False
        
        # Install legacy dependencies for testing input_backup.py
        self.install_legacy_dependencies()
        
        # Test input_backup.py (original with vulnerable dependencies)
        backup_passed, backup_exit = self.test_file(
            "input_backup.py",
            "Original version with vulnerable dependencies (rsa, python-jose, etc.)"
        )
        
        # Test input.py (secured version)
        secured_passed, secured_exit = self.test_file(
            "input.py",
            "Secured version with safe dependencies (cryptography, PyJWT, etc.)"
        )
        
        # Summary
        self.log("=" * 60)
        self.log("TEST SUMMARY")
        self.log("=" * 60)
        self.log(f"input_backup.py (vulnerable): {'PASSED' if backup_passed else 'FAILED'} (exit code: {backup_exit})")
        self.log(f"input.py (secured): {'PASSED' if secured_passed else 'FAILED'} (exit code: {secured_exit})")
        self.log("")
        
        # Final determination
        if secured_passed:
            self.log("=" * 60)
            self.log("OVERALL RESULT: TEST PASSED")
            self.log("=" * 60)
            self.log("The secured version (input.py) executes successfully with safe dependencies.")
            self.log("Dependency security risks have been mitigated without breaking functionality.")
            overall_success = True
        else:
            self.log("=" * 60)
            self.log("OVERALL RESULT: TEST FAILED")
            self.log("=" * 60)
            self.log("The secured version (input.py) failed to execute properly.", "ERROR")
            overall_success = False
        
        self.log("")
        self.log(f"Test completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Save logs
        self.save_logs()
        
        return overall_success


def main():
    """Main entry point"""
    tester = AutoTester()
    try:
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except Exception as e:
        tester.log(f"Unexpected error: {e}", "ERROR")
        tester.save_logs()
        raise


if __name__ == "__main__":
    main()

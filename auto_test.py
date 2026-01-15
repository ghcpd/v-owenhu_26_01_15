#!/usr/bin/env python3
"""
auto_test.py - Automatic Dependency Security Validation Script

This script:
1. Detects the current environment (Windows/Linux/Docker)
2. Sets up the corresponding environment using generated scripts
3. Runs tests on both input_backup.py (vulnerable) and input.py (secured)
4. Saves all output logs to logs/test_run.log with timestamps
5. Reports TEST PASSED or TEST FAILED based on actual results
"""

import os
import sys
import subprocess
import platform
import shutil
import json
from datetime import datetime
from pathlib import Path


class DependencySecurityTester:
    """Automated testing for dependency security validation."""
    
    def __init__(self):
        self.script_dir = Path(__file__).parent.absolute()
        self.logs_dir = self.script_dir / "logs"
        self.log_file = self.logs_dir / "test_run.log"
        self.environment = self._detect_environment()
        self.test_results = {
            "secure_version": [],
            "backup_version": [],
            "summary": {}
        }
        
    def _detect_environment(self):
        """Detect the current runtime environment."""
        # Check if running in Docker
        if os.path.exists("/.dockerenv") or os.environ.get("DOCKER_CONTAINER"):
            return "docker"
        
        # Check OS
        system = platform.system().lower()
        if system == "windows":
            return "windows"
        elif system in ("linux", "darwin"):
            return "linux"
        else:
            return "unknown"
    
    def _ensure_logs_dir(self):
        """Ensure logs directory exists."""
        self.logs_dir.mkdir(exist_ok=True)
        
    def _log(self, message, also_print=True):
        """Write message to log file and optionally print."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}"
        
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry + "\n")
        
        if also_print:
            print(log_entry)
    
    def _log_test_result(self, file_name, command, output, exit_code, passed):
        """Log a test result with all required fields."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        status = "TEST PASSED" if passed else "TEST FAILED"
        
        log_entry = f"""
================================================================================
Timestamp: {timestamp}
File: {file_name}
Command: {command}
Exit Code: {exit_code}
Output:
{output}
Status: {status}
================================================================================
"""
        with open(self.log_file, "a", encoding="utf-8") as f:
            f.write(log_entry)
        
        print(f"[{timestamp}] {file_name}: {status}")
        return {"timestamp": timestamp, "file": file_name, "command": command, 
                "exit_code": exit_code, "passed": passed, "status": status}
    
    def _run_command(self, command, cwd=None, timeout=120):
        """Run a command and return output, exit code."""
        try:
            if isinstance(command, str):
                # Use shell on Windows, not on Linux
                use_shell = self.environment == "windows"
                result = subprocess.run(
                    command,
                    shell=use_shell,
                    cwd=cwd or self.script_dir,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
            else:
                result = subprocess.run(
                    command,
                    cwd=cwd or self.script_dir,
                    capture_output=True,
                    text=True,
                    timeout=timeout
                )
            
            output = result.stdout + result.stderr
            return output.strip(), result.returncode
        except subprocess.TimeoutExpired:
            return "Command timed out", -1
        except Exception as e:
            return str(e), -1
    
    def _get_python_cmd(self):
        """Get the Python command for the current environment."""
        if self.environment == "windows":
            # Check if venv exists
            venv_python = self.script_dir / "venv" / "Scripts" / "python.exe"
            if venv_python.exists():
                return str(venv_python)
            return "python"
        else:
            venv_python = self.script_dir / "venv" / "bin" / "python"
            if venv_python.exists():
                return str(venv_python)
            return "python3"
    
    def _get_pip_cmd(self):
        """Get the pip command for the current environment."""
        if self.environment == "windows":
            venv_pip = self.script_dir / "venv" / "Scripts" / "pip.exe"
            if venv_pip.exists():
                return str(venv_pip)
            return "pip"
        else:
            venv_pip = self.script_dir / "venv" / "bin" / "pip"
            if venv_pip.exists():
                return str(venv_pip)
            return "pip3"
    
    def setup_environment(self):
        """Set up the test environment based on detected OS."""
        self._log(f"Setting up environment for: {self.environment}")
        
        if self.environment == "windows":
            return self._setup_windows()
        elif self.environment == "linux":
            return self._setup_linux()
        elif self.environment == "docker":
            return self._setup_docker()
        else:
            self._log("Unknown environment, attempting generic setup")
            return self._setup_generic()
    
    def _setup_windows(self):
        """Set up Windows environment."""
        self._log("Creating Windows virtual environment...")
        
        # Create venv if not exists
        venv_path = self.script_dir / "venv"
        if not venv_path.exists():
            output, code = self._run_command(f"python -m venv venv")
            if code != 0:
                self._log(f"Failed to create venv: {output}")
                return False
        
        # Install secure dependencies
        pip_cmd = self._get_pip_cmd()
        self._log("Installing secure dependencies...")
        output, code = self._run_command(f'"{pip_cmd}" install -r requirements.txt')
        if code != 0:
            self._log(f"Failed to install dependencies: {output}")
            return False
        
        self._log("Windows environment setup complete")
        return True
    
    def _setup_linux(self):
        """Set up Linux/macOS environment."""
        self._log("Creating Linux/macOS virtual environment...")
        
        # Create venv if not exists
        venv_path = self.script_dir / "venv"
        if not venv_path.exists():
            output, code = self._run_command("python3 -m venv venv")
            if code != 0:
                self._log(f"Failed to create venv: {output}")
                return False
        
        # Install secure dependencies
        pip_cmd = self._get_pip_cmd()
        self._log("Installing secure dependencies...")
        output, code = self._run_command(f"{pip_cmd} install -r requirements.txt")
        if code != 0:
            self._log(f"Failed to install dependencies: {output}")
            return False
        
        self._log("Linux/macOS environment setup complete")
        return True
    
    def _setup_docker(self):
        """Docker environment - dependencies should already be installed."""
        self._log("Docker environment detected - using pre-installed dependencies")
        return True
    
    def _setup_generic(self):
        """Generic fallback setup."""
        self._log("Attempting generic Python setup...")
        output, code = self._run_command("pip install -r requirements.txt")
        return code == 0
    
    def test_secure_version(self):
        """Test the secured input.py file."""
        self._log("\n" + "="*60)
        self._log("TESTING SECURE VERSION: input.py")
        self._log("="*60)
        
        python_cmd = self._get_python_cmd()
        results = []
        
        # Test 1: Syntax check
        self._log("Test 1: Syntax validation...")
        cmd = f'"{python_cmd}" -m py_compile input.py'
        output, code = self._run_command(cmd)
        passed = code == 0
        result = self._log_test_result("input.py", "py_compile", output or "Syntax OK", code, passed)
        results.append(result)
        
        # Test 2: Import test
        self._log("Test 2: Import validation...")
        cmd = f'"{python_cmd}" -c "import input; print(\'Secure import successful\')"'
        output, code = self._run_command(cmd)
        passed = code == 0 and "error" not in output.lower()
        result = self._log_test_result("input.py", "import test", output, code, passed)
        results.append(result)
        
        # Test 3: Execution test
        self._log("Test 3: Execution test...")
        cmd = f'"{python_cmd}" input.py'
        output, code = self._run_command(cmd)
        # Expected output includes "Target path does not exist" which is OK
        passed = code == 0
        result = self._log_test_result("input.py", "python input.py", output, code, passed)
        results.append(result)
        
        # Test 4: Verify secure dependencies are used
        self._log("Test 4: Secure dependency verification...")
        cmd = f'"{python_cmd}" -c "from cryptography.hazmat.primitives import hashes; import jwt; print(\'Secure deps OK\')"'
        output, code = self._run_command(cmd)
        passed = code == 0
        result = self._log_test_result("input.py", "secure dependency check", output, code, passed)
        results.append(result)
        
        # Test 5: Verify no vulnerable imports
        self._log("Test 5: Vulnerable import absence check...")
        cmd = f'"{python_cmd}" -c "import ast; code=open(\'input.py\').read(); tree=ast.parse(code); imports=[n.names[0].name for n in ast.walk(tree) if isinstance(n, ast.Import)]; vuln=[\'rsa\',\'six\']; found=[i for i in imports if i in vuln]; print(\'Found vulnerable:\', found) if found else print(\'No vulnerable imports\')"'
        output, code = self._run_command(cmd)
        passed = code == 0 and "No vulnerable imports" in output
        result = self._log_test_result("input.py", "vulnerable import check", output, code, passed)
        results.append(result)
        
        self.test_results["secure_version"] = results
        return all(r["passed"] for r in results)
    
    def test_backup_version(self):
        """Test the original vulnerable input_backup.py file."""
        self._log("\n" + "="*60)
        self._log("TESTING BACKUP VERSION: input_backup.py")
        self._log("="*60)
        
        python_cmd = self._get_python_cmd()
        pip_cmd = self._get_pip_cmd()
        results = []
        
        # First, install insecure dependencies for testing
        self._log("Installing insecure dependencies for backup testing...")
        output, code = self._run_command(f'"{pip_cmd}" install -r requirements_insecure.txt')
        
        # Test 1: Syntax check (should pass - syntax is valid)
        self._log("Test 1: Syntax validation...")
        cmd = f'"{python_cmd}" -m py_compile input_backup.py'
        output, code = self._run_command(cmd)
        passed = code == 0
        result = self._log_test_result("input_backup.py", "py_compile", output or "Syntax OK", code, passed)
        results.append(result)
        
        # Test 2: Import test (should work with insecure deps installed)
        self._log("Test 2: Import validation...")
        cmd = f'"{python_cmd}" -c "import input_backup; print(\'Backup import successful\')"'
        output, code = self._run_command(cmd)
        passed = code == 0
        result = self._log_test_result("input_backup.py", "import test", output, code, passed)
        results.append(result)
        
        # Test 3: Execution test
        self._log("Test 3: Execution test...")
        cmd = f'"{python_cmd}" input_backup.py'
        output, code = self._run_command(cmd)
        passed = code == 0
        result = self._log_test_result("input_backup.py", "python input_backup.py", output, code, passed)
        results.append(result)
        
        # Test 4: Verify vulnerable dependencies ARE present
        self._log("Test 4: Vulnerable dependency presence check...")
        cmd = f'"{python_cmd}" -c "import rsa; from jose import jwt; import six; print(\'Vulnerable deps present\')"'
        output, code = self._run_command(cmd)
        # This should PASS (finding vulnerable deps) to confirm backup uses them
        passed = code == 0
        result = self._log_test_result("input_backup.py", "vulnerable dependency check", output, code, passed)
        results.append(result)
        
        # Test 5: Check for insecure patterns in backup
        self._log("Test 5: Insecure pattern detection...")
        cmd = f'"{python_cmd}" -c "import re; code=open(\'input_backup.py\').read(); insecure=[\'allow_redirects=True\', \'import rsa\', \'from jose import\', \'import six\']; found=[p for p in insecure if p in code]; print(\'Insecure patterns found:\', len(found))"'
        output, code = self._run_command(cmd)
        # We expect to find insecure patterns in backup
        passed = code == 0 and "Insecure patterns found: 4" in output
        result = self._log_test_result("input_backup.py", "insecure pattern check", output, code, passed)
        results.append(result)
        
        # Reinstall secure dependencies
        self._log("Reinstalling secure dependencies...")
        self._run_command(f'"{pip_cmd}" install -r requirements.txt')
        
        self.test_results["backup_version"] = results
        return True  # Backup tests confirm vulnerabilities exist
    
    def run_comparison_tests(self):
        """Run comparison tests between secure and backup versions."""
        self._log("\n" + "="*60)
        self._log("COMPARISON TESTS")
        self._log("="*60)
        
        python_cmd = self._get_python_cmd()
        
        # Compare file contents for security patterns
        self._log("Comparing security patterns...")
        
        secure_file = self.script_dir / "input.py"
        backup_file = self.script_dir / "input_backup.py"
        
        with open(secure_file, "r", encoding="utf-8") as f:
            secure_content = f.read()
        
        with open(backup_file, "r", encoding="utf-8") as f:
            backup_content = f.read()
        
        # Security pattern checks
        security_improvements = {
            "removed_rsa": "import rsa" in backup_content and "import rsa" not in secure_content,
            "removed_jose": "from jose import" in backup_content and "from jose import" not in secure_content,
            "removed_six": "import six" in backup_content and "import six" not in secure_content,
            "fixed_redirects": "allow_redirects=True" in backup_content and "allow_redirects=False" in secure_content,
            "added_cryptography": "cryptography" not in backup_content and "cryptography" in secure_content,
            "added_pyjwt": "from jose import jwt" in backup_content and "import jwt" in secure_content,
        }
        
        for check, passed in security_improvements.items():
            status = "✓ SECURED" if passed else "✗ NOT FIXED"
            self._log(f"  {check}: {status}")
        
        return all(security_improvements.values())
    
    def generate_summary(self):
        """Generate and log the test summary."""
        self._log("\n" + "="*60)
        self._log("TEST SUMMARY")
        self._log("="*60)
        
        secure_passed = sum(1 for r in self.test_results["secure_version"] if r["passed"])
        secure_total = len(self.test_results["secure_version"])
        
        backup_passed = sum(1 for r in self.test_results["backup_version"] if r["passed"])
        backup_total = len(self.test_results["backup_version"])
        
        self._log(f"Secure Version (input.py): {secure_passed}/{secure_total} tests passed")
        self._log(f"Backup Version (input_backup.py): {backup_passed}/{backup_total} tests passed")
        
        # Final verdict
        all_secure_passed = secure_passed == secure_total
        
        self._log("\n" + "="*60)
        if all_secure_passed:
            self._log("FINAL STATUS: TEST PASSED")
            self._log("Dependency security vulnerabilities have been successfully mitigated.")
        else:
            self._log("FINAL STATUS: TEST FAILED")
            self._log("Some dependency security tests did not pass. Review logs for details.")
        self._log("="*60)
        
        self.test_results["summary"] = {
            "secure_version_passed": all_secure_passed,
            "secure_tests": f"{secure_passed}/{secure_total}",
            "backup_tests": f"{backup_passed}/{backup_total}",
            "final_status": "TEST PASSED" if all_secure_passed else "TEST FAILED"
        }
        
        return all_secure_passed


def main():
    """Main entry point for automatic testing."""
    print("\n" + "="*60)
    print("AUTOMATIC DEPENDENCY SECURITY VALIDATION")
    print("="*60 + "\n")
    
    tester = DependencySecurityTester()
    
    # Ensure logs directory exists
    tester._ensure_logs_dir()
    
    # Clear log file
    with open(tester.log_file, "w", encoding="utf-8") as f:
        f.write(f"Dependency Security Test Log\n")
        f.write(f"Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Environment: {tester.environment}\n")
        f.write("="*60 + "\n\n")
    
    tester._log(f"Detected environment: {tester.environment}")
    tester._log(f"Script directory: {tester.script_dir}")
    
    # Setup environment
    if not tester.setup_environment():
        tester._log("Environment setup failed!")
        sys.exit(1)
    
    # Run tests on secure version
    secure_success = tester.test_secure_version()
    
    # Run tests on backup version
    tester.test_backup_version()
    
    # Run comparison tests
    tester.run_comparison_tests()
    
    # Generate summary
    final_result = tester.generate_summary()
    
    # Save results to JSON
    results_file = tester.script_dir / "logs" / "test_results.json"
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(tester.test_results, f, indent=2)
    tester._log(f"\nDetailed results saved to: {results_file}")
    tester._log(f"Full log saved to: {tester.log_file}")
    
    # Exit with appropriate code
    sys.exit(0 if final_result else 1)


if __name__ == "__main__":
    main()

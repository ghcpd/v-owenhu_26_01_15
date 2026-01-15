@echo off
REM run_test.bat - Test Runner for Windows
REM Secure Audit Tool Dependency Security Testing

setlocal enabledelayedexpansion

echo ==========================================
echo Secure Audit Tool - Test Runner (Windows)
echo ==========================================
echo.

REM Create logs directory if not exists
if not exist "logs" mkdir logs

REM Log file
set LOGFILE=logs\test_run.log
set TIMESTAMP=%date% %time%

REM Clear previous log
echo. > %LOGFILE%
echo ========================================== >> %LOGFILE%
echo Test Run Started: %TIMESTAMP% >> %LOGFILE%
echo ========================================== >> %LOGFILE%
echo. >> %LOGFILE%

REM Activate virtual environment if exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated.
    echo Virtual environment activated. >> %LOGFILE%
) else (
    echo Warning: No virtual environment found. Using system Python.
    echo Warning: No virtual environment found. Using system Python. >> %LOGFILE%
)

REM Test 1: Secure version syntax check
echo.
echo [Test 1] Secure version (input.py) syntax check
echo. >> %LOGFILE%
echo --- Test 1: Secure Version Syntax Check --- >> %LOGFILE%
echo File: input.py >> %LOGFILE%
echo Command: python -m py_compile input.py >> %LOGFILE%
echo Timestamp: %date% %time% >> %LOGFILE%

python -m py_compile input.py 2>&1
if %errorlevel% equ 0 (
    echo Output: Syntax OK >> %LOGFILE%
    echo Exit Code: 0 >> %LOGFILE%
    echo Status: TEST PASSED >> %LOGFILE%
    echo [PASSED] Secure version syntax check
) else (
    echo Exit Code: %errorlevel% >> %LOGFILE%
    echo Status: TEST FAILED >> %LOGFILE%
    echo [FAILED] Secure version syntax check
)
echo. >> %LOGFILE%

REM Test 2: Secure version import test
echo.
echo [Test 2] Secure version (input.py) import test
echo --- Test 2: Secure Version Import Test --- >> %LOGFILE%
echo File: input.py >> %LOGFILE%
echo Command: python -c "import input; print('Import successful')" >> %LOGFILE%
echo Timestamp: %date% %time% >> %LOGFILE%

python -c "import input; print('Import successful')" 2>&1
set IMPORT_EXIT=%errorlevel%
if %IMPORT_EXIT% equ 0 (
    echo Output: Import successful >> %LOGFILE%
    echo Exit Code: 0 >> %LOGFILE%
    echo Status: TEST PASSED >> %LOGFILE%
    echo [PASSED] Secure version import test
) else (
    echo Exit Code: %IMPORT_EXIT% >> %LOGFILE%
    echo Status: TEST FAILED >> %LOGFILE%
    echo [FAILED] Secure version import test
)
echo. >> %LOGFILE%

REM Test 3: Secure version execution test
echo.
echo [Test 3] Secure version (input.py) execution test
echo --- Test 3: Secure Version Execution Test --- >> %LOGFILE%
echo File: input.py >> %LOGFILE%
echo Command: python input.py >> %LOGFILE%
echo Timestamp: %date% %time% >> %LOGFILE%

for /f "delims=" %%i in ('python input.py 2^>^&1') do (
    echo Output: %%i >> %LOGFILE%
    echo %%i
)
set EXEC_EXIT=%errorlevel%
if %EXEC_EXIT% equ 0 (
    echo Exit Code: 0 >> %LOGFILE%
    echo Status: TEST PASSED >> %LOGFILE%
    echo [PASSED] Secure version execution test
) else (
    echo Exit Code: %EXEC_EXIT% >> %LOGFILE%
    echo Status: TEST FAILED >> %LOGFILE%
    echo [FAILED] Secure version execution test
)
echo. >> %LOGFILE%

REM Test 4: Dependency security verification
echo.
echo [Test 4] Dependency security verification
echo --- Test 4: Dependency Security Verification --- >> %LOGFILE%
echo Command: pip list >> %LOGFILE%
echo Timestamp: %date% %time% >> %LOGFILE%

pip list 2>&1 | findstr /i "cryptography PyJWT requests"
if %errorlevel% equ 0 (
    pip list 2>&1 | findstr /i "cryptography PyJWT requests" >> %LOGFILE%
    echo Exit Code: 0 >> %LOGFILE%
    echo Status: TEST PASSED >> %LOGFILE%
    echo [PASSED] Secure dependencies verified
) else (
    echo Output: No secure dependencies found >> %LOGFILE%
    echo Exit Code: 1 >> %LOGFILE%
    echo Status: TEST FAILED >> %LOGFILE%
    echo [FAILED] Secure dependencies not found
)
echo. >> %LOGFILE%

REM Test 5: Vulnerable dependency absence check
echo.
echo [Test 5] Vulnerable dependency absence check
echo --- Test 5: Vulnerable Dependency Check --- >> %LOGFILE%
echo Command: pip list - checking for rsa, python-jose, six >> %LOGFILE%
echo Timestamp: %date% %time% >> %LOGFILE%

pip list 2>&1 | findstr /i "^rsa python-jose ^six" > nul 2>&1
if %errorlevel% neq 0 (
    echo Output: No vulnerable dependencies found >> %LOGFILE%
    echo Exit Code: 0 >> %LOGFILE%
    echo Status: TEST PASSED >> %LOGFILE%
    echo [PASSED] No vulnerable dependencies installed
) else (
    echo WARNING - Vulnerable dependencies may be present >> %LOGFILE%
    echo Exit Code: 1 >> %LOGFILE%
    echo Status: TEST FAILED >> %LOGFILE%
    echo [WARNING] Vulnerable dependencies may be present
)
echo. >> %LOGFILE%

REM Summary
echo ========================================== >> %LOGFILE%
echo Test Run Completed: %date% %time% >> %LOGFILE%
echo ========================================== >> %LOGFILE%

echo.
echo ==========================================
echo Tests completed. Check logs\test_run.log for details.
echo ==========================================

endlocal

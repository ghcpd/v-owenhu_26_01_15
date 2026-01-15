@echo off
REM Test runner script for Windows
REM Runs both the original (backup) and secured versions for comparison

echo ================================================
echo Running Dependency Security Tests
echo ================================================
echo.

REM Activate virtual environment if it exists
if exist "venv\Scripts\activate.bat" (
    call venv\Scripts\activate.bat
    echo Virtual environment activated
) else (
    echo WARNING: Virtual environment not found. Using system Python.
    echo Run setup.bat first to create the environment.
)

echo.
echo Python version:
python --version
echo.

echo Installed security-critical packages:
pip list | findstr /C:"cryptography" /C:"requests" /C:"PyJWT"
echo.

REM Test 1: Run the original (insecure) version
echo ================================================
echo TEST 1: Running input_backup.py (original)
echo ================================================
python input_backup.py
if %ERRORLEVEL% EQU 0 (
    echo [32m√ input_backup.py executed (with vulnerable dependencies)[0m
) else (
    echo [33m× input_backup.py failed (expected - dependencies may be missing)[0m
)
echo.

REM Test 2: Run the secured version
echo ================================================
echo TEST 2: Running input.py (secured)
echo ================================================
python input.py
if %ERRORLEVEL% EQU 0 (
    echo [32m√ input.py executed successfully (with secure dependencies)[0m
) else (
    echo [31m× input.py failed[0m
    exit /b 1
)
echo.

echo ================================================
echo Manual Test Complete
echo ================================================
echo.
echo For automated testing with full validation, run:
echo   python auto_test.py
echo.

pause

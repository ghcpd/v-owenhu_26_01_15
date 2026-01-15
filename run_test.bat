@echo off
setlocal enabledelayedexpansion
set "VENV_DIR=%VENV_DIR%"
if "%VENV_DIR%"=="" set "VENV_DIR=.venv"
set "REQS=%REQS%"
if "%REQS%"=="" set "REQS=requirements.txt"
if not exist "%VENV_DIR%" (
    python -m venv "%VENV_DIR%"
)
call "%VENV_DIR%\Scripts\activate.bat"
pip install --no-cache-dir -r "%REQS%"
if not exist logs mkdir logs
if not exist local_data mkdir local_data
if "%SETUP_ONLY%"=="1" goto :eof
python input.py

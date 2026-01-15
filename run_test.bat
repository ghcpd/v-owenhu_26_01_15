@echo off
setlocal enabledelayedexpansion

set TARGET_FILE=%1
if "%TARGET_FILE%"=="" set TARGET_FILE=input.py

if not exist .venv (
    python -m venv .venv
)
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip >NUL
pip install --no-deps --no-cache-dir -r requirements.txt >NUL
python %TARGET_FILE%
endlocal

@echo off
title Pip-Boy 3000 Collectible Radar & Automap (Fallout 4)
cd /d "%~dp0"

REM Use local virtualenv if present; otherwise fall back to system Python.
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" pipboy_radar.py
) else (
    where python >nul 2>&1
    if errorlevel 1 (
        echo [ERROR] Python 3 was not found in PATH.
        echo Please install Python 3.10+ ^(https://www.python.org/downloads/^) and run: pip install -r requirements.txt
        pause
        exit /b 1
    )
    python pipboy_radar.py
)

pause

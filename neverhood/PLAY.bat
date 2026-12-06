@echo off
cd /d "%~dp0"
title The Neverhood - Web Port

where python >nul 2>nul
if errorlevel 1 (
    echo Python was not found on this PC.
    echo Install Python 3 from https://python.org and run this file again.
    echo.
    pause
    exit /b 1
)

python server.py
echo.
pause

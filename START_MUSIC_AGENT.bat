@echo off
REM Music Agent Launcher
REM Just double-click this file to start the app!

cd /d "%~dp0"

REM Set up environment
set PATH=%PATH%;C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\Scripts
set PYTHONPATH=%~dp0

REM Run the app
echo Starting Music Agent...
"C:/Users/Erblini/AppData/Local/Python/pythoncore-3.14-64/python.exe" "%~dp0main.py"

if errorlevel 1 (
    echo.
    echo ERROR: Failed to start Music Agent
    echo.
    pause
)

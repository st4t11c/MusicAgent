@echo off
REM ======================================
REM  MUSIC AGENT - Click to Start
REM ======================================
REM Just double-click this file to open the app!

cd /d "%~dp0"

REM Add Python and tools to PATH
set PATH=%PATH%;C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\Scripts;C:\FFmpeg\bin
set PYTHONHOME=C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64
set PYTHONPATH=%~dp0

REM Start the app (minimized)
start "" /min "" "C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\python.exe" "%~dp0main.py"

REM Exit silently
exit /b 0

@echo off
REM Music Agent Setup Script for Windows

echo.
echo.===============================================
echo.  Music Agent - Setup
echo.===============================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    pause
    exit /b 1
)

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    pause
    exit /b 1
)

echo [2/3] Checking FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg not found in PATH
    echo Please install FFmpeg from https://ffmpeg.org/download.html
    echo Or run: choco install ffmpeg (if you have Chocolatey)
    echo Or run: winget install FFmpeg.FFmpeg
)

echo [3/3] Checking yt-dlp...
pip show yt-dlp >nul 2>&1
if errorlevel 1 (
    echo ERROR: yt-dlp not installed
    pip install yt-dlp
)

echo.
echo.===============================================
echo.  Setup Complete!
echo.===============================================
echo.
echo To start the app, run:
echo   python main.py
echo.
pause

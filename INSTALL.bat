@echo off
REM Music Agent - Installer
REM Downloads FFmpeg if needed and sets up the application

setlocal enabledelayedexpansion

echo ======================================
echo Music Agent - Setup Installer
echo ======================================
echo.

REM Check if FFmpeg is installed
where ffmpeg >nul 2>&1
if %errorlevel% neq 0 (
    echo FFmpeg not found. Installing...
    echo.
    
    REM Try Chocolatey first
    where choco >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using Chocolatey to install FFmpeg...
        choco install ffmpeg -y
        if %errorlevel% equ 0 (
            echo FFmpeg installed via Chocolatey!
            goto:eof
        )
    )
    
    REM Try winget
    where winget >nul 2>&1
    if %errorlevel% equ 0 (
        echo Using Windows Package Manager to install FFmpeg...
        winget install FFmpeg.FFmpeg
        if %errorlevel% equ 0 (
            echo FFmpeg installed via WinGet!
            goto:eof
        )
    )
    
    echo.
    echo FFmpeg could not be auto-installed.
    echo Please download from: https://ffmpeg.org/download.html
    echo And add the bin folder to your PATH
    echo.
    pause
    exit /b 1
) else (
    echo FFmpeg found! ✓
)

echo.
echo Checking Python dependencies...
pip install PyQt6 yt-dlp

echo.
echo ======================================
echo Setup Complete!
echo ======================================
echo.
echo You can now run: python main.py
echo Or use: Music Agent.exe (if you built it)
echo.
pause

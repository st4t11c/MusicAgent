@echo off
REM Music Agent - Build Script
REM Converts Python code to standalone EXE

echo ======================================
echo Music Agent - Build to EXE
echo ======================================
echo.

REM Check if PyInstaller is installed
pip show pyinstaller >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo Building EXE file...
echo This may take 1-2 minutes...
echo.

REM Build the executable
python -m PyInstaller --onefile ^
    --console ^
    --name "Music Agent" ^
    --hidden-import=PyQt6.QtWidgets ^
    --hidden-import=PyQt6.QtCore ^
    --hidden-import=PyQt6.QtGui ^
    --hidden-import=yt_dlp ^
    --collect-all=PyQt6 ^
    --collect-all=yt_dlp ^
    --add-data "config:config" ^
    --add-data "utils:utils" ^
    --add-data "core:core" ^
    --add-data "ui:ui" ^
    main.py

if %errorlevel% equ 0 (
    echo.
    echo ======================================
    echo BUILD SUCCESSFUL!
    echo ======================================
    echo.
    echo Output: dist\Music Agent.exe
    echo.
    echo Next steps:
    echo 1. Copy dist\Music Agent.exe
    echo 2. Create folder: Music Agent\
    echo 3. Paste Music Agent.exe inside
    echo 4. Create installer with NSIS
    echo.
    pause
) else (
    echo.
    echo BUILD FAILED!
    echo Check for errors above.
    echo.
    pause
)

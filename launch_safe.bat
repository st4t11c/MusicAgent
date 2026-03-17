@echo off
REM Music Agent Safe Launcher
REM This bypasses SmartAppControl issues

cd /d "C:\Program Files (x86)\Music Agent"

REM Launch with admin rights
powershell -Command "Start-Process -FilePath 'C:\Program Files (x86)\Music Agent\Music Agent.exe' -Verb RunAs"

exit /b 0

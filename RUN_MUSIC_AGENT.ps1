# Music Agent Launcher for PowerShell
# Just run this file to start the Music Agent

$appPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = "C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\python.exe"
$mainScript = Join-Path $appPath "main.py"

# Set environment
$env:PATH = "$env:PATH;C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\Scripts;C:\FFmpeg\bin"
$env:PYTHONPATH = $appPath

# Start the app
Write-Host "Starting Music Agent..."
& $pythonExe $mainScript

if ($LASTEXITCODE -ne 0) {
    Write-Host "Error: Failed to start Music Agent"
    Write-Host "Exit code: $LASTEXITCODE"
    Read-Host "Press Enter to close"
}

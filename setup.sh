#!/bin/bash
# Music Agent Setup Script for Mac/Linux

echo ""
echo "==============================================="
echo "  Music Agent - Setup"
echo "==============================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed"
    echo "Please install Python 3.8+ from https://www.python.org"
    exit 1
fi

echo "[1/3] Installing Python dependencies..."
pip3 install -r requirements.txt
if [ $? -ne 0 ]; then
    echo "ERROR: Failed to install dependencies"
    exit 1
fi

echo "[2/3] Checking FFmpeg..."
if ! command -v ffmpeg &> /dev/null; then
    echo "WARNING: FFmpeg not found"
    echo "Please install FFmpeg:"
    echo "  Mac: brew install ffmpeg"
    echo "  Linux: sudo apt-get install ffmpeg"
fi

echo "[3/3] Checking yt-dlp..."
pip3 show yt-dlp > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "Installing yt-dlp..."
    pip3 install yt-dlp
fi

chmod +x main.py

echo ""
echo "==============================================="
echo "  Setup Complete!"
echo "==============================================="
echo ""
echo "To start the app, run:"
echo "  python3 main.py"
echo ""

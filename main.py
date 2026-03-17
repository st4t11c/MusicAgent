#!/usr/bin/env python3
"""
Music Agent - Download and convert music from various sources.
Supports YouTube, Spotify, SoundCloud, and more.
"""

import sys
import os

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

# Check dependencies
def check_dependencies():
    """Check if required dependencies are installed."""
    required = ['PyQt6']  # yt-dlp is checked at runtime
    missing = []
    
    for package in required:
        try:
            __import__(package)
        except ImportError:
            missing.append(package)
    
    if missing:
        print(f"Missing dependencies: {', '.join(missing)}")
        print(f"Install them with: pip install {' '.join(missing)}")
        return False
    
    return True

def main():
    """Main entry point."""
    if not check_dependencies():
        sys.exit(1)
    
    from ui.main_window import main as run_gui
    run_gui()

if __name__ == "__main__":
    main()

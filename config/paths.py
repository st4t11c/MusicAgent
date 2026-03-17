import os
from pathlib import Path

class Paths:
    """Centralized path management for the app."""
    
    @staticmethod
    def get_downloads_folder():
        """Get or create the downloads folder."""
        if os.name == 'nt':  # Windows
            downloads_path = Path.home() / "Music" / "Music Agent"
        else:  # Mac/Linux
            downloads_path = Path.home() / "Music" / "Music Agent"
        
        downloads_path.mkdir(parents=True, exist_ok=True)
        return str(downloads_path)
    
    @staticmethod
    def get_temp_folder():
        """Get or create temp folder for conversions."""
        temp_path = Path.home() / ".music-agent" / "temp"
        temp_path.mkdir(parents=True, exist_ok=True)
        return str(temp_path)
    
    @staticmethod
    def get_logs_folder():
        """Get or create logs folder."""
        logs_path = Path.home() / ".music-agent" / "logs"
        logs_path.mkdir(parents=True, exist_ok=True)
        return str(logs_path)

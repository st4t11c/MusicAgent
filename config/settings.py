import json
import os
from pathlib import Path
from .paths import Paths

class Settings:
    """App-wide settings management."""
    
    DEFAULT_SETTINGS = {
        "downloads_folder": Paths.get_downloads_folder(),
        "output_format": "mp3",  # mp3 or mp4
        "auto_convert": True,
        "keep_temp_files": False,
        "max_concurrent_downloads": 2,
    }
    
    def __init__(self):
        self.config_path = Path.home() / ".music-agent" / "config.json"
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self.settings = self._load_settings()
    
    def _load_settings(self):
        """Load settings from file or create defaults."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except:
                return self.DEFAULT_SETTINGS.copy()
        return self.DEFAULT_SETTINGS.copy()
    
    def save_settings(self):
        """Save settings to file."""
        with open(self.config_path, 'w') as f:
            json.dump(self.settings, f, indent=4)
    
    def get(self, key, default=None):
        """Get a setting value."""
        return self.settings.get(key, default)
    
    def set(self, key, value):
        """Set a setting value."""
        self.settings[key] = value
        self.save_settings()

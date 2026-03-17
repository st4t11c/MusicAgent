import subprocess
import json
import os
import sys
from pathlib import Path
from utils.logger import setup_logger
from utils.validators import Validators
from config.settings import Settings
from config.paths import Paths

logger = setup_logger(__name__)

class MusicDownloader:
    """Handle music downloads from various sources."""
    
    def __init__(self):
        self.settings = Settings()
        self.yt_dlp_path = self._find_yt_dlp()
        self.yt_dlp_available = self.yt_dlp_path is not None
    
    def _find_yt_dlp(self):
        """Find yt-dlp executable in multiple locations."""
        # Try command directly
        try:
            subprocess.run(['yt-dlp', '--version'], capture_output=True, check=True, timeout=5)
            return 'yt-dlp'
        except:
            pass
        
        # Try Windows Scripts folder
        python_scripts = r"C:\Users\Erblini\AppData\Local\Python\pythoncore-3.14-64\Scripts\yt-dlp.exe"
        if os.path.exists(python_scripts):
            try:
                subprocess.run([python_scripts, '--version'], capture_output=True, check=True, timeout=5)
                return python_scripts
            except:
                pass
        
        # Try as Python module
        try:
            subprocess.run([sys.executable, '-m', 'yt_dlp', '--version'], capture_output=True, check=True, timeout=5)
            return [sys.executable, '-m', 'yt_dlp']
        except:
            pass
        
        logger.error("yt-dlp not found anywhere")
        return None
    
    def download_from_url(self, url, output_format="mp3"):
        """Download music from a URL."""
        if not self.yt_dlp_available:
            logger.error("yt-dlp is not available. Please install it.")
            return None
        
        try:
            # Set up output template
            downloads_folder = self.settings.get("downloads_folder")
            os.makedirs(downloads_folder, exist_ok=True)
            
            # Get files before download
            files_before = set(os.listdir(downloads_folder))
            
            output_template = os.path.join(downloads_folder, '%(title)s.%(ext)s')
            
            # Build yt-dlp command
            if isinstance(self.yt_dlp_path, list):
                cmd = self.yt_dlp_path.copy()
            else:
                cmd = [self.yt_dlp_path]
            
            # Add arguments
            if output_format == "mp3":
                cmd.extend([
                    '-x',
                    '--audio-format', 'mp3',
                    '--audio-quality', '192',
                    '-o', output_template,
                    url
                ])
            else:  # mp4
                cmd.extend([
                    '-f', 'best[height<=720]',
                    '-o', output_template,
                    url
                ])
            
            logger.info(f"Starting download: {url}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Check if file was actually created (most reliable indicator)
            # If files exist, it's success regardless of returncode
            # FFmpeg may exit with warnings but file still downloads
            files_after = set(os.listdir(downloads_folder))
            new_files = files_after - files_before
            
            if new_files:
                logger.info(f"Download completed successfully. Files created: {new_files}")
                return True
            else:
                error_msg = result.stderr or result.stdout
                logger.error(f"Download failed: {error_msg}. Returncode: {result.returncode}")
                return None
        
        except subprocess.TimeoutExpired:
            logger.error("Download timed out (5 minutes)")
            return None
        except Exception as e:
            logger.error(f"Download error: {str(e)}")
            return None
    
    def search_and_download(self, query, output_format="mp3"):
        """Search for a song on YouTube and download it."""
        try:
            if not self.yt_dlp_available:
                logger.error("yt-dlp is not available. Please install it.")
                return None
            
            logger.info(f"Searching YouTube for: {query}")
            
            # Search for the track on YouTube
            search_url = f"ytsearch:{query}"
            
            downloads_folder = self.settings.get("downloads_folder")
            os.makedirs(downloads_folder, exist_ok=True)
            
            # Get files before download
            files_before = set(os.listdir(downloads_folder))
            
            output_template = os.path.join(downloads_folder, '%(title)s.%(ext)s')
            
            # Build command
            if isinstance(self.yt_dlp_path, list):
                cmd = self.yt_dlp_path.copy()
            else:
                cmd = [self.yt_dlp_path]
            
            if output_format == "mp3":
                cmd.extend([
                    '-x',
                    '--audio-format', 'mp3',
                    '--audio-quality', '192',
                    '-o', output_template,
                    search_url
                ])
            else:
                cmd.extend([
                    '-f', 'best[height<=720]',
                    '-o', output_template,
                    search_url
                ])
            
            logger.info(f"Searching and downloading: {query}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            
            # Check if file was actually created (most reliable indicator)
            # If files exist, it's success regardless of returncode
            # FFmpeg may exit with warnings but file still downloads
            files_after = set(os.listdir(downloads_folder))
            new_files = files_after - files_before
            
            if new_files:
                logger.info(f"Search and download completed. Files created: {new_files}")
                return True
            else:
                error_msg = result.stderr or result.stdout
                logger.error(f"Search download failed: {error_msg}. Returncode: {result.returncode}")
                return None
        except subprocess.TimeoutExpired:
            logger.error("Download timed out (5 minutes)")
            return None
        except Exception as e:
            logger.error(f"Search and download error: {str(e)}")
            return None
    
    def get_info(self, url):
        """Get info about a track without downloading."""
        try:
            cmd = [
                'yt-dlp',
                '--dump-json',
                '--no-warnings',
                url
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                info = json.loads(result.stdout)
                return {
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'uploader': info.get('uploader', 'Unknown'),
                    'thumbnail': info.get('thumbnail', ''),
                    'url': url
                }
        except Exception as e:
            logger.error(f"Error getting info: {str(e)}")
        
        return None

import subprocess
import os
from pathlib import Path
from utils.logger import setup_logger
from config.settings import Settings

logger = setup_logger(__name__)

class AudioConverter:
    """Handle audio format conversions using FFmpeg."""
    
    def __init__(self):
        self.settings = Settings()
        self.ffmpeg_cmd = self._find_ffmpeg()
    
    def _find_ffmpeg(self):
        """Find FFmpeg executable."""
        # Try common paths in order of preference
        common_paths = [
            'C:\\FFmpeg\\bin\\ffmpeg.exe',  # Windows (new location)
            'C:\\ffmpeg\\bin\\ffmpeg.exe',  # Windows (alternative)
            '/usr/local/bin/ffmpeg',  # Mac
            '/usr/bin/ffmpeg',  # Linux
        ]
        
        # First check explicit paths
        for path in common_paths:
            if os.path.exists(path):
                logger.info(f"Found FFmpeg at: {path}")
                return path
        
        # Try system PATH
        try:
            result = subprocess.run(['ffmpeg', '-version'], capture_output=True)
            if result.returncode == 0:
                logger.info("Found FFmpeg in system PATH")
                return 'ffmpeg'
        except:
            pass
        
        logger.warning("FFmpeg not found. Audio conversion will be limited.")
        return None
    
    def convert_to_mp3(self, input_file, output_file):
        """Convert audio file to MP3."""
        if not self.ffmpeg_cmd:
            logger.error("FFmpeg not installed")
            return False
        
        try:
            cmd = [
                self.ffmpeg_cmd,
                '-i', input_file,
                '-q:a', '0',
                '-map', 'a',
                output_file,
                '-y'
            ]
            
            logger.info(f"Converting {input_file} to MP3...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Successfully converted to: {output_file}")
                return True
            else:
                logger.error(f"Conversion failed: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Conversion error: {str(e)}")
            return False
    
    def convert_to_mp4(self, input_file, output_file):
        """Convert audio to MP4 video format."""
        if not self.ffmpeg_cmd:
            logger.error("FFmpeg not installed")
            return False
        
        try:
            cmd = [
                self.ffmpeg_cmd,
                '-i', input_file,
                '-c:a', 'aac',
                '-b:a', '192k',
                output_file,
                '-y'
            ]
            
            logger.info(f"Converting {input_file} to MP4...")
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info(f"Successfully converted to: {output_file}")
                return True
            else:
                logger.error(f"Conversion failed: {result.stderr}")
                return False
        except Exception as e:
            logger.error(f"Conversion error: {str(e)}")
            return False

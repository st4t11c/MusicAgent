import subprocess
import json
import sys
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class MusicSearcher:
    """Search for music across different platforms."""
    
    def __init__(self):
        self.yt_dlp_path = self._find_yt_dlp()
    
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
    
    def search_youtube(self, query, max_results=30):
        """Search YouTube for songs and return results - FAST VERSION."""
        if not self.yt_dlp_path:
            logger.error("yt-dlp not found")
            return []
        
        try:
            search_query = query.strip()
            search_url = f"ytsearch{max_results}:{search_query}"
            
            # Build command - simple fast search without format checking
            if isinstance(self.yt_dlp_path, list):
                cmd = self.yt_dlp_path + [
                    '-j',
                    '--no-warnings',
                    '--flat-playlist',
                    '--no-playlist',
                    search_url
                ]
            else:
                cmd = [
                    self.yt_dlp_path,
                    '-j',
                    '--no-warnings',
                    '--flat-playlist',
                    '--no-playlist',
                    search_url
                ]
            
            logger.info(f"Searching YouTube for: {query}")
            
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            
            if result.returncode == 0 and result.stdout.strip():
                results = []
                
                try:
                    # Parse JSON output
                    output = result.stdout.strip()
                    lines = [line for line in output.split('\n') if line.strip()]
                    
                    for line in lines:
                        try:
                            entry = json.loads(line)
                            
                            video_id = entry.get('id')
                            title = entry.get('title', entry.get('fulltitle', 'Unknown'))
                            uploader = entry.get('uploader', entry.get('channel', 'Unknown'))
                            duration = entry.get('duration', 0)
                            
                            if video_id and title:
                                results.append({
                                    'title': title,
                                    'url': f"https://www.youtube.com/watch?v={video_id}",
                                    'duration': duration,
                                    'channel': uploader,
                                    'source': 'YouTube',
                                    'id': video_id
                                })
                        
                        except (json.JSONDecodeError, KeyError):
                            pass
                    
                    if results:
                        logger.info(f"Found {len(results)} results for: {query}")
                        return results
                
                except Exception as parse_error:
                    logger.error(f"Parse error: {parse_error}")
            
            else:
                error_msg = result.stderr or "No output"
                logger.error(f"Search failed: {error_msg}")
        
        except subprocess.TimeoutExpired:
            logger.error("Search timeout (15s)")
        except Exception as e:
            logger.error(f"Search error: {e}")
        
        return []
    
    def get_suggestions(self, query):
        """Get song suggestions from search query."""
        if not query or len(query.strip()) < 1:
            logger.warning("Search query empty")
            return []
        
        logger.info(f"Getting suggestions for: {query}")
        
        results = self.search_youtube(query, max_results=30)
        
        if results:
            logger.info(f"Found {len(results)} results")
            return results
        
        logger.warning(f"No results found for: {query}")
        return []

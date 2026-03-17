import re
from urllib.parse import urlparse

class Validators:
    """Input validation utilities."""
    
    @staticmethod
    def is_youtube_url(url):
        """Check if URL is a YouTube link."""
        youtube_patterns = [
            r'(?:https?:\/\/)?(?:www\.)?youtube\.com',
            r'(?:https?:\/\/)?(?:www\.)?youtu\.be',
        ]
        return any(re.search(pattern, url) for pattern in youtube_patterns)
    
    @staticmethod
    def is_valid_url(url):
        """Check if string is a valid URL."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    @staticmethod
    def is_valid_song_search(query):
        """Check if song search query is valid."""
        return len(query.strip()) >= 1
    
    @staticmethod
    def get_source_type(input_string):
        """Detect source type from input."""
        if Validators.is_youtube_url(input_string):
            return "youtube"
        elif Validators.is_valid_url(input_string):
            return "direct_url"
        else:
            return "search"

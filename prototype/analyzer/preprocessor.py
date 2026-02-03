"""
Text Preprocessor Module
Cleans and normalizes text, extracts content from URLs
"""

import re
from typing import Optional
import requests
from bs4 import BeautifulSoup

try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
except ImportError:
    NEWSPAPER_AVAILABLE = False


class TextPreprocessor:
    """Handles text cleaning and URL content extraction"""
    
    def __init__(self):
        self.min_text_length = 50
        
    def clean_text(self, text: str) -> str:
        """
        Clean and normalize text for analysis
        
        Args:
            text: Raw input text
            
        Returns:
            Cleaned text string
        """
        if not text:
            return ""
            
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove URLs from text
        text = re.sub(r'http\S+|www\.\S+', '', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:\'\"-]', '', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
    
    def extract_from_url(self, url: str) -> dict:
        """
        Extract article content from a URL
        
        Args:
            url: Article URL
            
        Returns:
            Dictionary with title, text, authors, publish_date
        """
        result = {
            "title": "",
            "text": "",
            "authors": [],
            "publish_date": None,
            "source": "",
            "success": False,
            "error": None
        }
        
        try:
            if NEWSPAPER_AVAILABLE:
                # Use newspaper3k for extraction
                article = Article(url)
                article.download()
                article.parse()
                
                result["title"] = article.title or ""
                result["text"] = article.text or ""
                result["authors"] = article.authors or []
                result["publish_date"] = str(article.publish_date) if article.publish_date else None
                result["source"] = article.source_url or url
                result["success"] = True
            else:
                # Fallback to basic extraction
                result = self._basic_extraction(url)
                
        except Exception as e:
            result["error"] = str(e)
            # Try basic extraction as fallback
            try:
                result = self._basic_extraction(url)
            except Exception as fallback_error:
                result["error"] = f"Primary: {str(e)}, Fallback: {str(fallback_error)}"
                
        return result
    
    def _basic_extraction(self, url: str) -> dict:
        """Basic HTML extraction fallback"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get title
        title = ""
        if soup.title:
            title = soup.title.string or ""
        elif soup.find('h1'):
            title = soup.find('h1').get_text()
            
        # Get main content
        article_body = soup.find('article') or soup.find('main') or soup.find('body')
        
        paragraphs = article_body.find_all('p') if article_body else []
        text = ' '.join([p.get_text() for p in paragraphs])
        
        return {
            "title": title.strip(),
            "text": self.clean_text(text),
            "authors": [],
            "publish_date": None,
            "source": url,
            "success": True,
            "error": None
        }
    
    def is_valid_text(self, text: str) -> bool:
        """Check if text is long enough for analysis"""
        return len(text.strip()) >= self.min_text_length
    
    def truncate_for_model(self, text: str, max_length: int = 512) -> str:
        """Truncate text to fit model's max token length"""
        words = text.split()
        if len(words) > max_length:
            return ' '.join(words[:max_length])
        return text

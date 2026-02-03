"""
Article Extractor Service
Extracts and cleans content from URLs
"""

import re
from typing import Dict, Any, Optional
import requests
from bs4 import BeautifulSoup

try:
    from newspaper import Article
    NEWSPAPER_AVAILABLE = True
except ImportError:
    NEWSPAPER_AVAILABLE = False


class ArticleExtractor:
    """Service for extracting article content from URLs"""
    
    def __init__(self):
        self.min_text_length = 50
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
    
    def extract_from_url(self, url: str) -> Dict[str, Any]:
        """
        Extract article content from URL
        
        Args:
            url: Article URL
            
        Returns:
            Dictionary with extracted content
        """
        result = {
            "title": "",
            "text": "",
            "authors": [],
            "publish_date": None,
            "source": url,
            "success": False,
            "error": None
        }
        
        try:
            if NEWSPAPER_AVAILABLE:
                result = self._newspaper_extraction(url)
            else:
                result = self._basic_extraction(url)
        except Exception as e:
            result["error"] = str(e)
            # Try fallback
            try:
                result = self._basic_extraction(url)
            except Exception as fallback_error:
                result["error"] = f"All extraction methods failed: {str(fallback_error)}"
        
        return result
    
    def _newspaper_extraction(self, url: str) -> Dict[str, Any]:
        """Extract using newspaper3k library"""
        article = Article(url)
        article.download()
        article.parse()
        
        return {
            "title": article.title or "",
            "text": article.text or "",
            "authors": article.authors or [],
            "publish_date": str(article.publish_date) if article.publish_date else None,
            "source": article.source_url or url,
            "success": bool(article.text),
            "error": None
        }
    
    def _basic_extraction(self, url: str) -> Dict[str, Any]:
        """Basic HTML-based extraction fallback"""
        response = requests.get(url, headers=self.headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'ads']):
            element.decompose()
        
        # Get title
        title = ""
        if soup.title:
            title = soup.title.string or ""
        elif soup.find('h1'):
            title = soup.find('h1').get_text(strip=True)
        
        # Get main content
        article_selectors = ['article', 'main', '.article-body', '.post-content', '#content']
        article_body = None
        
        for selector in article_selectors:
            if selector.startswith('.') or selector.startswith('#'):
                article_body = soup.select_one(selector)
            else:
                article_body = soup.find(selector)
            if article_body:
                break
        
        if not article_body:
            article_body = soup.find('body')
        
        # Extract paragraphs
        paragraphs = article_body.find_all('p') if article_body else []
        text = ' '.join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
        
        return {
            "title": title.strip(),
            "text": self.clean_text(text),
            "authors": [],
            "publish_date": None,
            "source": url,
            "success": len(text) >= self.min_text_length,
            "error": None if len(text) >= self.min_text_length else "Extracted text too short"
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove URLs
        text = re.sub(r'http\S+|www\.\S+', '', text)
        
        # Remove special characters but keep punctuation
        text = re.sub(r'[^\w\s.,!?;:\'\"-]', '', text)
        
        return text.strip()
    
    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""
        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
            r'localhost|'  # localhost
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)
        
        return bool(url_pattern.match(url))

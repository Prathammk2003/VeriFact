"""
Real-Time Fact-Checking Service
Integrates Wikipedia, Wikidata, and NewsAPI for claim verification
"""

import os
import re
import requests
from typing import Dict, List, Optional
from urllib.parse import quote


class WikipediaVerifier:
    """Verify claims against Wikipedia"""
    
    BASE_URL = "https://en.wikipedia.org/api/rest_v1"
    SEARCH_URL = "https://en.wikipedia.org/w/api.php"
    HEADERS = {
        "User-Agent": "NewsCredibilityAnalyzer/1.0 (educational project; contact@example.com)"
    }
    
    def search(self, query: str, limit: int = 3) -> List[Dict]:
        """Search Wikipedia for relevant articles"""
        try:
            params = {
                "action": "query",
                "list": "search",
                "srsearch": query,
                "srlimit": limit,
                "format": "json"
            }
            response = requests.get(self.SEARCH_URL, params=params, headers=self.HEADERS, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                results = []
                for item in data.get("query", {}).get("search", []):
                    results.append({
                        "title": item.get("title"),
                        "snippet": re.sub(r'<[^>]+>', '', item.get("snippet", "")),
                        "page_id": item.get("pageid")
                    })
                return results
        except Exception as e:
            print(f"Wikipedia search error: {e}")
        return []
    
    def get_summary(self, title: str) -> Optional[Dict]:
        """Get Wikipedia article summary"""
        try:
            encoded_title = quote(title.replace(" ", "_"))
            url = f"{self.BASE_URL}/page/summary/{encoded_title}"
            response = requests.get(url, headers=self.HEADERS, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "title": data.get("title"),
                    "extract": data.get("extract"),
                    "description": data.get("description"),
                    "url": data.get("content_urls", {}).get("desktop", {}).get("page"),
                    "thumbnail": data.get("thumbnail", {}).get("source")
                }
        except Exception as e:
            print(f"Wikipedia summary error: {e}")
        return None
    
    def verify_claim(self, claim: str) -> Dict:
        """Verify a claim by searching Wikipedia"""
        # Extract key named entities for better search
        search_terms = self._extract_key_terms(claim)
        
        all_sources = []
        for term in search_terms[:3]:  # Search top 3 terms
            search_results = self.search(term, limit=2)
            for result in search_results:
                summary = self.get_summary(result["title"])
                if summary and summary not in all_sources:
                    all_sources.append(summary)
        
        # Also do a general search with first sentence
        first_sentence = claim.split('.')[0][:100] if '.' in claim else claim[:100]
        general_results = self.search(first_sentence, limit=2)
        for result in general_results:
            summary = self.get_summary(result["title"])
            if summary and summary not in all_sources:
                all_sources.append(summary)
        
        if not all_sources:
            return {
                "verified": False,
                "confidence": 0,
                "message": "No relevant Wikipedia articles found",
                "sources": []
            }
        
        return {
            "verified": True,
            "confidence": min(len(all_sources) * 25, 90),
            "message": f"Found {len(all_sources)} related Wikipedia articles",
            "sources": all_sources[:5]  # Limit to 5 sources
        }
    
    def _extract_key_terms(self, text: str) -> List[str]:
        """Extract key named entities from text for searching"""
        terms = []
        words = text.replace('\n', ' ').replace('\r', ' ').split()
        
        # Find consecutive capitalized words (named entities)
        i = 0
        while i < len(words):
            word = re.sub(r'[^\w\s-]', '', words[i])
            if word and len(word) > 1 and word[0].isupper():
                entity_parts = [word]
                j = i + 1
                while j < len(words):
                    next_word = re.sub(r'[^\w\s-]', '', words[j])
                    if next_word and len(next_word) > 1 and next_word[0].isupper():
                        entity_parts.append(next_word)
                        j += 1
                    else:
                        break
                
                entity = ' '.join(entity_parts)
                skip_words = {'The', 'This', 'That', 'These', 'It', 'He', 'She', 'They', 'We', 'I', 'You', 'His', 'Her', 'Their', 'Its'}
                if entity not in skip_words and entity not in terms:
                    terms.append(entity)
                i = j
            else:
                i += 1
        
        return terms


class WikidataVerifier:
    """Verify entities using Wikidata (free Knowledge Graph alternative)"""
    
    API_URL = "https://www.wikidata.org/w/api.php"
    
    def search_entity(self, query: str, limit: int = 5) -> List[Dict]:
        """Search for entities in Wikidata"""
        try:
            params = {
                "action": "wbsearchentities",
                "search": query,
                "language": "en",
                "limit": limit,
                "format": "json"
            }
            response = requests.get(self.API_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                entities = []
                for item in data.get("search", []):
                    entities.append({
                        "id": item.get("id"),
                        "label": item.get("label"),
                        "description": item.get("description"),
                        "url": item.get("concepturi")
                    })
                return entities
        except Exception as e:
            print(f"Wikidata search error: {e}")
        return []
    
    def get_entity_details(self, entity_id: str) -> Optional[Dict]:
        """Get detailed entity information"""
        try:
            params = {
                "action": "wbgetentities",
                "ids": entity_id,
                "languages": "en",
                "format": "json"
            }
            response = requests.get(self.API_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                entity = data.get("entities", {}).get(entity_id, {})
                
                labels = entity.get("labels", {})
                descriptions = entity.get("descriptions", {})
                
                return {
                    "id": entity_id,
                    "label": labels.get("en", {}).get("value"),
                    "description": descriptions.get("en", {}).get("value"),
                    "claims_count": len(entity.get("claims", {}))
                }
        except Exception as e:
            print(f"Wikidata entity error: {e}")
        return None
    
    def verify_entities(self, text: str) -> Dict:
        """Extract and verify entities from text"""
        # Better entity extraction - find consecutive capitalized words
        potential_entities = []
        words = text.replace('\n', ' ').replace('\r', ' ').split()
        
        # Clean words and find multi-word entities
        cleaned_words = []
        for w in words:
            # Remove punctuation except apostrophes in names
            clean = re.sub(r"[^\w\s'-]", '', w)
            if clean:
                cleaned_words.append(clean)
        
        # Find consecutive capitalized word sequences (like "Elon Musk")
        i = 0
        while i < len(cleaned_words):
            word = cleaned_words[i]
            if word and len(word) > 1 and word[0].isupper():
                entity_parts = [word]
                j = i + 1
                # Look for consecutive capitalized words
                while j < len(cleaned_words) and len(cleaned_words[j]) > 1 and cleaned_words[j][0].isupper():
                    entity_parts.append(cleaned_words[j])
                    j += 1
                
                entity = ' '.join(entity_parts)
                # Only add if not already present and meaningful
                if entity not in potential_entities and len(entity) > 2:
                    potential_entities.append(entity)
                i = j
            else:
                i += 1
        
        # Also add single capitalized words that might be entities
        for word in cleaned_words:
            if word and len(word) > 3 and word[0].isupper() and word not in potential_entities:
                # Skip common words that start with capitals
                skip_words = {'The', 'This', 'That', 'These', 'Those', 'What', 'When', 'Where', 'Which', 'While', 'However', 'Although', 'Because', 'Since', 'After', 'Before', 'During', 'According', 'Meanwhile', 'Furthermore', 'Moreover', 'Therefore', 'Thus', 'Hence', 'Also', 'But', 'And', 'Yet', 'Still', 'Even', 'Just', 'Only', 'Some', 'Many', 'Most', 'More', 'Such', 'Other', 'Another', 'Each', 'Every', 'Both', 'Neither', 'Either', 'All', 'Any', 'Few', 'Several', 'Much', 'Less', 'Least', 'Last', 'First', 'New', 'Old', 'Same', 'Different'}
                if word not in skip_words:
                    potential_entities.append(word)
        
        verified = []
        # Limit to top 10 entities for verification
        for entity in potential_entities[:10]:
            results = self.search_entity(entity, limit=1)
            if results:
                verified.append({
                    "text": entity,
                    "wikidata": results[0]
                })
        
        return {
            "entities_found": len(potential_entities),
            "entities_verified": len(verified),
            "verified_entities": verified
        }


class NewsComparator:
    """Compare news coverage across sources using NewsAPI"""
    
    API_URL = "https://newsapi.org/v2"
    
    def __init__(self):
        self.api_key = os.getenv("NEWSAPI_KEY", "")
    
    def is_available(self) -> bool:
        """Check if NewsAPI key is configured"""
        return bool(self.api_key) and self.api_key != "your_newsapi_key_here"
    
    def search_news(self, query: str, limit: int = 10) -> Dict:
        """Search for news articles on a topic"""
        if not self.is_available():
            return {
                "error": True,
                "message": "NewsAPI key not configured. Add NEWSAPI_KEY to .env file.",
                "articles": []
            }
        
        try:
            params = {
                "q": query,
                "apiKey": self.api_key,
                "pageSize": limit,
                "language": "en",
                "sortBy": "relevancy"
            }
            response = requests.get(f"{self.API_URL}/everything", params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                articles = []
                
                for article in data.get("articles", []):
                    articles.append({
                        "title": article.get("title"),
                        "source": article.get("source", {}).get("name"),
                        "description": article.get("description"),
                        "url": article.get("url"),
                        "published_at": article.get("publishedAt"),
                        "author": article.get("author")
                    })
                
                return {
                    "error": False,
                    "total_results": data.get("totalResults", 0),
                    "articles": articles
                }
            elif response.status_code == 401:
                return {
                    "error": True,
                    "message": "Invalid NewsAPI key",
                    "articles": []
                }
            else:
                return {
                    "error": True,
                    "message": f"NewsAPI error: {response.status_code}",
                    "articles": []
                }
        except Exception as e:
            return {
                "error": True,
                "message": str(e),
                "articles": []
            }
    
    def compare_coverage(self, topic: str) -> Dict:
        """Compare how different sources cover a topic"""
        search_result = self.search_news(topic, limit=20)
        
        if search_result.get("error"):
            return search_result
        
        articles = search_result.get("articles", [])
        
        # Group by source
        sources = {}
        for article in articles:
            source = article.get("source", "Unknown")
            if source not in sources:
                sources[source] = []
            sources[source].append(article)
        
        # Analyze coverage
        coverage_analysis = {
            "topic": topic,
            "total_articles": len(articles),
            "sources_count": len(sources),
            "sources": [],
            "headlines": []
        }
        
        for source, source_articles in sources.items():
            coverage_analysis["sources"].append({
                "name": source,
                "article_count": len(source_articles)
            })
            for article in source_articles[:2]:  # Top 2 per source
                coverage_analysis["headlines"].append({
                    "source": source,
                    "title": article.get("title"),
                    "url": article.get("url")
                })
        
        return coverage_analysis


class RealTimeFactChecker:
    """Unified real-time fact-checking service"""
    
    def __init__(self):
        self.wikipedia = WikipediaVerifier()
        self.wikidata = WikidataVerifier()
        self.news = NewsComparator()
    
    def full_verification(self, text: str, topic: Optional[str] = None) -> Dict:
        """Run all fact-checking methods"""
        results = {
            "wikipedia": None,
            "entities": None,
            "news_coverage": None
        }
        
        # Wikipedia verification
        results["wikipedia"] = self.wikipedia.verify_claim(text[:200])
        
        # Entity verification
        results["entities"] = self.wikidata.verify_entities(text)
        
        # News comparison (if topic provided or extract from text)
        search_topic = topic or text[:100]
        results["news_coverage"] = self.news.compare_coverage(search_topic)
        
        # Calculate overall verification score
        wiki_score = results["wikipedia"].get("confidence", 0)
        entity_score = min(results["entities"].get("entities_verified", 0) * 20, 100)
        news_score = 50 if not results["news_coverage"].get("error") else 0
        
        results["verification_score"] = int((wiki_score + entity_score + news_score) / 3)
        results["sources_checked"] = 3
        
        return results


# Singleton instance
_factchecker = None

def get_realtime_factchecker() -> RealTimeFactChecker:
    """Get or create fact-checker instance"""
    global _factchecker
    if _factchecker is None:
        _factchecker = RealTimeFactChecker()
    return _factchecker

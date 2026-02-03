"""
Fact-Check Service
Integrates with Google Fact Check API to verify claims
"""

import re
import requests
from typing import List, Dict, Optional
import os


class FactCheckService:
    """Service for verifying claims using fact-check APIs"""
    
    # Google Fact Check Tools API endpoint
    GOOGLE_API_URL = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize fact-check service"""
        self.api_key = api_key or os.getenv("GOOGLE_FACTCHECK_API_KEY")
        self._claim_patterns = [
            r"according to .+?,",
            r"studies show that",
            r"research proves",
            r"experts say",
            r"scientists have found",
            r"\d+% of",
            r"is proven to",
            r"has been confirmed",
        ]
    
    def extract_claims(self, text: str) -> List[str]:
        """
        Extract verifiable claims from text
        Returns list of potential claims to check
        """
        claims = []
        sentences = re.split(r'[.!?]', text)
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence or len(sentence) < 20:
                continue
                
            # Check if sentence contains claim indicators
            is_claim = any(
                re.search(pattern, sentence.lower()) 
                for pattern in self._claim_patterns
            )
            
            # Also check for statistics or numbers
            has_statistics = bool(re.search(r'\d+\s*%|\$\d+|\d+\s*(million|billion|thousand)', sentence.lower()))
            
            if is_claim or has_statistics:
                claims.append(sentence[:200])  # Limit length
        
        return claims[:5]  # Return top 5 claims
    
    def search_fact_checks(self, query: str) -> List[Dict]:
        """
        Search Google Fact Check API for existing fact-checks
        """
        if not self.api_key:
            # Return simulated results if no API key
            return self._simulate_fact_check(query)
        
        try:
            params = {
                "key": self.api_key,
                "query": query,
                "languageCode": "en"
            }
            
            response = requests.get(self.GOOGLE_API_URL, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return self._parse_google_response(data)
            else:
                return []
                
        except Exception as e:
            print(f"Fact-check API error: {e}")
            return []
    
    def _parse_google_response(self, data: dict) -> List[Dict]:
        """Parse Google Fact Check API response"""
        results = []
        
        claims = data.get("claims", [])
        for claim in claims[:3]:  # Limit to 3 results
            claim_review = claim.get("claimReview", [{}])[0]
            
            results.append({
                "claim": claim.get("text", ""),
                "claimant": claim.get("claimant", "Unknown"),
                "rating": claim_review.get("textualRating", "Unknown"),
                "publisher": claim_review.get("publisher", {}).get("name", "Unknown"),
                "url": claim_review.get("url", ""),
                "title": claim_review.get("title", "")
            })
        
        return results
    
    def _simulate_fact_check(self, query: str) -> List[Dict]:
        """
        Simulate fact-check results for demo purposes
        Uses keyword matching to generate plausible results
        """
        query_lower = query.lower()
        
        # Common misinformation patterns
        misinformation_keywords = [
            "cure", "miracle", "secret", "they don't want you to know",
            "100%", "guaranteed", "shocking", "breaking", "urgent",
            "conspiracy", "cover up", "hidden truth"
        ]
        
        credible_keywords = [
            "study", "research", "university", "peer-reviewed",
            "according to", "scientists", "data shows"
        ]
        
        is_suspicious = any(kw in query_lower for kw in misinformation_keywords)
        is_credible = any(kw in query_lower for kw in credible_keywords)
        
        if is_suspicious:
            return [{
                "claim": query[:100],
                "claimant": "Various social media posts",
                "rating": "False",
                "publisher": "Fact-Check Analysis",
                "url": "",
                "title": "This claim contains common misinformation patterns"
            }]
        elif is_credible:
            return [{
                "claim": query[:100],
                "claimant": "News sources",
                "rating": "Needs Context",
                "publisher": "Fact-Check Analysis",
                "url": "",
                "title": "This claim may be accurate but requires verification"
            }]
        else:
            return [{
                "claim": query[:100],
                "claimant": "Unknown",
                "rating": "Unverified",
                "publisher": "Fact-Check Analysis",
                "url": "",
                "title": "No existing fact-checks found for this claim"
            }]
    
    def verify_article(self, text: str) -> Dict:
        """
        Full article verification
        Extracts claims and checks each one
        """
        claims = self.extract_claims(text)
        
        verified_claims = []
        overall_rating = "Unverified"
        
        false_count = 0
        true_count = 0
        
        for claim in claims:
            results = self.search_fact_checks(claim)
            
            for result in results:
                verified_claims.append({
                    "original_claim": claim,
                    **result
                })
                
                rating = result.get("rating", "").lower()
                if "false" in rating or "fake" in rating:
                    false_count += 1
                elif "true" in rating or "accurate" in rating:
                    true_count += 1
        
        # Determine overall rating
        if false_count > 0:
            overall_rating = "Contains False Claims"
        elif true_count > 0:
            overall_rating = "Contains Verified Claims"
        else:
            overall_rating = "Claims Not Verified"
        
        return {
            "claims_found": len(claims),
            "claims_checked": len(verified_claims),
            "overall_rating": overall_rating,
            "verified_claims": verified_claims,
            "false_claims_count": false_count,
            "true_claims_count": true_count
        }


# Singleton instance
_fact_checker = None

def get_fact_checker() -> FactCheckService:
    """Get or create fact-check service instance"""
    global _fact_checker
    if _fact_checker is None:
        _fact_checker = FactCheckService()
    return _fact_checker

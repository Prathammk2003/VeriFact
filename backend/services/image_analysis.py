"""
Image Analysis Service
Detects bias and manipulation in images
"""

import os
import re
import base64
import requests
from typing import Dict, Optional
from io import BytesIO


class ImageAnalysisService:
    """
    Service for analyzing images for bias and manipulation
    Uses heuristics and optional AI vision APIs
    """
    
    def __init__(self):
        """Initialize image analysis service"""
        self.openai_key = os.getenv("OPENAI_API_KEY")
    
    def analyze_image_url(self, image_url: str) -> Dict:
        """Analyze an image from URL"""
        try:
            # Download image
            response = requests.get(image_url, timeout=10)
            if response.status_code == 200:
                image_data = base64.b64encode(response.content).decode()
                return self.analyze_image_data(image_data, image_url)
            else:
                return self._error_response("Failed to download image")
        except Exception as e:
            return self._error_response(str(e))
    
    def analyze_image_data(self, base64_data: str, source_url: str = None) -> Dict:
        """Analyze image from base64 data"""
        
        # Check if we have OpenAI API for vision analysis
        if self.openai_key:
            return self._openai_vision_analysis(base64_data, source_url)
        else:
            return self._heuristic_analysis(base64_data, source_url)
    
    def _openai_vision_analysis(self, base64_data: str, source_url: str) -> Dict:
        """Use OpenAI Vision API for image analysis"""
        try:
            import openai
            
            client = openai.OpenAI(api_key=self.openai_key)
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """Analyze this news image for potential bias and manipulation. Evaluate:

1. **Image Authenticity** (0-100): Does this appear to be an authentic photograph or potentially AI-generated/manipulated?

2. **Framing Bias**: How is the subject framed? Is there evidence of selective cropping or angle choice to push a narrative?

3. **Emotional Manipulation**: Does the image appear designed to evoke specific emotions (fear, anger, sympathy)?

4. **Context Concerns**: Could this image be misleading if taken out of context?

5. **Red Flags**: Any visual signs of manipulation (lighting inconsistencies, unnatural edges, clone stamps)?

Provide a structured analysis with scores and brief explanations."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_data}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=800
            )
            
            analysis_text = response.choices[0].message.content
            
            return {
                "status": "success",
                "provider": "OpenAI Vision",
                "analysis": analysis_text,
                "authenticity_score": self._extract_score(analysis_text, "authenticity"),
                "manipulation_detected": self._detect_manipulation_keywords(analysis_text),
                "confidence": 90
            }
            
        except Exception as e:
            print(f"OpenAI Vision error: {e}")
            return self._heuristic_analysis(base64_data, source_url)
    
    def _heuristic_analysis(self, base64_data: str, source_url: str) -> Dict:
        """Perform heuristic analysis without AI APIs"""
        
        # Basic image metadata analysis
        image_size = len(base64_data) * 3 / 4  # Approximate decoded size
        
        # Check source URL for known stock photo sites
        is_stock = False
        stock_indicators = ["shutterstock", "gettyimages", "istock", "adobe.stock", "pexels", "unsplash"]
        if source_url:
            is_stock = any(site in source_url.lower() for site in stock_indicators)
        
        # Basic heuristic scores
        authenticity_score = 70  # Default moderate score
        
        if is_stock:
            authenticity_score = 85  # Stock photos are usually authentic
        
        if image_size < 5000:  # Very small image
            authenticity_score -= 10
        
        analysis = f"""## Image Analysis (Heuristic Mode)

### Authenticity Assessment
- **Estimated Score**: {authenticity_score}%
- **Image Size**: {image_size/1024:.1f} KB
- **Stock Photo**: {'Likely' if is_stock else 'Unknown'}

### Recommendations
- Verify the image source through reverse image search
- Check if the image has been used in other contexts
- Look for original photographer or news agency credits

### Limitations
This analysis uses basic heuristics. For advanced manipulation detection,
configure an OpenAI API key for AI-powered vision analysis."""

        return {
            "status": "success",
            "provider": "Heuristic Analysis",
            "analysis": analysis,
            "authenticity_score": authenticity_score,
            "manipulation_detected": False,
            "is_stock_photo": is_stock,
            "confidence": 50
        }
    
    def _extract_score(self, text: str, score_type: str) -> int:
        """Extract numerical score from analysis text"""
        patterns = [
            rf'{score_type}[:\s]*(\d+)',
            rf'{score_type}.*?(\d+)\s*%',
            rf'{score_type}.*?score[:\s]*(\d+)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        
        return 50  # Default if not found
    
    def _detect_manipulation_keywords(self, text: str) -> bool:
        """Check if analysis mentions manipulation"""
        manipulation_indicators = [
            "manipulated", "edited", "altered", "fake",
            "inconsistent", "artificial", "generated",
            "suspicious", "tampered"
        ]
        
        text_lower = text.lower()
        return any(indicator in text_lower for indicator in manipulation_indicators)
    
    def _error_response(self, error: str) -> Dict:
        """Return error response"""
        return {
            "status": "error",
            "error": error,
            "analysis": None,
            "authenticity_score": 0,
            "manipulation_detected": False,
            "confidence": 0
        }
    
    def extract_images_from_article(self, html_content: str) -> list:
        """Extract image URLs from article HTML"""
        img_pattern = re.compile(r'<img[^>]+src=["\']([^"\']+)["\']', re.IGNORECASE)
        matches = img_pattern.findall(html_content)
        
        # Filter to likely content images
        filtered = []
        for url in matches:
            # Skip common non-content images
            skip_patterns = ["logo", "icon", "avatar", "button", "ad", "tracking", "pixel"]
            if not any(pattern in url.lower() for pattern in skip_patterns):
                filtered.append(url)
        
        return filtered[:5]  # Return max 5 images


# Singleton instance
_image_service = None

def get_image_service() -> ImageAnalysisService:
    """Get or create image analysis service instance"""
    global _image_service
    if _image_service is None:
        _image_service = ImageAnalysisService()
    return _image_service

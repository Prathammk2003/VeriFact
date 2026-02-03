"""
Credibility Analyzer Module
Detects fake news and assigns credibility scores
"""

from typing import Dict, Any, Optional
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline


class CredibilityAnalyzer:
    """
    Analyzes news articles for credibility using transformer models.
    Uses RoBERTa fine-tuned on fake news datasets.
    """
    
    def __init__(self, model_name: str = "hamzab/roberta-fake-news-classification"):
        """
        Initialize the credibility analyzer
        
        Args:
            model_name: HuggingFace model identifier
        """
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()
        
    def _load_model(self):
        """Load the transformer model and tokenizer"""
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForSequenceClassification.from_pretrained(self.model_name)
            self.model.to(self.device)
            self.model.eval()
            
            self.pipeline = pipeline(
                "text-classification",
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1,
                truncation=True,
                max_length=512
            )
            print(f"✓ Credibility model loaded: {self.model_name}")
        except Exception as e:
            print(f"✗ Failed to load credibility model: {e}")
            self.pipeline = None
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for credibility
        
        Args:
            text: Article text to analyze
            
        Returns:
            Dictionary with credibility score, label, and confidence
        """
        if not self.pipeline:
            return self._fallback_analysis(text)
            
        try:
            # Truncate text for model
            text = text[:2000] if len(text) > 2000 else text
            
            result = self.pipeline(text)[0]
            
            # Normalize label and score
            label = result['label'].upper()
            score = result['score']
            
            # Convert to credibility score (0-100)
            # If label indicates "REAL" or "RELIABLE", high credibility
            # If "FAKE" or "UNRELIABLE", low credibility
            if 'FAKE' in label or 'FALSE' in label or label == '0':
                credibility_score = (1 - score) * 100
                credibility_label = "Low Credibility"
            else:
                credibility_score = score * 100
                credibility_label = "High Credibility"
            
            # Determine risk level
            if credibility_score >= 70:
                risk_level = "low"
            elif credibility_score >= 40:
                risk_level = "medium"
            else:
                risk_level = "high"
                
            return {
                "credibility_score": round(credibility_score, 2),
                "credibility_label": credibility_label,
                "confidence": round(score * 100, 2),
                "risk_level": risk_level,
                "model_prediction": label,
                "model_used": self.model_name
            }
            
        except Exception as e:
            return {
                "credibility_score": 50.0,
                "credibility_label": "Analysis Error",
                "confidence": 0.0,
                "risk_level": "unknown",
                "error": str(e),
                "model_used": self.model_name
            }
    
    def _fallback_analysis(self, text: str) -> Dict[str, Any]:
        """
        Fallback heuristic analysis when model is unavailable
        Uses keyword-based scoring
        """
        text_lower = text.lower()
        
        # Credibility-boosting indicators
        credible_indicators = [
            "according to", "research shows", "study found",
            "officials said", "confirmed", "verified",
            "reuters", "associated press", "peer-reviewed"
        ]
        
        # Credibility-reducing indicators
        suspicious_indicators = [
            "shocking", "unbelievable", "you won't believe",
            "they don't want you to know", "secret",
            "miracle", "conspiracy", "hoax", "breaking"
        ]
        
        credible_count = sum(1 for ind in credible_indicators if ind in text_lower)
        suspicious_count = sum(1 for ind in suspicious_indicators if ind in text_lower)
        
        # Calculate score
        base_score = 50
        score = base_score + (credible_count * 10) - (suspicious_count * 15)
        score = max(0, min(100, score))
        
        return {
            "credibility_score": round(score, 2),
            "credibility_label": "Heuristic Analysis",
            "confidence": 30.0,
            "risk_level": "medium",
            "model_prediction": "FALLBACK",
            "model_used": "heuristic",
            "note": "Model unavailable, using keyword-based analysis"
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "loaded": self.pipeline is not None
        }

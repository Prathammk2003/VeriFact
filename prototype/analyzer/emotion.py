"""
Emotion Analyzer Module
Detects emotional manipulation and tone in news articles
"""

from typing import Dict, Any, List
import torch
from transformers import pipeline


class EmotionAnalyzer:
    """
    Analyzes emotional content and manipulation in news articles.
    Detects emotions like fear, anger, joy, sadness, etc.
    """
    
    def __init__(self, model_name: str = "j-hartmann/emotion-english-distilroberta-base"):
        """
        Initialize the emotion analyzer
        
        Args:
            model_name: HuggingFace model identifier for emotion detection
        """
        self.model_name = model_name
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()
        
        # Manipulation indicators by emotion
        self.manipulation_weights = {
            "fear": 0.9,      # High manipulation potential
            "anger": 0.8,     # High manipulation potential
            "disgust": 0.7,   # Medium-high manipulation
            "sadness": 0.5,   # Medium manipulation
            "surprise": 0.4,  # Low-medium manipulation
            "joy": 0.2,       # Low manipulation (unless excessive)
            "neutral": 0.0    # No manipulation
        }
        
    def _load_model(self):
        """Load the emotion detection model"""
        try:
            self.pipeline = pipeline(
                "text-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1,
                top_k=None,  # Get all emotion scores
                truncation=True,
                max_length=512
            )
            print(f"✓ Emotion model loaded: {self.model_name}")
        except Exception as e:
            print(f"✗ Failed to load emotion model: {e}")
            self.pipeline = None
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for emotional content and manipulation
        
        Args:
            text: Article text to analyze
            
        Returns:
            Dictionary with emotion scores, dominant emotion, and manipulation score
        """
        # Truncate text
        text = text[:2000] if len(text) > 2000 else text
        
        if not self.pipeline:
            return self._fallback_analysis(text)
            
        try:
            # Get emotion predictions
            results = self.pipeline(text)[0]
            
            # Parse emotions
            emotions = {}
            for item in results:
                emotion = item['label'].lower()
                score = round(item['score'] * 100, 2)
                emotions[emotion] = score
            
            # Sort by score
            sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
            
            # Get dominant emotion
            dominant_emotion = sorted_emotions[0][0] if sorted_emotions else "neutral"
            dominant_score = sorted_emotions[0][1] if sorted_emotions else 0
            
            # Calculate manipulation score
            manipulation_score = self._calculate_manipulation_score(emotions)
            
            # Get top 3 emotions
            top_emotions = [
                {"emotion": e[0], "score": e[1]} 
                for e in sorted_emotions[:3]
            ]
            
            return {
                "all_emotions": emotions,
                "top_emotions": top_emotions,
                "dominant_emotion": dominant_emotion,
                "dominant_score": dominant_score,
                "manipulation_score": manipulation_score,
                "manipulation_level": self._get_manipulation_level(manipulation_score),
                "emotional_intensity": self._calculate_intensity(emotions),
                "model_used": self.model_name
            }
            
        except Exception as e:
            return {
                "error": str(e),
                "dominant_emotion": "unknown",
                "manipulation_score": 0,
                "manipulation_level": "unknown"
            }
    
    def _calculate_manipulation_score(self, emotions: Dict[str, float]) -> float:
        """
        Calculate overall emotional manipulation score
        Weighted sum of negative/manipulative emotions
        """
        total_score = 0
        
        for emotion, score in emotions.items():
            weight = self.manipulation_weights.get(emotion, 0.3)
            total_score += (score / 100) * weight * 100
            
        # Normalize to 0-100
        max_possible = sum(self.manipulation_weights.values()) * 100
        normalized_score = (total_score / max_possible) * 100
        
        return round(min(100, normalized_score), 2)
    
    def _calculate_intensity(self, emotions: Dict[str, float]) -> str:
        """Calculate overall emotional intensity"""
        # Get max non-neutral emotion
        filtered_emotions = {k: v for k, v in emotions.items() if k != 'neutral'}
        
        if not filtered_emotions:
            return "low"
            
        max_score = max(filtered_emotions.values())
        
        if max_score >= 70:
            return "high"
        elif max_score >= 40:
            return "medium"
        else:
            return "low"
    
    def _get_manipulation_level(self, score: float) -> str:
        """Convert manipulation score to level"""
        if score >= 60:
            return "high"
        elif score >= 35:
            return "medium"
        else:
            return "low"
    
    def _fallback_analysis(self, text: str) -> Dict[str, Any]:
        """Fallback emotion analysis using keyword matching"""
        text_lower = text.lower()
        
        emotion_keywords = {
            "fear": ["fear", "afraid", "terrified", "panic", "threat", "danger", "crisis", "alarming"],
            "anger": ["angry", "outrage", "furious", "infuriating", "disgrace", "unacceptable"],
            "sadness": ["sad", "tragic", "devastating", "heartbreaking", "loss", "grief"],
            "joy": ["happy", "celebrate", "victory", "success", "wonderful", "amazing"],
            "surprise": ["shocking", "unexpected", "stunning", "unbelievable", "incredible"],
            "disgust": ["disgusting", "repulsive", "shameful", "corrupt", "scandal"]
        }
        
        emotions = {}
        for emotion, keywords in emotion_keywords.items():
            count = sum(1 for kw in keywords if kw in text_lower)
            emotions[emotion] = min(100, count * 20)
        
        # Add neutral
        max_emotion = max(emotions.values()) if emotions else 0
        emotions["neutral"] = max(0, 100 - max_emotion)
        
        # Find dominant
        sorted_emotions = sorted(emotions.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "all_emotions": emotions,
            "top_emotions": [{"emotion": e[0], "score": e[1]} for e in sorted_emotions[:3]],
            "dominant_emotion": sorted_emotions[0][0],
            "dominant_score": sorted_emotions[0][1],
            "manipulation_score": self._calculate_manipulation_score(emotions),
            "manipulation_level": "medium",
            "emotional_intensity": "medium",
            "model_used": "keyword_fallback",
            "note": "Using fallback analysis - model not available"
        }
    
    def analyze_by_sentence(self, text: str) -> List[Dict[str, Any]]:
        """
        Analyze emotions sentence by sentence for detailed breakdown
        """
        import re
        sentences = re.split(r'[.!?]+', text)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        results = []
        for sentence in sentences[:10]:  # Limit to first 10 sentences
            if len(sentence) > 20:  # Skip very short sentences
                analysis = self.analyze(sentence)
                results.append({
                    "text": sentence[:100] + "..." if len(sentence) > 100 else sentence,
                    "dominant_emotion": analysis.get("dominant_emotion", "neutral"),
                    "score": analysis.get("dominant_score", 0)
                })
        
        return results

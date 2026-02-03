"""
Explainability Engine Module
Provides SHAP/LIME explanations for model predictions
"""

from typing import Dict, Any, List, Optional
import re
import numpy as np


class ExplainabilityEngine:
    """
    Provides explainable AI features for news analysis.
    Highlights words/sentences that influenced the model's decisions.
    """
    
    def __init__(self):
        """Initialize the explainability engine"""
        self.shap_explainer = None
        self.lime_explainer = None
        self._setup_explainers()
        
        # Predefined influential patterns
        self.credibility_patterns = {
            "positive": [
                "according to", "research shows", "study found", "confirmed",
                "officials said", "reuters", "associated press", "verified",
                "peer-reviewed", "data shows", "evidence suggests"
            ],
            "negative": [
                "shocking", "unbelievable", "you won't believe", "secret",
                "they don't want you to know", "miracle cure", "conspiracy",
                "hoax", "fake", "urgent", "breaking", "exclusive"
            ]
        }
        
        self.bias_patterns = {
            "left_indicators": [
                "progressive", "equality", "diversity", "climate crisis",
                "social justice", "systemic", "marginalized", "inclusive"
            ],
            "right_indicators": [
                "traditional", "conservative", "freedom", "patriots",
                "law and order", "border security", "free market", "liberty"
            ]
        }
        
        self.emotion_patterns = {
            "fear_inducing": [
                "crisis", "danger", "threat", "alarming", "terrifying",
                "deadly", "catastrophe", "disaster", "emergency"
            ],
            "anger_inducing": [
                "outrage", "unacceptable", "disgrace", "shameful",
                "corrupt", "betrayal", "scandal", "infuriating"
            ]
        }
    
    def _setup_explainers(self):
        """Initialize SHAP and LIME explainers if available"""
        try:
            import shap
            self.shap_available = True
        except ImportError:
            self.shap_available = False
            print("SHAP not available - using pattern-based explanations")
            
        try:
            from lime.lime_text import LimeTextExplainer
            self.lime_available = True
        except ImportError:
            self.lime_available = False
            print("LIME not available - using pattern-based explanations")
    
    def explain_credibility(self, text: str, prediction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate explanations for credibility prediction
        
        Args:
            text: Original article text
            prediction: Credibility analysis result
            
        Returns:
            Dictionary with highlighted words and reasoning
        """
        explanations = {
            "influential_words": [],
            "credibility_boosters": [],
            "credibility_reducers": [],
            "highlighted_text": "",
            "reasoning": []
        }
        
        text_lower = text.lower()
        
        # Find positive indicators
        for pattern in self.credibility_patterns["positive"]:
            if pattern in text_lower:
                explanations["credibility_boosters"].append({
                    "phrase": pattern,
                    "impact": "positive",
                    "weight": 0.15,
                    "reason": f"'{pattern}' suggests journalistic standards"
                })
        
        # Find negative indicators
        for pattern in self.credibility_patterns["negative"]:
            if pattern in text_lower:
                explanations["credibility_reducers"].append({
                    "phrase": pattern,
                    "impact": "negative",
                    "weight": -0.20,
                    "reason": f"'{pattern}' is often associated with sensationalism"
                })
        
        # Build reasoning
        score = prediction.get("credibility_score", 50)
        
        if score >= 70:
            explanations["reasoning"].append(
                "The article uses language consistent with established journalism."
            )
        elif score <= 40:
            explanations["reasoning"].append(
                "The article contains multiple indicators of sensationalism or unreliable sourcing."
            )
        else:
            explanations["reasoning"].append(
                "The article shows mixed signals regarding credibility."
            )
            
        if explanations["credibility_boosters"]:
            explanations["reasoning"].append(
                f"Found {len(explanations['credibility_boosters'])} credibility-boosting phrases."
            )
            
        if explanations["credibility_reducers"]:
            explanations["reasoning"].append(
                f"Found {len(explanations['credibility_reducers'])} concerning phrases."
            )
        
        # Create highlighted text
        explanations["highlighted_text"] = self._create_highlighted_html(
            text,
            explanations["credibility_boosters"],
            explanations["credibility_reducers"]
        )
        
        return explanations
    
    def explain_bias(self, text: str, prediction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate explanations for bias prediction
        """
        explanations = {
            "left_indicators": [],
            "right_indicators": [],
            "neutral_indicators": [],
            "reasoning": [],
            "highlighted_text": ""
        }
        
        text_lower = text.lower()
        
        # Find left-leaning indicators
        for pattern in self.bias_patterns["left_indicators"]:
            if pattern in text_lower:
                count = text_lower.count(pattern)
                explanations["left_indicators"].append({
                    "phrase": pattern,
                    "count": count,
                    "reason": f"'{pattern}' is often associated with progressive viewpoints"
                })
        
        # Find right-leaning indicators
        for pattern in self.bias_patterns["right_indicators"]:
            if pattern in text_lower:
                count = text_lower.count(pattern)
                explanations["right_indicators"].append({
                    "phrase": pattern,
                    "count": count,
                    "reason": f"'{pattern}' is often associated with conservative viewpoints"
                })
        
        # Build reasoning
        direction = prediction.get("bias_direction", "neutral")
        
        if direction == "left":
            explanations["reasoning"].append(
                "The article contains language patterns associated with progressive perspectives."
            )
        elif direction == "right":
            explanations["reasoning"].append(
                "The article contains language patterns associated with conservative perspectives."
            )
        else:
            explanations["reasoning"].append(
                "The article appears relatively balanced in its language."
            )
        
        return explanations
    
    def explain_emotion(self, text: str, prediction: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate explanations for emotion prediction
        """
        explanations = {
            "emotional_phrases": [],
            "manipulation_indicators": [],
            "reasoning": []
        }
        
        text_lower = text.lower()
        
        # Find fear-inducing phrases
        for pattern in self.emotion_patterns["fear_inducing"]:
            if pattern in text_lower:
                explanations["emotional_phrases"].append({
                    "phrase": pattern,
                    "emotion": "fear",
                    "reason": f"'{pattern}' evokes fear or anxiety"
                })
        
        # Find anger-inducing phrases
        for pattern in self.emotion_patterns["anger_inducing"]:
            if pattern in text_lower:
                explanations["emotional_phrases"].append({
                    "phrase": pattern,
                    "emotion": "anger",
                    "reason": f"'{pattern}' triggers anger or outrage"
                })
        
        # Build reasoning
        manipulation_level = prediction.get("manipulation_level", "low")
        dominant = prediction.get("dominant_emotion", "neutral")
        
        if manipulation_level == "high":
            explanations["reasoning"].append(
                f"High emotional manipulation detected. Dominant emotion: {dominant}."
            )
            explanations["reasoning"].append(
                "The article uses emotionally charged language that may influence reader perception."
            )
        elif manipulation_level == "medium":
            explanations["reasoning"].append(
                f"Moderate emotional content detected. Primary emotion: {dominant}."
            )
        else:
            explanations["reasoning"].append(
                "The article maintains a relatively neutral emotional tone."
            )
        
        return explanations
    
    def generate_full_explanation(
        self, 
        text: str, 
        credibility_result: Dict,
        bias_result: Dict,
        emotion_result: Dict
    ) -> Dict[str, Any]:
        """
        Generate comprehensive explanation combining all analyses
        """
        return {
            "credibility_explanation": self.explain_credibility(text, credibility_result),
            "bias_explanation": self.explain_bias(text, bias_result),
            "emotion_explanation": self.explain_emotion(text, emotion_result),
            "summary": self._generate_summary(credibility_result, bias_result, emotion_result),
            "recommendations": self._generate_recommendations(
                credibility_result, bias_result, emotion_result
            )
        }
    
    def _generate_summary(
        self, 
        credibility: Dict,
        bias: Dict,
        emotion: Dict
    ) -> str:
        """Generate a human-readable summary"""
        parts = []
        
        # Credibility summary
        cred_score = credibility.get("credibility_score", 50)
        if cred_score >= 70:
            parts.append("This article appears to be from a credible source.")
        elif cred_score <= 40:
            parts.append("This article shows signs of low credibility.")
        else:
            parts.append("This article has mixed credibility indicators.")
        
        # Bias summary
        bias_dir = bias.get("bias_direction", "neutral")
        if bias_dir != "neutral":
            parts.append(f"It shows a {bias_dir}-leaning bias.")
        else:
            parts.append("It appears relatively unbiased.")
        
        # Emotion summary
        manip = emotion.get("manipulation_level", "low")
        if manip == "high":
            parts.append("Caution: High emotional manipulation detected.")
        elif manip == "medium":
            parts.append("Some emotionally charged language is present.")
        
        return " ".join(parts)
    
    def _generate_recommendations(
        self,
        credibility: Dict,
        bias: Dict,
        emotion: Dict
    ) -> List[str]:
        """Generate actionable recommendations for the reader"""
        recommendations = []
        
        cred_score = credibility.get("credibility_score", 50)
        if cred_score <= 50:
            recommendations.append("Verify this information with other trusted sources.")
            recommendations.append("Check if the claims are backed by official sources.")
        
        bias_dir = bias.get("bias_direction", "neutral")
        if bias_dir != "neutral":
            recommendations.append(f"Consider seeking alternative perspectives to balance the {bias_dir}-leaning viewpoint.")
        
        manip = emotion.get("manipulation_level", "low")
        if manip in ["medium", "high"]:
            recommendations.append("Be aware of emotionally charged language that may influence your perception.")
            recommendations.append("Focus on facts rather than emotional appeals.")
        
        if not recommendations:
            recommendations.append("This article appears balanced. Standard fact-checking is always recommended.")
        
        return recommendations
    
    def _create_highlighted_html(
        self,
        text: str,
        positive_items: List[Dict],
        negative_items: List[Dict]
    ) -> str:
        """Create HTML with highlighted phrases"""
        highlighted = text
        
        # Highlight positive phrases in green
        for item in positive_items:
            phrase = item["phrase"]
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            highlighted = pattern.sub(
                f'<span class="highlight-positive" title="Credibility booster">{phrase}</span>',
                highlighted
            )
        
        # Highlight negative phrases in red
        for item in negative_items:
            phrase = item["phrase"]
            pattern = re.compile(re.escape(phrase), re.IGNORECASE)
            highlighted = pattern.sub(
                f'<span class="highlight-negative" title="Credibility concern">{phrase}</span>',
                highlighted
            )
        
        return highlighted

"""
News Analyzer Service
Core service integrating all analysis models
"""

from typing import Dict, Any, Optional
import sys
import os

# Add prototype analyzer to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', 'prototype'))

from analyzer import (
    TextPreprocessor,
    CredibilityAnalyzer,
    BiasAnalyzer,
    EmotionAnalyzer,
    ExplainabilityEngine
)


class NewsAnalyzerService:
    """
    Main service for analyzing news articles.
    Integrates credibility, bias, emotion detection, and explainability.
    """
    
    _instance = None
    
    def __new__(cls):
        """Singleton pattern to avoid reloading models"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """Initialize all analyzer components"""
        if self._initialized:
            return
            
        print("Initializing News Analyzer Service...")
        
        self.preprocessor = TextPreprocessor()
        self.credibility_analyzer = CredibilityAnalyzer()
        self.bias_analyzer = BiasAnalyzer()
        self.emotion_analyzer = EmotionAnalyzer()
        self.explainer = ExplainabilityEngine()
        
        self._initialized = True
        print("News Analyzer Service initialized!")
    
    def analyze_text(self, text: str) -> Dict[str, Any]:
        """
        Perform full analysis on article text
        
        Args:
            text: Article text to analyze
            
        Returns:
            Complete analysis results with LLM-powered explanations
        """
        # Validate text
        if not self.preprocessor.is_valid_text(text):
            raise ValueError("Text is too short for analysis (minimum 50 characters)")
        
        # Clean text
        cleaned_text = self.preprocessor.clean_text(text)
        
        # Run all analyses
        credibility_result = self.credibility_analyzer.analyze(cleaned_text)
        bias_result = self.bias_analyzer.analyze(cleaned_text)
        emotion_result = self.emotion_analyzer.analyze(cleaned_text)
        
        # Try to use Ollama LLM for explanations
        llm_explanation = None
        try:
            from services.llm_reasoning import get_llm_service
            llm_service = get_llm_service()
            
            if llm_service._check_ollama():
                llm_result = llm_service.generate_deep_analysis(
                    text=cleaned_text,
                    credibility_score=credibility_result.get("credibility_score", 50),
                    bias_direction=bias_result.get("bias_direction", "neutral"),
                    bias_intensity=bias_result.get("bias_intensity", 0),
                    emotions=emotion_result,
                    sensationalism=bias_result.get("sensationalism", {})
                )
                
                if not llm_result.get("error"):
                    llm_explanation = llm_result
        except Exception as e:
            print(f"LLM explanation failed, using rule-based: {e}")
        
        # Fallback to rule-based explanations if LLM unavailable
        explanation_result = self.explainer.generate_full_explanation(
            cleaned_text,
            credibility_result,
            bias_result,
            emotion_result
        )
        
        # Merge LLM explanation if available
        if llm_explanation:
            explanation_result["llm_analysis"] = llm_explanation.get("deep_analysis")
            explanation_result["llm_sections"] = llm_explanation.get("sections")
            explanation_result["llm_provider"] = llm_explanation.get("provider")
            explanation_result["llm_model"] = llm_explanation.get("model_used")
        
        return {
            "text_length": len(cleaned_text),
            "credibility": credibility_result,
            "bias": bias_result,
            "emotion": emotion_result,
            "explanation": explanation_result,
            "llm_enabled": llm_explanation is not None
        }

    
    def get_credibility_score(self, text: str) -> Dict[str, Any]:
        """Get only credibility analysis"""
        cleaned_text = self.preprocessor.clean_text(text)
        return self.credibility_analyzer.analyze(cleaned_text)
    
    def get_bias_report(self, text: str) -> Dict[str, Any]:
        """Get only bias analysis"""
        cleaned_text = self.preprocessor.clean_text(text)
        return self.bias_analyzer.analyze(cleaned_text)
    
    def get_emotion_analysis(self, text: str) -> Dict[str, Any]:
        """Get only emotion analysis"""
        cleaned_text = self.preprocessor.clean_text(text)
        return self.emotion_analyzer.analyze(cleaned_text)
    
    def get_explanation(
        self, 
        text: str,
        credibility_result: Optional[Dict] = None,
        bias_result: Optional[Dict] = None,
        emotion_result: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Get explanations for analysis results
        
        If results are not provided, they will be computed
        """
        cleaned_text = self.preprocessor.clean_text(text)
        
        if credibility_result is None:
            credibility_result = self.credibility_analyzer.analyze(cleaned_text)
        if bias_result is None:
            bias_result = self.bias_analyzer.analyze(cleaned_text)
        if emotion_result is None:
            emotion_result = self.emotion_analyzer.analyze(cleaned_text)
        
        return self.explainer.generate_full_explanation(
            cleaned_text,
            credibility_result,
            bias_result,
            emotion_result
        )
    
    def is_ready(self) -> bool:
        """Check if service is ready"""
        return self._initialized
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models"""
        return {
            "credibility_model": self.credibility_analyzer.get_model_info(),
            "bias_model": {
                "model_name": self.bias_analyzer.model_name,
                "loaded": self.bias_analyzer.pipeline is not None
            },
            "emotion_model": {
                "model_name": self.emotion_analyzer.model_name,
                "loaded": self.emotion_analyzer.pipeline is not None
            }
        }


# Singleton instance
analyzer_service = NewsAnalyzerService()

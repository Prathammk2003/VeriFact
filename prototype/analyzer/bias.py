"""
Bias Analyzer Module
Detects political and semantic bias in news articles
"""

from typing import Dict, Any, List
import torch
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import re


class BiasAnalyzer:
    """
    Analyzes news articles for political and semantic bias.
    Detects Left, Center, Right bias directions.
    """
    
    def __init__(self, model_name: str = "valurank/distilroberta-bias"):
        """
        Initialize the bias analyzer
        
        Args:
            model_name: HuggingFace model identifier for bias detection
        """
        self.model_name = model_name
        self.pipeline = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self._load_model()
        
        # Political keywords for enhanced analysis (expanded lexicon)
        self.left_keywords = [
            "progressive", "liberal", "socialist", "equality", "diversity",
            "climate change", "universal healthcare", "gun control",
            "immigration reform", "social justice", "regulation",
            "systemic racism", "wealth inequality", "green new deal",
            "reproductive rights", "lgbtq rights", "defund police",
            "workers rights", "living wage", "medicare for all"
        ]
        
        self.right_keywords = [
            "conservative", "traditional", "free market", "deregulation",
            "border security", "second amendment", "pro-life",
            "fiscal responsibility", "law and order", "small government",
            "religious freedom", "patriot", "constitutional rights",
            "tax cuts", "school choice", "energy independence",
            "strong military", "american exceptionalism", "voter id"
        ]
        
        # Loaded language indicators for framing analysis
        self.loaded_language = {
            "negative": [
                "radical", "extreme", "dangerous", "corrupt", "failed",
                "disastrous", "reckless", "incompetent", "dishonest",
                "scandal", "crisis", "mob", "elitist", "puppet"
            ],
            "positive": [
                "hero", "patriot", "freedom", "brave", "historic",
                "landmark", "revolutionary", "unprecedented", "visionary"
            ]
        }
        
        # Source attribution patterns
        self.attribution_patterns = [
            r'according to (?:an? )?(?:anonymous|unnamed|confidential) source',
            r'sources (?:say|claim|allege)',
            r'some (?:say|argue|claim)',
            r'critics (?:say|argue|claim)',
            r'experts (?:warn|predict|believe)'
        ]
        
    def _load_model(self):
        """Load the bias detection model"""
        try:
            self.pipeline = pipeline(
                "text-classification",
                model=self.model_name,
                device=0 if self.device == "cuda" else -1,
                truncation=True,
                max_length=512
            )
            print(f"✓ Bias model loaded: {self.model_name}")
        except Exception as e:
            print(f"✗ Failed to load bias model: {e}")
            print("  Using fallback keyword-based analysis")
            self.pipeline = None
    
    def analyze(self, text: str) -> Dict[str, Any]:
        """
        Analyze text for political/semantic bias
        
        Args:
            text: Article text to analyze
            
        Returns:
            Dictionary with bias direction, score, and details
        """
        # Truncate text
        text = text[:2000] if len(text) > 2000 else text
        
        # Get model prediction if available
        model_result = self._model_analysis(text) if self.pipeline else None
        
        # Get keyword-based analysis
        keyword_result = self._keyword_analysis(text)
        
        # Combine results
        if model_result:
            primary_result = model_result
            primary_result["keyword_analysis"] = keyword_result
        else:
            primary_result = keyword_result
            primary_result["model_available"] = False
            
        # Add sensationalism analysis
        primary_result["sensationalism"] = self._analyze_sensationalism(text)
        
        # Add framing analysis (academic enhancement)
        primary_result["framing_analysis"] = self._analyze_framing(text)
        
        # Add source attribution analysis
        primary_result["attribution_quality"] = self._analyze_attribution(text)
        
        # Calculate composite bias score
        primary_result["composite_bias_score"] = self._calculate_composite_score(primary_result)
        
        return primary_result
    
    def _model_analysis(self, text: str) -> Dict[str, Any]:
        """Use ML model for bias detection"""
        try:
            result = self.pipeline(text)[0]
            
            label = result['label'].upper()
            score = result['score']
            
            # Map labels to bias directions
            if 'BIAS' in label or 'LEFT' in label or 'RIGHT' in label:
                bias_detected = True
                bias_direction = self._determine_direction(text, label)
            else:
                bias_detected = score > 0.5
                bias_direction = "neutral" if not bias_detected else self._determine_direction(text, label)
            
            # Calculate bias intensity (0-100)
            bias_intensity = score * 100 if bias_detected else (1 - score) * 100
            
            return {
                "bias_detected": bias_detected,
                "bias_direction": bias_direction,
                "bias_intensity": round(bias_intensity, 2),
                "confidence": round(score * 100, 2),
                "model_label": label,
                "model_used": self.model_name
            }
            
        except Exception as e:
            return None
    
    def _keyword_analysis(self, text: str) -> Dict[str, Any]:
        """Keyword-based bias analysis"""
        text_lower = text.lower()
        
        left_count = sum(1 for kw in self.left_keywords if kw in text_lower)
        right_count = sum(1 for kw in self.right_keywords if kw in text_lower)
        
        total_keywords = left_count + right_count
        
        if total_keywords == 0:
            direction = "neutral"
            intensity = 0
        elif left_count > right_count:
            direction = "left"
            intensity = min(100, (left_count / max(total_keywords, 1)) * 80)
        elif right_count > left_count:
            direction = "right"
            intensity = min(100, (right_count / max(total_keywords, 1)) * 80)
        else:
            direction = "neutral"
            intensity = 20
            
        return {
            "direction": direction,
            "left_indicators": left_count,
            "right_indicators": right_count,
            "intensity": round(intensity, 2)
        }
    
    def _determine_direction(self, text: str, label: str) -> str:
        """Determine bias direction from text content"""
        keyword_result = self._keyword_analysis(text)
        
        if 'LEFT' in label:
            return "left"
        elif 'RIGHT' in label:
            return "right"
        else:
            return keyword_result['direction']
    
    def _analyze_sensationalism(self, text: str) -> Dict[str, Any]:
        """Analyze text for sensationalism indicators"""
        text_lower = text.lower()
        
        sensational_words = [
            "shocking", "unbelievable", "incredible", "amazing",
            "outrageous", "explosive", "bombshell", "breaking",
            "urgent", "alert", "crisis", "disaster", "catastrophe",
            "terrifying", "horrifying", "stunning"
        ]
        
        # Count indicators
        sensational_count = sum(1 for word in sensational_words if word in text_lower)
        
        # Count exclamation marks
        exclamation_count = text.count('!')
        
        # Check for ALL CAPS words
        caps_pattern = re.findall(r'\b[A-Z]{3,}\b', text)
        caps_count = len(caps_pattern)
        
        # Calculate sensationalism score
        score = min(100, (sensational_count * 15) + (exclamation_count * 10) + (caps_count * 5))
        
        if score >= 60:
            level = "high"
        elif score >= 30:
            level = "medium"
        else:
            level = "low"
            
        return {
            "score": round(score, 2),
            "level": level,
            "sensational_words_found": sensational_count,
            "exclamation_marks": exclamation_count,
            "caps_words": caps_count
        }
    
    def get_bias_spectrum_position(self, analysis_result: Dict) -> float:
        """
        Get position on bias spectrum for visualization
        Returns value from -1 (far left) to +1 (far right), 0 = center
        """
        direction = analysis_result.get('bias_direction', 'neutral')
        intensity = analysis_result.get('bias_intensity', 0) / 100
        
        if direction == 'left':
            return -intensity
        elif direction == 'right':
            return intensity
        else:
            return 0.0
    
    def _analyze_framing(self, text: str) -> Dict[str, Any]:
        """
        Analyze linguistic framing techniques used in the article.
        Detects loaded language, euphemisms, and value-laden terms.
        
        Based on: Entman (1993) Framing Theory - selection and salience
        """
        text_lower = text.lower()
        
        # Count loaded language
        negative_count = sum(1 for word in self.loaded_language["negative"] if word in text_lower)
        positive_count = sum(1 for word in self.loaded_language["positive"] if word in text_lower)
        
        # Determine framing type
        total_loaded = negative_count + positive_count
        if total_loaded == 0:
            framing_type = "neutral"
            framing_score = 0
        elif negative_count > positive_count * 2:
            framing_type = "negative"
            framing_score = min(100, negative_count * 12)
        elif positive_count > negative_count * 2:
            framing_type = "positive"
            framing_score = min(100, positive_count * 12)
        else:
            framing_type = "mixed"
            framing_score = min(100, total_loaded * 8)
        
        # Detect hedging vs assertive language
        hedging_words = ["may", "might", "could", "possibly", "allegedly", "reportedly", "appears"]
        assertive_words = ["clearly", "obviously", "undoubtedly", "certainly", "definitely", "proven"]
        
        hedging_count = sum(1 for word in hedging_words if word in text_lower)
        assertive_count = sum(1 for word in assertive_words if word in text_lower)
        
        if assertive_count > hedging_count:
            certainty_bias = "overconfident"
        elif hedging_count > assertive_count:
            certainty_bias = "appropriately_hedged"
        else:
            certainty_bias = "balanced"
        
        return {
            "framing_type": framing_type,
            "framing_score": round(framing_score, 2),
            "negative_loaded_words": negative_count,
            "positive_loaded_words": positive_count,
            "certainty_bias": certainty_bias,
            "hedging_words_count": hedging_count,
            "assertive_words_count": assertive_count
        }
    
    def _analyze_attribution(self, text: str) -> Dict[str, Any]:
        """
        Analyze source attribution quality.
        Evaluates whether sources are properly cited or vague.
        
        Academic metric for journalistic standards compliance.
        """
        text_lower = text.lower()
        
        # Count vague attribution patterns
        vague_attribution_count = 0
        for pattern in self.attribution_patterns:
            matches = re.findall(pattern, text_lower)
            vague_attribution_count += len(matches)
        
        # Count specific attribution (names, organizations)
        specific_patterns = [
            r'(?:according to|said|stated|confirmed by)\s+(?:[A-Z][a-z]+\s+){1,3}[A-Z][a-z]+',  # Named sources
            r'(?:The|A)\s+(?:report|study|analysis)\s+(?:by|from)\s+[A-Z]',  # Studies/reports
            r'(?:published|released)\s+(?:in|by)\s+[A-Z]'  # Publications
        ]
        
        specific_count = 0
        for pattern in specific_patterns:
            matches = re.findall(pattern, text)
            specific_count += len(matches)
        
        # Calculate attribution quality score (0-100, higher = better)
        total_attributions = vague_attribution_count + specific_count
        if total_attributions == 0:
            quality_score = 50  # Neutral if no attributions found
            assessment = "no_sources_cited"
        elif specific_count >= vague_attribution_count:
            quality_score = min(100, 60 + (specific_count * 10))
            assessment = "well_sourced"
        else:
            quality_score = max(20, 50 - (vague_attribution_count * 10))
            assessment = "poorly_sourced"
        
        return {
            "quality_score": round(quality_score, 2),
            "assessment": assessment,
            "vague_attributions": vague_attribution_count,
            "specific_attributions": specific_count,
            "total_citations": total_attributions
        }
    
    def _calculate_composite_score(self, result: Dict) -> Dict[str, Any]:
        """
        Calculate Composite Bias Score (CBS) using weighted ensemble.
        
        Formula: CBS = α×model_bias + β×framing + γ×sensationalism + δ×(100-attribution)
        where α=0.4, β=0.25, γ=0.2, δ=0.15
        
        Returns normalized score 0-100 where higher = more biased/problematic.
        """
        # Weights for ensemble scoring
        ALPHA = 0.40  # Model bias weight
        BETA = 0.25   # Framing weight
        GAMMA = 0.20  # Sensationalism weight
        DELTA = 0.15  # Attribution quality weight (inverted)
        
        # Extract component scores
        model_bias = result.get("bias_intensity", 50)
        framing_score = result.get("framing_analysis", {}).get("framing_score", 0)
        sensationalism = result.get("sensationalism", {}).get("score", 0)
        attribution_quality = result.get("attribution_quality", {}).get("quality_score", 50)
        
        # Calculate weighted composite
        composite = (
            (ALPHA * model_bias) +
            (BETA * framing_score) +
            (GAMMA * sensationalism) +
            (DELTA * (100 - attribution_quality))  # Invert: low quality = high score
        )
        
        # Determine risk level
        if composite >= 60:
            risk = "high"
            interpretation = "Article shows significant bias indicators across multiple dimensions"
        elif composite >= 35:
            risk = "medium"
            interpretation = "Article shows moderate bias with some concerning patterns"
        else:
            risk = "low"
            interpretation = "Article appears relatively balanced and well-sourced"
        
        return {
            "composite_score": round(composite, 2),
            "risk_level": risk,
            "interpretation": interpretation,
            "weights_used": {
                "model_bias": ALPHA,
                "framing": BETA,
                "sensationalism": GAMMA,
                "attribution": DELTA
            }
        }

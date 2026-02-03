"""
Pydantic Models for Request/Response Validation
"""

from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List, Dict, Any
from enum import Enum


class BiasDirection(str, Enum):
    LEFT = "left"
    CENTER = "neutral"
    RIGHT = "right"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    UNKNOWN = "unknown"


class ManipulationLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


# Request Models
class ArticleTextRequest(BaseModel):
    """Request model for text-based analysis"""
    text: str = Field(..., min_length=50, description="Article text to analyze")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "A new study published in Nature reveals significant findings about climate change impacts on global ecosystems..."
            }
        }


class ArticleURLRequest(BaseModel):
    """Request model for URL-based analysis"""
    url: str = Field(..., description="URL of the article to analyze")
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://www.reuters.com/article/example"
            }
        }


class AnalyzeRequest(BaseModel):
    """Combined request model accepting either text or URL"""
    text: Optional[str] = Field(None, description="Article text to analyze")
    url: Optional[str] = Field(None, description="URL of the article to analyze")
    
    class Config:
        json_schema_extra = {
            "example": {
                "text": "Breaking news article text here...",
                "url": None
            }
        }


# Response Models
class CredibilityResponse(BaseModel):
    """Credibility analysis result"""
    credibility_score: float = Field(..., ge=0, le=100, description="Credibility score 0-100")
    credibility_label: str = Field(..., description="Human-readable credibility label")
    confidence: float = Field(..., ge=0, le=100, description="Model confidence")
    risk_level: RiskLevel = Field(..., description="Risk level assessment")
    model_prediction: str = Field(..., description="Raw model prediction")
    model_used: str = Field(..., description="Model identifier used")


class SensationalismResponse(BaseModel):
    """Sensationalism analysis result"""
    score: float = Field(..., ge=0, le=100)
    level: str
    sensational_words_found: int
    exclamation_marks: int
    caps_words: int


class BiasResponse(BaseModel):
    """Bias analysis result"""
    bias_detected: bool
    bias_direction: str
    bias_intensity: float = Field(..., ge=0, le=100)
    confidence: float
    sensationalism: SensationalismResponse
    model_used: Optional[str] = None


class EmotionItem(BaseModel):
    """Single emotion result"""
    emotion: str
    score: float


class EmotionResponse(BaseModel):
    """Emotion analysis result"""
    all_emotions: Dict[str, float]
    top_emotions: List[EmotionItem]
    dominant_emotion: str
    dominant_score: float
    manipulation_score: float
    manipulation_level: ManipulationLevel
    emotional_intensity: str
    model_used: str


class ExplanationItem(BaseModel):
    """Single explanation item"""
    phrase: str
    impact: Optional[str] = None
    weight: Optional[float] = None
    reason: str


class CredibilityExplanation(BaseModel):
    """Credibility explanation details"""
    influential_words: List[str]
    credibility_boosters: List[ExplanationItem]
    credibility_reducers: List[ExplanationItem]
    highlighted_text: str
    reasoning: List[str]


class BiasExplanation(BaseModel):
    """Bias explanation details"""
    left_indicators: List[Dict[str, Any]]
    right_indicators: List[Dict[str, Any]]
    neutral_indicators: List[Dict[str, Any]]
    reasoning: List[str]


class ExplanationResponse(BaseModel):
    """Full explanation response"""
    credibility_explanation: CredibilityExplanation
    bias_explanation: BiasExplanation
    emotion_explanation: Dict[str, Any]
    summary: str
    recommendations: List[str]


class FullAnalysisResponse(BaseModel):
    """Complete analysis response"""
    title: str
    text_length: int
    extracted_text: Optional[str] = Field(None, description="The extracted article text for fact-checking")
    credibility: CredibilityResponse
    bias: BiasResponse
    emotion: EmotionResponse
    explanation: ExplanationResponse
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Article Title",
                "text_length": 1500,
                "credibility": {
                    "credibility_score": 75.5,
                    "credibility_label": "High Credibility",
                    "confidence": 85.0,
                    "risk_level": "low",
                    "model_prediction": "REAL",
                    "model_used": "roberta-fake-news"
                }
            }
        }


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    models_loaded: bool
    available_endpoints: List[str]


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str
    detail: Optional[str] = None
    status_code: int

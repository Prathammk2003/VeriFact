"""
Analysis Router
REST API endpoints for news analysis
"""

from fastapi import APIRouter, HTTPException, status
from typing import Optional

from models.schemas import (
    AnalyzeRequest,
    ArticleTextRequest,
    ArticleURLRequest,
    FullAnalysisResponse,
    CredibilityResponse,
    BiasResponse,
    EmotionResponse,
    ExplanationResponse,
    ErrorResponse
)
from services.article_extractor import ArticleExtractor
from services.news_analyzer import analyzer_service

router = APIRouter(prefix="/api", tags=["Analysis"])

# Initialize article extractor
article_extractor = ArticleExtractor()


@router.post(
    "/analyze-article",
    response_model=FullAnalysisResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Analyze a news article",
    description="Perform comprehensive analysis including credibility, bias, emotion, and explanations"
)
async def analyze_article(request: AnalyzeRequest):
    """
    Full article analysis endpoint.
    
    Accepts either:
    - `text`: Direct article text
    - `url`: URL to extract and analyze
    
    Returns complete analysis with credibility, bias, emotion, and AI explanations.
    """
    text = request.text
    title = "Direct Text Input"
    
    # Extract from URL if provided
    if request.url:
        if not article_extractor.is_valid_url(request.url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid URL format"
            )
        
        extraction = article_extractor.extract_from_url(request.url)
        
        if not extraction['success']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Failed to extract article: {extraction.get('error', 'Unknown error')}"
            )
        
        text = extraction['text']
        title = extraction['title'] or "Extracted Article"
    
    # Validate text
    if not text or len(text.strip()) < 50:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Text is too short for analysis (minimum 50 characters required)"
        )
    
    try:
        # Perform analysis
        result = analyzer_service.analyze_text(text)
        
        return {
            "title": title,
            "extracted_text": text,  # Include the text for fact-checking
            **result
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}"
        )


@router.post(
    "/credibility-score",
    summary="Get credibility score only",
    description="Quick credibility check for an article"
)
async def get_credibility_score(request: ArticleTextRequest):
    """Get only the credibility analysis for speed"""
    try:
        result = analyzer_service.get_credibility_score(request.text)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/bias-report",
    summary="Get bias analysis only",
    description="Analyze political/semantic bias in an article"
)
async def get_bias_report(request: ArticleTextRequest):
    """Get only the bias analysis"""
    try:
        result = analyzer_service.get_bias_report(request.text)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/emotion-analysis",
    summary="Get emotion analysis only",
    description="Analyze emotional content and manipulation indicators"
)
async def get_emotion_analysis(request: ArticleTextRequest):
    """Get only the emotion analysis"""
    try:
        result = analyzer_service.get_emotion_analysis(request.text)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/explanation",
    summary="Get AI explanations",
    description="Get detailed explanations for why the article was flagged"
)
async def get_explanation(request: ArticleTextRequest):
    """Get explanation for analysis results"""
    try:
        result = analyzer_service.get_explanation(request.text)
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post(
    "/extract-article",
    summary="Extract article from URL",
    description="Extract article content from a URL without analysis"
)
async def extract_article(request: ArticleURLRequest):
    """Extract article content from URL"""
    if not article_extractor.is_valid_url(request.url):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid URL format"
        )
    
    result = article_extractor.extract_from_url(request.url)
    
    if not result['success']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=result.get('error', 'Extraction failed')
        )
    
    return result


@router.get(
    "/models-info",
    summary="Get loaded models information",
    description="Get information about the ML models currently loaded"
)
async def get_models_info():
    """Get information about loaded models"""
    return analyzer_service.get_model_info()

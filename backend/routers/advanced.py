"""
Advanced Features Router
Provides endpoints for fact-checking, LLM reasoning, history, and image analysis
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, List
import sys
import os

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.fact_checker import get_fact_checker
from services.llm_reasoning import get_llm_service
from services.database import get_database_service
from services.image_analysis import get_image_service

router = APIRouter(prefix="/api", tags=["Advanced Features"])


# ============ Request/Response Models ============

class FactCheckRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Article text to fact-check")

class FactCheckResponse(BaseModel):
    claims_found: int
    claims_checked: int
    overall_rating: str
    verified_claims: List[dict]
    false_claims_count: int
    true_claims_count: int

class DeepAnalysisRequest(BaseModel):
    text: str = Field(..., min_length=50, description="Article text for deep analysis")
    credibility_score: float = Field(50, ge=0, le=100)
    bias_direction: str = Field("neutral")
    bias_intensity: float = Field(0, ge=0, le=100)
    emotions: dict = Field(default_factory=dict)
    sensationalism: dict = Field(default_factory=dict)

class DeepAnalysisResponse(BaseModel):
    provider: Optional[str]
    deep_analysis: Optional[str]
    sections: Optional[dict]
    confidence: int
    error: bool = False
    error_message: Optional[str] = None

class HistoryItem(BaseModel):
    id: int
    title: Optional[str]
    url: Optional[str]
    text_preview: str
    credibility_score: float
    bias_direction: str
    created_at: str
    source_domain: Optional[str]

class SourceStats(BaseModel):
    domain: str
    total_analyses: int
    avg_credibility: float
    avg_bias_intensity: float
    predominant_bias: str

class ImageAnalysisRequest(BaseModel):
    image_url: str = Field(..., description="URL of image to analyze")

class ImageAnalysisResponse(BaseModel):
    status: str
    provider: str
    analysis: Optional[str]
    authenticity_score: int
    manipulation_detected: bool
    confidence: int

class WikipediaVerifyRequest(BaseModel):
    claim: str = Field(..., min_length=10, description="Claim to verify against Wikipedia")

class NewsCompareRequest(BaseModel):
    topic: str = Field(..., min_length=5, description="Topic to compare across news sources")
    limit: int = Field(10, ge=1, le=20, description="Number of articles to fetch")

class FullFactCheckRequest(BaseModel):
    text: str = Field(..., min_length=20, description="Text to fact-check")
    topic: Optional[str] = Field(None, description="Optional topic for news comparison")


# ============ Fact-Check Endpoints ============

@router.post("/fact-check", response_model=FactCheckResponse)
async def fact_check_article(request: FactCheckRequest):
    """
    Extract claims from article and verify against fact-check databases
    """
    try:
        fact_checker = get_fact_checker()
        result = fact_checker.verify_article(request.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-claims")
async def extract_claims(request: FactCheckRequest):
    """
    Extract verifiable claims from article text (rule-based)
    """
    try:
        fact_checker = get_fact_checker()
        claims = fact_checker.extract_claims(request.text)
        return {"claims": claims, "count": len(claims)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Real-Time Fact-Checking ============

@router.post("/factcheck/wikipedia")
async def verify_with_wikipedia(request: WikipediaVerifyRequest):
    """
    Verify a claim against Wikipedia articles
    Returns related Wikipedia sources and confidence score
    """
    from services.realtime_factcheck import get_realtime_factchecker
    
    try:
        factchecker = get_realtime_factchecker()
        result = factchecker.wikipedia.verify_claim(request.claim)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/factcheck/entities")
async def verify_entities(request: FactCheckRequest):
    """
    Extract and verify entities using Wikidata (Knowledge Graph)
    Returns verified entities with Wikidata IDs and descriptions
    """
    from services.realtime_factcheck import get_realtime_factchecker
    
    try:
        factchecker = get_realtime_factchecker()
        result = factchecker.wikidata.verify_entities(request.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/factcheck/news-comparison")
async def compare_news_coverage(request: NewsCompareRequest):
    """
    Compare how different news sources cover a topic
    Requires NEWSAPI_KEY in .env file
    """
    from services.realtime_factcheck import get_realtime_factchecker
    
    try:
        factchecker = get_realtime_factchecker()
        result = factchecker.news.compare_coverage(request.topic)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/factcheck/full")
async def full_factcheck(request: FullFactCheckRequest):
    """
    Run comprehensive fact-checking using all available sources:
    - Wikipedia verification
    - Wikidata entity verification
    - NewsAPI source comparison
    """
    from services.realtime_factcheck import get_realtime_factchecker
    
    try:
        factchecker = get_realtime_factchecker()
        result = factchecker.full_verification(request.text, request.topic)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/factcheck/status")
async def factcheck_status():
    """
    Check status of fact-checking services
    """
    from services.realtime_factcheck import get_realtime_factchecker
    
    factchecker = get_realtime_factchecker()
    return {
        "wikipedia": {"available": True, "requires_key": False},
        "wikidata": {"available": True, "requires_key": False},
        "newsapi": {
            "available": factchecker.news.is_available(),
            "requires_key": True,
            "message": "Add NEWSAPI_KEY to .env" if not factchecker.news.is_available() else "Configured"
        }
    }


# ============ LLM-Powered Claim Analysis ============

class ClaimVerifyRequest(BaseModel):
    claim: str = Field(..., min_length=10, description="The claim text to verify")

@router.post("/extract-claims-llm")
async def extract_claims_llm(request: FactCheckRequest):
    """
    Extract verifiable claims using LLM (more intelligent than rule-based)
    Returns structured claims with types, verifiability scores, and suggested sources
    """
    from services.claim_analyzer import get_claim_analyzer
    
    try:
        analyzer = get_claim_analyzer()
        result = analyzer.extract_claims_with_llm(request.text)
        
        if result.get("error"):
            raise HTTPException(
                status_code=503,
                detail=result.get("error_message", "Claim extraction failed")
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/verify-claim")
async def verify_claim(request: ClaimVerifyRequest):
    """
    Verify a specific claim using LLM reasoning
    Returns verdict, confidence, evidence, and recommendations
    """
    from services.claim_analyzer import get_claim_analyzer
    
    try:
        analyzer = get_claim_analyzer()
        result = analyzer.verify_claim(request.claim)
        
        if result.get("error"):
            raise HTTPException(
                status_code=503,
                detail=result.get("error_message", "Claim verification failed")
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/claim-types")
async def get_claim_types():
    """
    Get list of supported claim types and their descriptions
    """
    from services.claim_analyzer import get_claim_analyzer
    
    analyzer = get_claim_analyzer()
    return {
        "claim_types": analyzer.get_claim_types(),
        "description": "Categories used to classify extracted claims"
    }


# ============ LLM Deep Analysis Endpoints ============

class ModelSelectRequest(BaseModel):
    model: str = Field(..., description="Model ID to select (e.g., 'mistral', 'llama3', 'gemma2')")

@router.post("/deep-analysis", response_model=DeepAnalysisResponse)
async def deep_analysis(request: DeepAnalysisRequest):
    """
    Generate comprehensive AI-powered analysis report
    Uses the currently selected Ollama model
    """
    try:
        llm_service = get_llm_service()
        result = llm_service.generate_deep_analysis(
            text=request.text,
            credibility_score=request.credibility_score,
            bias_direction=request.bias_direction,
            bias_intensity=request.bias_intensity,
            emotions=request.emotions,
            sensationalism=request.sensationalism
        )
        
        # Check if Ollama returned an error
        if result.get("error"):
            raise HTTPException(
                status_code=503,
                detail=result.get("error_message", "Ollama is not available")
            )
        
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/llm-models")
async def get_available_models():
    """
    Get list of supported LLM models and their installation status
    """
    llm_service = get_llm_service()
    return llm_service.get_available_models()


@router.post("/llm-models/select")
async def select_model(request: ModelSelectRequest):
    """
    Select the active LLM model for analysis
    Model must be installed in Ollama
    """
    llm_service = get_llm_service()
    result = llm_service.set_model(request.model)
    
    if not result.get("success"):
        raise HTTPException(
            status_code=400,
            detail=result.get("error", "Failed to select model")
        )
    
    return result


@router.get("/llm-models/installed")
async def get_installed_models():
    """
    Get list of models currently installed in Ollama
    """
    llm_service = get_llm_service()
    installed = llm_service.get_installed_models(force_refresh=True)
    return {
        "installed_models": installed,
        "count": len(installed),
        "current_model": llm_service.current_model
    }


@router.get("/llm-provider")
async def get_llm_provider():
    """
    Get information about the current LLM provider (Ollama status)
    """
    llm_service = get_llm_service()
    ollama_available = llm_service._check_ollama()
    return {
        "provider": "ollama" if ollama_available else None,
        "ollama_available": ollama_available,
        "ollama_url": llm_service.ollama_url,
        "current_model": llm_service.current_model,
        "message": "Ollama is running" if ollama_available else "Ollama is not running. Start Ollama with 'ollama serve'"
    }


# ============ History & Database Endpoints ============

@router.get("/history")
async def get_history(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0)
):
    """
    Get analysis history
    """
    try:
        db = get_database_service()
        history = db.get_history(limit=limit, offset=offset)
        return {"history": history, "count": len(history)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{analysis_id}")
async def get_analysis_detail(analysis_id: int):
    """
    Get full details of a specific analysis
    """
    try:
        db = get_database_service()
        result = db.get_analysis_by_id(analysis_id)
        if not result:
            raise HTTPException(status_code=404, detail="Analysis not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/search")
async def search_history(
    q: str = Query(..., min_length=2),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Search analysis history
    """
    try:
        db = get_database_service()
        results = db.search_history(q, limit=limit)
        return {"results": results, "count": len(results)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources", response_model=List[SourceStats])
async def get_source_leaderboard(limit: int = Query(20, ge=1, le=100)):
    """
    Get source credibility leaderboard
    """
    try:
        db = get_database_service()
        sources = db.get_source_stats(limit=limit)
        return sources
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/{domain}")
async def get_source_detail(domain: str):
    """
    Get detailed statistics for a specific news source
    """
    try:
        db = get_database_service()
        result = db.get_source_detail(domain)
        if not result:
            raise HTTPException(status_code=404, detail="Source not found")
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/{domain}/trend")
async def get_source_trend(
    domain: str,
    days: int = Query(30, ge=7, le=365)
):
    """
    Get credibility trend for a specific source over time
    """
    from services.source_analyzer import get_source_analyzer
    
    try:
        analyzer = get_source_analyzer()
        return analyzer.get_source_trend(domain, days=days)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/{domain}/anomalies")
async def get_source_anomalies(domain: str):
    """
    Detect unusual patterns in a source's credibility
    """
    from services.source_analyzer import get_source_analyzer
    
    try:
        analyzer = get_source_analyzer()
        return analyzer.detect_anomalies(domain)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


class SourceCompareRequest(BaseModel):
    domains: List[str] = Field(..., min_length=2, max_length=10, description="List of domains to compare")

@router.post("/sources/compare")
async def compare_sources(request: SourceCompareRequest):
    """
    Compare multiple news sources side by side
    Returns reliability scores and rankings
    """
    from services.source_analyzer import get_source_analyzer
    
    try:
        analyzer = get_source_analyzer()
        return analyzer.compare_sources(request.domains)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sources/leaderboard")
async def get_source_leaderboard_advanced(
    sort_by: str = Query("reliability", regex="^(reliability|credibility|recent|analyzed)$"),
    limit: int = Query(20, ge=1, le=100)
):
    """
    Get source leaderboard with advanced sorting options
    Sort by: reliability, credibility, recent, or analyzed count
    """
    from services.source_analyzer import get_source_analyzer
    
    try:
        analyzer = get_source_analyzer()
        return analyzer.get_leaderboard(sort_by=sort_by, limit=limit)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats")
async def get_stats_summary():
    """
    Get overall statistics summary
    """
    try:
        db = get_database_service()
        return db.get_stats_summary()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============ Image Analysis Endpoints ============

@router.post("/analyze-image", response_model=ImageAnalysisResponse)
async def analyze_image(request: ImageAnalysisRequest):
    """
    Analyze an image for manipulation and bias
    """
    try:
        image_service = get_image_service()
        result = image_service.analyze_image_url(request.image_url)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/extract-images")
async def extract_images_from_html(html: str = ""):
    """
    Extract image URLs from HTML content
    """
    try:
        image_service = get_image_service()
        images = image_service.extract_images_from_article(html)
        return {"images": images, "count": len(images)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

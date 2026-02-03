"""
FastAPI Main Application
News Credibility & Bias Analyzer API
"""

from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from routers import analysis_router
from routers.advanced import router as advanced_router
from models.schemas import HealthResponse


# Lifespan context manager for startup/shutdown
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    print("\n" + "="*60)
    print("🚀 News Credibility Analyzer API Starting...")
    print("="*60 + "\n")
    
    # Pre-load models (this will be lazy-loaded on first request if not done here)
    from services.news_analyzer import analyzer_service
    if not analyzer_service.is_ready():
        print("Initializing models...")
    
    yield
    
    # Shutdown
    print("\n" + "="*60)
    print("👋 News Credibility Analyzer API Shutting Down...")
    print("="*60 + "\n")


# Create FastAPI app
app = FastAPI(
    title="News Credibility & Bias Analyzer API",
    description="""
## Explainable AI News Analysis API

Analyze news articles for:
- **Credibility** - Detect fake news and unreliable sources
- **Political Bias** - Identify left/center/right leaning
- **Emotional Manipulation** - Detect fear, anger, and sensationalism
- **Explanations** - Understand WHY the article was flagged

### Features
- URL-based article extraction
- Multiple analysis endpoints
- Explainable AI with highlighted text
- Recommendations for readers

### Tech Stack
- FastAPI + Uvicorn
- HuggingFace Transformers (RoBERTa, DistilBERT)
- SHAP/LIME for explainability
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(analysis_router)
app.include_router(advanced_router)


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "message": "News Credibility & Bias Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    from services.news_analyzer import analyzer_service
    
    return {
        "status": "healthy",
        "version": "1.0.0",
        "models_loaded": analyzer_service.is_ready(),
        "available_endpoints": [
            "POST /api/analyze-article",
            "POST /api/credibility-score",
            "POST /api/bias-report",
            "POST /api/emotion-analysis",
            "POST /api/explanation",
            "POST /api/extract-article",
            "GET /api/models-info",
            "POST /api/fact-check",
            "POST /api/deep-analysis",
            "GET /api/history",
            "GET /api/sources",
            "POST /api/analyze-image"
        ]
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )

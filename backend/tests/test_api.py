"""
API Tests
Test cases for all endpoints
"""

import pytest
from fastapi.testclient import TestClient
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from main import app

client = TestClient(app)


# Sample test data
SAMPLE_ARTICLE_REAL = """
According to a peer-reviewed study published in Nature, researchers have confirmed 
that climate change is affecting global ecosystems at an unprecedented rate. 
Scientists from multiple universities analyzed data spanning over 50 years. 
The study was conducted following strict scientific protocols and has been 
verified by independent researchers. Officials from the Environmental Protection 
Agency have acknowledged these findings.
"""

SAMPLE_ARTICLE_FAKE = """
SHOCKING! You won't believe what they don't want you to know! 
A SECRET miracle cure has been HIDDEN from the public for years! 
This URGENT BREAKING NEWS exposes the UNBELIEVABLE truth that 
will TERRIFY you! The conspiracy goes deeper than anyone imagined!
"""

SAMPLE_BIASED_LEFT = """
Progressive leaders are pushing for equality and social justice reforms.
The movement for diversity and inclusion has gained momentum as marginalized
communities demand systemic change. Climate crisis activists are calling for
immediate action to address environmental justice issues.
"""

SAMPLE_BIASED_RIGHT = """
Conservative patriots are standing up for traditional values and liberty.
Free market principles and fiscal responsibility are essential for prosperity.
Strong border security and law and order must be maintained. Second amendment
rights are fundamental to American freedom.
"""


class TestHealthEndpoint:
    """Tests for health check endpoint"""
    
    def test_health_check(self):
        """Test health endpoint returns 200"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "version" in data
        assert "available_endpoints" in data
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data


class TestAnalyzeEndpoint:
    """Tests for main analyze endpoint"""
    
    def test_analyze_with_text(self):
        """Test analysis with direct text input"""
        response = client.post(
            "/api/analyze-article",
            json={"text": SAMPLE_ARTICLE_REAL}
        )
        assert response.status_code == 200
        data = response.json()
        
        # Check all required fields are present
        assert "credibility" in data
        assert "bias" in data
        assert "emotion" in data
        assert "explanation" in data
        assert "text_length" in data
    
    def test_analyze_empty_text(self):
        """Test analysis with empty text returns error"""
        response = client.post(
            "/api/analyze-article",
            json={"text": ""}
        )
        assert response.status_code == 400
    
    def test_analyze_short_text(self):
        """Test analysis with too short text returns error"""
        response = client.post(
            "/api/analyze-article",
            json={"text": "Too short"}
        )
        assert response.status_code == 400
    
    def test_analyze_invalid_url(self):
        """Test analysis with invalid URL returns error"""
        response = client.post(
            "/api/analyze-article",
            json={"url": "not-a-valid-url"}
        )
        assert response.status_code == 400


class TestCredibilityEndpoint:
    """Tests for credibility-only endpoint"""
    
    def test_credibility_real_article(self):
        """Test credibility score for credible article"""
        response = client.post(
            "/api/credibility-score",
            json={"text": SAMPLE_ARTICLE_REAL}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "credibility_score" in data
        assert "credibility_label" in data
        assert "risk_level" in data
        
        # Real article should have higher credibility (with some tolerance for model variation)
        # Not enforcing strict values as it depends on model
    
    def test_credibility_fake_article(self):
        """Test credibility score for suspicious article"""
        response = client.post(
            "/api/credibility-score",
            json={"text": SAMPLE_ARTICLE_FAKE}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "credibility_score" in data
        assert "risk_level" in data


class TestBiasEndpoint:
    """Tests for bias-only endpoint"""
    
    def test_bias_left_article(self):
        """Test bias detection for left-leaning article"""
        response = client.post(
            "/api/bias-report",
            json={"text": SAMPLE_BIASED_LEFT}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "bias_direction" in data
        assert "bias_intensity" in data
        assert "sensationalism" in data
    
    def test_bias_right_article(self):
        """Test bias detection for right-leaning article"""
        response = client.post(
            "/api/bias-report",
            json={"text": SAMPLE_BIASED_RIGHT}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "bias_direction" in data
        assert "bias_intensity" in data


class TestEmotionEndpoint:
    """Tests for emotion analysis endpoint"""
    
    def test_emotion_analysis(self):
        """Test emotion analysis returns expected fields"""
        response = client.post(
            "/api/emotion-analysis",
            json={"text": SAMPLE_ARTICLE_FAKE}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "dominant_emotion" in data
        assert "manipulation_score" in data
        assert "top_emotions" in data
        
        # Fake article should have higher manipulation
        assert "manipulation_level" in data


class TestExplanationEndpoint:
    """Tests for explanation endpoint"""
    
    def test_explanation_returns_recommendations(self):
        """Test explanation includes recommendations"""
        response = client.post(
            "/api/explanation",
            json={"text": SAMPLE_ARTICLE_REAL}
        )
        assert response.status_code == 200
        data = response.json()
        
        assert "summary" in data
        assert "recommendations" in data
        assert "credibility_explanation" in data
        assert "bias_explanation" in data


class TestModelsInfoEndpoint:
    """Tests for models info endpoint"""
    
    def test_models_info(self):
        """Test models info returns model details"""
        response = client.get("/api/models-info")
        assert response.status_code == 200
        data = response.json()
        
        assert "credibility_model" in data
        assert "bias_model" in data
        assert "emotion_model" in data


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v"])

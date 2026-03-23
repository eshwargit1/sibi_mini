"""
Test suite for FND Backend API
Run with: pytest test_main.py
"""
import pytest
from fastapi.testclient import TestClient
from main import app
import io
from PIL import Image

client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "FND" in response.json()["message"]


def test_health_check():
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_text_only():
    """Test analyze endpoint with text only"""
    response = client.post(
        "/api/analyze",
        data={"text": "This is a breaking news article that reports on recent events. According to experts, the data shows significant findings."}
    )
    assert response.status_code == 200
    data = response.json()
    assert "verdict" in data
    assert "confidence" in data
    assert "textScore" in data
    assert data["verdict"] in ["real", "fake"]


def test_analyze_with_fake_indicators():
    """Test text analysis with fake news indicators"""
    response = client.post(
        "/api/analyze",
        data={"text": "SHOCKING!!! You won't believe this incredible miracle! Doctors hate this one weird trick!!!"}
    )
    assert response.status_code == 200
    data = response.json()
    # Should likely detect as fake due to indicators
    assert "verdict" in data


def test_analyze_text_too_short():
    """Test with text that's too short"""
    response = client.post(
        "/api/analyze",
        data={"text": "Short"}
    )
    assert response.status_code == 400


def test_analyze_with_image():
    """Test analyze endpoint with text and image"""
    # Create a simple test image
    img = Image.new('RGB', (300, 300), color='red')
    img_bytes = io.BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    response = client.post(
        "/api/analyze",
        data={"text": "This is a news article with an accompanying image. According to sources, this report is verified."},
        files={"image": ("test.png", img_bytes, "image/png")}
    )
    assert response.status_code == 200
    data = response.json()
    assert "verdict" in data
    assert "imageScore" in data
    assert data["imageScore"] > 0


def test_model_info():
    """Test model info endpoint"""
    response = client.get("/api/model-info")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "text" in data["models"]
    assert "image" in data["models"]
    assert data["models"]["text"]["name"] == "BERT"


def test_batch_analyze():
    """Test batch analysis endpoint"""
    texts = [
        "First news article about current events.",
        "Second article with reported facts.",
        "Third article from reliable sources."
    ]
    response = client.post("/api/batch-analyze", json=texts)
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert len(data["results"]) == 3


def test_text_score_function():
    """Test text scoring with known patterns"""
    from main import analyze_text_bert
    
    # Test with real news indicators
    real_text = "According to a recent study published by researchers, the data shows that experts confirmed the findings."
    real_score = analyze_text_bert(real_text)
    
    # Test with fake news indicators
    fake_text = "SHOCKING!!! Unbelievable miracle cure!!! Doctors don't want you to know this one weird trick!!!"
    fake_score = analyze_text_bert(fake_text)
    
    # Real news should score higher than fake news
    assert real_score > fake_score


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

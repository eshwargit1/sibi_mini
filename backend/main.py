from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uvicorn
import os
from io import BytesIO
from PIL import Image
from resnet_service import ResNetNewsImageAnalyzer

# Simple FastAPI app for Fake News Detection
app = FastAPI(title="FND API", version="1.0.0")

RESNET_WEIGHTS_PATH = os.getenv("RESNET_WEIGHTS_PATH", "./models/resnet_fake_news.pth")
resnet_analyzer = ResNetNewsImageAnalyzer(RESNET_WEIGHTS_PATH)
resnet_analyzer.load()

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class AnalysisRequest(BaseModel):
    text: Optional[str] = None
    url: Optional[str] = None

# Response model
class AnalysisResult(BaseModel):
    verdict: str  # "real" or "fake"
    confidence: float
    score: float
    details: Optional[dict] = None


@app.get("/")
async def root():
    return {"message": "FND API", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/api/analyze", response_model=AnalysisResult)
async def analyze_news(request: AnalysisRequest):
    """Analyze news for fake news detection"""
    if not request.text and not request.url:
        raise HTTPException(status_code=400, detail="Provide text or url")
    
    # Get text
    if request.url:
        try:
            text = fetch_url(request.url)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
    else:
        text = request.text
    
    if len(text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text too short")
    
    # Analyze
    score = analyze_text(text)
    verdict = "fake" if score < 50 else "real"
    confidence = abs(score - 50) * 2
    
    return AnalysisResult(
        verdict=verdict,
        confidence=round(confidence, 1),
        score=round(score, 1),
        details={"length": len(text), "source": "url" if request.url else "text"}
    )


@app.post("/api/analyze-image", response_model=AnalysisResult)
async def analyze_image(file: UploadFile = File(...)):
    """Analyze uploaded image and predict fake/real likelihood."""
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file")

    image_bytes = await file.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")

    score, image_details = analyze_image_bytes(image_bytes)
    verdict = "fake" if score < 50 else "real"
    confidence = abs(score - 50) * 2

    return AnalysisResult(
        verdict=verdict,
        confidence=round(confidence, 1),
        score=round(score, 1),
        details={
            "source": "image",
            "filename": file.filename,
            "model": "ResNet50" if image_details.get("inference_mode") == "resnet50" else "Heuristic Fallback",
            "image_details": image_details,
        },
    )


@app.post("/api/analyze-multimodal", response_model=AnalysisResult)
async def analyze_multimodal(text: str = Form(...), image: UploadFile = File(...)):
    """Analyze text and image together and return combined verdict."""
    if len(text.strip()) < 10:
        raise HTTPException(status_code=400, detail="Text too short")

    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Please upload a valid image file")

    image_bytes = await image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Uploaded image is empty")

    text_score = analyze_text(text)
    image_score, image_details = analyze_image_bytes(image_bytes)

    combined_score = (text_score * 0.55) + (image_score * 0.45)
    combined_verdict = "fake" if combined_score < 50 else "real"
    confidence = abs(combined_score - 50) * 2

    return AnalysisResult(
        verdict=combined_verdict,
        confidence=round(confidence, 1),
        score=round(combined_score, 1),
        details={
            "source": "text+image",
            "text_score": round(text_score, 1),
            "image_score": round(image_score, 1),
            "text_verdict": "fake" if text_score < 50 else "real",
            "image_verdict": "fake" if image_score < 50 else "real",
            "image_model": "ResNet50" if image_details.get("inference_mode") == "resnet50" else "Heuristic Fallback",
            "image_details": image_details,
        },
    )


@app.get("/api/model-info")
async def model_info():
    return {
        "text_model": {"name": "Heuristic Text Analyzer", "accuracy": "N/A"},
        "image_model": {
            "name": "ResNet50",
            "status": resnet_analyzer.status(),
        },
    }


@app.post("/api/reload-image-model")
async def reload_image_model():
    """Reload ResNet image model from configured weights path."""
    loaded = resnet_analyzer.load()
    return {
        "reloaded": loaded,
        "status": resnet_analyzer.status(),
    }

@app.get("/api/sibi")
async def sibi_info():
    return {"message": "SIBI - Social Impact and Bias Index", "score": 75.0}


def analyze_text(text: str) -> float:
    """Analyze text for fake news"""
    score = 50.0
    text_lower = text.lower()
    
    # Check for fake news indicators
    fake_words = ['shocking', 'unbelievable', 'miracle', 'click here']
    real_words = ['according to', 'reported', 'study', 'experts']
    
    for word in fake_words:
        if word in text_lower:
            score -= 10
    
    for word in real_words:
        if word in text_lower:
            score += 10
    
    if len(text) < 50:
        score -= 10
    
    if '!!!' in text:
        score -= 15
    
    return max(0, min(100, score))


def analyze_image_bytes(image_bytes: bytes) -> tuple[float, dict]:
    """Analyze image using ResNet if available, otherwise use heuristic fallback."""
    try:
        prediction = resnet_analyzer.predict(image_bytes)
        details = prediction["details"]
        details["inference_mode"] = "resnet50"
        return float(prediction["score"]), details
    except RuntimeError:
        return analyze_image_heuristic(image_bytes)


def analyze_image_heuristic(image_bytes: bytes) -> tuple[float, dict]:
    """Fallback image scoring based on visual characteristics."""
    try:
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Invalid image data") from exc

    width, height = image.size
    sampled = image.resize((160, 160))
    pixels = list(sampled.getdata())

    luminance_values = [0.299 * r + 0.587 * g + 0.114 * b for r, g, b in pixels]
    mean_luma = sum(luminance_values) / len(luminance_values)
    variance = sum((value - mean_luma) ** 2 for value in luminance_values) / len(luminance_values)
    contrast = variance ** 0.5

    score = 50.0
    if width < 128 or height < 128:
        score -= 12
    if width / max(height, 1) > 2.5 or height / max(width, 1) > 2.5:
        score -= 8
    if contrast < 22:
        score -= 12
    elif contrast > 70:
        score += 6
    if 85 <= mean_luma <= 195:
        score += 5
    else:
        score -= 5

    score = max(0, min(100, score))

    return score, {
        "width": width,
        "height": height,
        "brightness": round(mean_luma, 1),
        "contrast": round(contrast, 1),
        "inference_mode": "heuristic-fallback",
    }


def fetch_url(url: str) -> str:
    """Fetch content from URL (simulated)"""
    if not url.startswith(('http://', 'https://')):
        raise ValueError("Invalid URL")
    
    if "fake" in url.lower():
        return "SHOCKING!!! Unbelievable news!!!"
    return "According to experts, the research confirms credible findings."


if __name__ == "__main__":
    print("=" * 50)
    print("FND API - http://localhost:8000")
    print("Docs - http://localhost:8000/docs")
    print("=" * 50)
    uvicorn.run(app, host="localhost", port=8000)
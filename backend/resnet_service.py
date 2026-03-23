from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Dict, Optional

from PIL import Image

try:
    import torch
    import torch.nn as nn
    from torchvision import models
except Exception:
    torch = None
    nn = None
    models = None


class ResNetNewsImageAnalyzer:
    def __init__(self, model_path: str) -> None:
        self.model_path = Path(model_path)
        self.device = "cpu"
        self.model = None
        self.class_to_idx: Dict[str, int] = {"fake": 0, "real": 1}
        self.idx_to_class: Dict[int, str] = {0: "fake", 1: "real"}
        self.loaded = False
        self.load_error: Optional[str] = None
        self._attempted_load = False
        self._weights = None
        self._transform = None

        if torch is not None:
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self._weights = models.ResNet50_Weights.DEFAULT
            self._transform = self._weights.transforms()

    def _build_model(self, num_classes: int):
        model = models.resnet50(weights=self._weights)
        in_features = model.fc.in_features
        model.fc = nn.Linear(in_features, num_classes)
        return model

    def load(self) -> bool:
        self._attempted_load = True

        if torch is None or models is None:
            self.loaded = False
            self.load_error = "torch/torchvision is not installed"
            return False

        if not self.model_path.exists():
            self.loaded = False
            self.load_error = f"weights not found at {self.model_path}"
            return False

        checkpoint = torch.load(self.model_path, map_location=self.device)

        if isinstance(checkpoint, dict) and "state_dict" in checkpoint:
            state_dict = checkpoint["state_dict"]
            class_to_idx = checkpoint.get("class_to_idx", {"fake": 0, "real": 1})
        else:
            state_dict = checkpoint
            class_to_idx = {"fake": 0, "real": 1}

        self.class_to_idx = {str(k): int(v) for k, v in class_to_idx.items()}
        self.idx_to_class = {int(v): str(k) for k, v in self.class_to_idx.items()}

        model = self._build_model(num_classes=max(2, len(self.class_to_idx)))
        model.load_state_dict(state_dict)
        model.to(self.device)
        model.eval()

        self.model = model
        self.loaded = True
        self.load_error = None
        return True

    def _ensure_loaded(self) -> bool:
        if self.loaded:
            return True

        # Retry load when weights appear later (for example after training).
        if self.model_path.exists():
            return self.load()

        if self._attempted_load:
            return False
        return self.load()

    def predict(self, image_bytes: bytes) -> Dict[str, object]:
        if not self._ensure_loaded():
            raise RuntimeError(self.load_error or "resnet model is not available")

        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        width, height = image.size

        tensor = self._transform(image).unsqueeze(0).to(self.device)

        with torch.no_grad():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1)[0].cpu()

        fake_idx = self.class_to_idx.get("fake", 0)
        real_idx = self.class_to_idx.get("real", 1)

        fake_prob = float(probs[fake_idx].item()) if fake_idx < len(probs) else 0.5
        real_prob = float(probs[real_idx].item()) if real_idx < len(probs) else (1.0 - fake_prob)

        score = max(0.0, min(100.0, real_prob * 100.0))
        confidence = min(100.0, abs(score - 50.0) * 2.0)
        verdict = "real" if score >= 50.0 else "fake"

        pred_idx = int(torch.argmax(probs).item())
        pred_class = self.idx_to_class.get(pred_idx, str(pred_idx))

        return {
            "score": score,
            "confidence": confidence,
            "verdict": verdict,
            "details": {
                "width": width,
                "height": height,
                "predicted_class": pred_class,
                "fake_probability": round(fake_prob, 4),
                "real_probability": round(real_prob, 4),
                "model": "ResNet50",
                "weights_path": str(self.model_path),
            },
        }

    def status(self) -> Dict[str, object]:
        return {
            "loaded": self.loaded,
            "load_error": self.load_error,
            "weights_path": str(self.model_path),
            "device": self.device,
            "attempted_load": self._attempted_load,
        }

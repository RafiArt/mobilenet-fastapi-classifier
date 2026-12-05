"""Pretrained image classifier wrapper (MobileNetV3-Large, ImageNet-1k)."""
from __future__ import annotations

import io
from typing import List, Tuple

import torch
from PIL import Image
from torchvision import models
from torchvision.models import MobileNet_V3_Large_Weights


class ImageClassifier:
    def __init__(self) -> None:
        self.weights = MobileNet_V3_Large_Weights.IMAGENET1K_V2
        self.model = models.mobilenet_v3_large(weights=self.weights)
        self.model.eval()
        self.preprocess = self.weights.transforms()
        self.categories: List[str] = self.weights.meta["categories"]
        self.device = torch.device("cpu")
        self.model.to(self.device)

    @torch.inference_mode()
    def predict(self, image_bytes: bytes, top_k: int = 3) -> List[Tuple[str, float]]:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        batch = self.preprocess(image).unsqueeze(0).to(self.device)
        logits = self.model(batch)
        probs = torch.nn.functional.softmax(logits[0], dim=0)
        k = min(top_k, probs.shape[0])
        values, indices = torch.topk(probs, k)
        return [
            (self.categories[int(idx)], float(val))
            for val, idx in zip(values, indices)
        ]


_classifier: ImageClassifier | None = None


def get_classifier() -> ImageClassifier:
    global _classifier
    if _classifier is None:
        _classifier = ImageClassifier()
    return _classifier

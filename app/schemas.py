from typing import List

from pydantic import BaseModel, Field


class Prediction(BaseModel):
    label: str = Field(..., description="Nama kelas ImageNet")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Probabilitas softmax")


class PredictResponse(BaseModel):
    filename: str
    top_prediction: Prediction
    predictions: List[Prediction]


class HealthResponse(BaseModel):
    status: str
    model: str
    device: str

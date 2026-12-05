"""FastAPI entrypoint untuk layanan klasifikasi gambar."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, File, HTTPException, UploadFile, status
from PIL import UnidentifiedImageError

from app.model import get_classifier
from app.schemas import HealthResponse, PredictResponse, Prediction

logger = logging.getLogger("uvicorn.error")

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Memuat model pretrained MobileNetV3-Large ...")
    get_classifier()
    logger.info("Model siap melayani permintaan.")
    yield


app = FastAPI(
    title="Image Classification API",
    description="Layanan klasifikasi gambar berbasis MobileNetV3 pretrained (ImageNet-1k).",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", include_in_schema=False)
def root():
    return {
        "name": "Image Classification API",
        "docs": "/docs",
        "health": "/health",
        "predict": "POST /predict (multipart/form-data, field: file)",
    }


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    clf = get_classifier()
    return HealthResponse(
        status="ok",
        model="mobilenet_v3_large (IMAGENET1K_V2)",
        device=str(clf.device),
    )


@app.post("/predict", response_model=PredictResponse, tags=["inference"])
async def predict(file: UploadFile = File(..., description="Berkas gambar JPG/PNG")) -> PredictResponse:
    if file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Tipe konten tidak didukung: {file.content_type}. "
                   f"Gunakan salah satu dari {sorted(ALLOWED_CONTENT_TYPES)}.",
        )

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Berkas kosong.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail=f"Ukuran berkas melebihi batas {MAX_UPLOAD_BYTES // (1024 * 1024)} MB.",
        )

    try:
        results = get_classifier().predict(data, top_k=3)
    except UnidentifiedImageError:
        raise HTTPException(status_code=400, detail="Berkas bukan gambar yang valid.")
    except Exception as exc:
        logger.exception("Inferensi gagal")
        raise HTTPException(status_code=500, detail=f"Inferensi gagal: {exc}")

    preds = [Prediction(label=label, confidence=round(conf, 6)) for label, conf in results]
    return PredictResponse(
        filename=file.filename or "upload",
        top_prediction=preds[0],
        predictions=preds,
    )

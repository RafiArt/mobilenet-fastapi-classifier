# syntax=docker/dockerfile:1.6
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TORCH_HOME=/app/.torch

WORKDIR /app

# Dependensi sistem minimal untuk Pillow (JPEG/PNG) & kesehatan runtime.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libjpeg62-turbo zlib1g curl \
    && rm -rf /var/lib/apt/lists/*

# Install dependensi Python lebih dulu agar layer-nya tercache.
COPY requirements.txt .
RUN pip install --index-url https://download.pytorch.org/whl/cpu \
        torch==2.4.1 torchvision==0.19.1 \
    && pip install -r requirements.txt

# Salin kode aplikasi.
COPY app ./app

# Pre-download bobot MobileNetV3 saat build agar container tidak perlu akses internet saat runtime.
RUN python -c "from torchvision.models import mobilenet_v3_large, MobileNet_V3_Large_Weights; \
mobilenet_v3_large(weights=MobileNet_V3_Large_Weights.IMAGENET1K_V2)"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD curl -fsS http://localhost:8000/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

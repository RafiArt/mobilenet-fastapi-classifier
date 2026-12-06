# Image Classification API — UAS Teknologi Perangkat Lunak

Layanan REST untuk klasifikasi gambar memakai model **pretrained**
MobileNetV3-Large (ImageNet-1k) dari `torchvision`. Tidak ada training. Semua
inferensi dilakukan di CPU.

- Framework: **FastAPI** + Uvicorn
- Model: **MobileNetV3-Large** (`IMAGENET1K_V2`)
- Container: **Docker** (satu Dockerfile)
- ADR: lihat [docs/ADR-001-fastapi.md](docs/ADR-001-fastapi.md) dan
  [docs/ADR-002-mobilenet.md](docs/ADR-002-mobilenet.md)

## Anggota Tim (Kelompok 3)

| Nama                             | NIM         |
| -------------------------------- | ----------- |
| Trio Achmad Faradilah Hadi       | 26051905005 |
| Muhammad Ainurrofiq Anwar Buhang | 26051905007 |
| Gregorius Aldi Bagaskoro         | 26051905017 |
| Alina Rusyda Hariadi             | 26051905023 |

Program Studi S2 Informatika, Fakultas Teknik, Universitas Negeri Surabaya.

---

## Ringkasan Keputusan Teknologi (ADR)

| Dokumen | Keputusan | Alternatif yang ditolak |
| ------- | --------- | ----------------------- |
| [ADR-001](docs/ADR-001-fastapi.md) | **FastAPI** + Uvicorn | Flask, Django REST Framework, Flask + Gunicorn + marshmallow |
| [ADR-002](docs/ADR-002-mobilenet.md) | **MobileNetV3-Large** (`IMAGENET1K_V2`) | ResNet50, ResNet18, EfficientNet-B0, ViT-B/16 |

Alasan lengkap ada di masing-masing dokumen ADR.

---

## Struktur Proyek

```
mobilenet-fastapi-classifier/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI app: /health, /predict
│   ├── model.py       # Wrapper MobileNetV3 + preprocessing
│   └── schemas.py     # Pydantic response models
├── docs/
│   ├── ADR-001-fastapi.md
│   └── ADR-002-mobilenet.md
├── samples/           # Gambar contoh untuk uji /predict
│   ├── kucing.jpeg
│   ├── bola-lama.jpeg
│   └── test_image.jpg
├── Dockerfile
├── requirements.txt
├── .dockerignore
├── .gitignore
└── README.md
```

---

## Endpoint

| Method | Path       | Deskripsi                                                                                      |
| ------ | ---------- | ---------------------------------------------------------------------------------------------- |
| GET    | `/`        | Info singkat & tautan                                                                          |
| GET    | `/health`  | Status layanan + info model                                                                    |
| POST   | `/predict` | Upload gambar (`multipart/form-data`, field `file`). Mengembalikan label + confidence (top-3). |
| GET    | `/docs`    | Swagger UI interaktif                                                                          |

Contoh respons `POST /predict`:

```json
{
  "filename": "kucing.jpeg",
  "top_prediction": { "label": "Egyptian cat", "confidence": 0.4123 },
  "predictions": [
    { "label": "Egyptian cat", "confidence": 0.4123 },
    { "label": "tabby", "confidence": 0.2871 },
    { "label": "tiger cat", "confidence": 0.1544 }
  ]
}
```

Angka confidence di atas hanya contoh; nilai sebenarnya bergantung pada gambar.

Batasan:

- Tipe MIME: `image/jpeg`, `image/png`, `image/webp`, `image/bmp`
- Ukuran berkas maks. 5 MB

---

## Cara Menjalankan — dari Nol sampai Endpoint Bisa Dipakai

### A. Jalankan dengan Docker (disarankan untuk pengumpulan)

**Prasyarat:** Docker Desktop (Windows/macOS) atau Docker Engine (Linux)
sudah terpasang. Cek dengan `docker --version`.

1. **Clone repo lalu masuk direktori**

   ```bash
   git clone https://github.com/RafiArt/mobilenet-fastapi-classifier.git
   cd mobilenet-fastapi-classifier
   ```

2. **Build image**

   ```bash
   docker build -t uas-image-classifier:1.0 .
   ```

   Build men-download bobot MobileNetV3 agar container tidak perlu akses
   internet saat runtime. Build pertama memakan waktu ±5–10 menit (terutama
   karena wheel PyTorch CPU).

3. **Jalankan container**

   ```bash
   docker run --rm -p 8000:8000 --name uas-api uas-image-classifier:1.0
   ```

   Tunggu hingga log menampilkan:

   ```
   INFO:     Application startup complete.
   INFO:     Uvicorn running on http://0.0.0.0:8000
   ```

4. **Uji endpoint**
   - Buka `http://localhost:8000/docs` untuk Swagger UI, lalu klik
     `POST /predict` → `Try it out` → unggah gambar → `Execute`.
   - Atau pakai `curl` (jalankan dari folder repo, gambar contoh ada di `samples/`):

     ```bash
     curl -s http://localhost:8000/health
     curl -s -X POST "http://localhost:8000/predict" \
          -H "accept: application/json" \
          -F "file=@samples/kucing.jpeg;type=image/jpeg"
     ```

5. **Menghentikan layanan**

   Tekan `Ctrl+C` di terminal, atau:

   ```bash
   docker stop uas-api
   ```

### B. Jalankan tanpa Docker (opsional, untuk pengembangan)

**Prasyarat:** Python 3.11 terpasang.

```bash
# 1. Buat virtual environment
python -m venv .venv

# 2. Aktifkan
# Windows (Git Bash):
source .venv/Scripts/activate
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Linux / macOS:         source .venv/bin/activate

# 3. Install dependensi
pip install --upgrade pip
pip install --index-url https://download.pytorch.org/whl/cpu torch==2.4.1 torchvision==0.19.1
pip install -r requirements.txt

# 4. Jalankan server (auto-reload)
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Buka `http://localhost:8000/docs`.

---

## Verifikasi Cepat

Pastikan layanan sudah berjalan (langkah A.3 atau B.4), lalu dari folder repo:

```bash
# 1. Health check
curl http://localhost:8000/health
# → {"status":"ok","model":"mobilenet_v3_large (IMAGENET1K_V2)","device":"cpu"}

# 2. Prediksi dengan gambar contoh
curl -X POST http://localhost:8000/predict -F "file=@samples/kucing.jpeg;type=image/jpeg"
```

---

## Troubleshooting

| Gejala                           | Penyebab Umum                                    | Solusi                                                         |
| -------------------------------- | ------------------------------------------------ | -------------------------------------------------------------- |
| `port is already allocated`      | Port 8000 dipakai proses lain                    | Ganti pemetaan: `-p 8080:8000`, akses `http://localhost:8080`. |
| `UnidentifiedImageError` / `400` | Berkas yang diunggah bukan gambar valid          | Pastikan file benar-benar JPG/PNG/WEBP/BMP.                    |
| `415 Unsupported Media Type`     | `Content-Type` tidak dalam daftar yang diizinkan | Tambahkan `;type=image/jpeg` di `curl -F`.                     |
| Build Docker lambat              | Download wheel `torch` ~200 MB                   | Normal. Build berikutnya pakai cache.                          |
| Container exit saat startup      | Memori Docker < 2 GB                             | Naikkan alokasi memori Docker Desktop ke ≥ 2 GB.               |
| `curl: (26) Failed to open/read local data` | Path gambar salah / bukan dari folder repo | Jalankan dari folder repo atau pakai path lengkap ke gambar. |

# Image Classification API — UAS Teknologi Perangkat Lunak

Layanan REST untuk klasifikasi gambar memakai model **pretrained**
MobileNetV3-Large (ImageNet-1k) dari `torchvision`. Tidak ada training. Semua
inferensi dilakukan di CPU.

- Framework: **FastAPI** + Uvicorn
- Model: **MobileNetV3-Large** (`IMAGENET1K_V2`)
- Container: **Docker** (satu Dockerfile)
- ADR: lihat [docs/ADR-001-fastapi.md](docs/ADR-001-fastapi.md) dan
  [docs/ADR-002-mobilenet.md](docs/ADR-002-mobilenet.md)

## Anggota Tim

| Nama | NIM |
|------|-----|
| Trio Achmad Faradilah Hadi | 26051905005 |
| Muhammad Ainurrofiq Anwar Buhang | 26051905007 |
| Gregorius Aldi Bagaskoro | 26051905017 |
| Alina Rusyda Hariadi | 26051905023 |
---

## Struktur Proyek

```
uas/
├── app/
│   ├── __init__.py
│   ├── main.py        # FastAPI app: /health, /predict
│   ├── model.py       # Wrapper MobileNetV3 + preprocessing
│   └── schemas.py     # Pydantic response models
├── docs/
│   ├── ADR-001-fastapi.md
│   └── ADR-002-mobilenet.md
├── Dockerfile
├── requirements.txt
├── .dockerignore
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
  "filename": "kucing.jpg",
  "top_prediction": { "label": "Egyptian cat", "confidence": 0.4123 },
  "predictions": [
    { "label": "Egyptian cat", "confidence": 0.4123 },
    { "label": "tabby", "confidence": 0.2871 },
    { "label": "tiger cat", "confidence": 0.1544 }
  ]
}
```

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
   git clone <URL_REPO_GITHUB_KAMI>.git
   cd uas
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
   - Atau pakai `curl`:

     ```bash
     curl -s http://localhost:8000/health
     curl -s -X POST "http://localhost:8000/predict" \
          -H "accept: application/json" \
          -F "file=@/path/ke/gambar.jpg;type=image/jpeg"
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

```bash
# 1. Health check
curl http://localhost:8000/health
# → {"status":"ok","model":"mobilenet_v3_large (IMAGENET1K_V2)","device":"cpu"}

# 2. Prediksi dengan gambar contoh (download sampel dulu)
curl -L -o kucing.jpg https://upload.wikimedia.org/wikipedia/commons/thumb/4/4d/Cat_November_2010-1a.jpg/320px-Cat_November_2010-1a.jpg
curl -X POST http://localhost:8000/predict -F "file=@kucing.jpg;type=image/jpeg"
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

---

## Anggota Kelompok

- Nama – NIM
- Nama – NIM
- Nama – NIM
- Nama – NIM

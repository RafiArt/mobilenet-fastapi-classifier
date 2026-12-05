# ADR-001: Pemilihan Framework Web — FastAPI

- **Status:** Diterima
- **Tanggal:** 2026-12-03
- **Konteks UAS:** Teknologi Perangkat Lunak — Layanan API Klasifikasi Gambar

## Konteks
Kami perlu framework HTTP Python yang ringan untuk menyajikan dua endpoint
(`POST /predict`, `GET /health`), mudah di-container-kan dengan satu Dockerfile,
dan menyediakan dokumentasi otomatis agar penguji dapat mencobanya tanpa
klien tambahan.

## Keputusan
Menggunakan **FastAPI 0.115** dengan server ASGI **Uvicorn**.

## Alternatif yang Dipertimbangkan

| Alternatif | Alasan Ditolak |
|---|---|
| **Flask** | Sinkronus, tidak ada validasi request bawaan, dokumentasi OpenAPI harus ditambahkan manual (mis. flasgger). Menambah kode boilerplate untuk kasus upload gambar. |
| **Django REST Framework** | Terlalu berat untuk layanan dua endpoint; memerlukan struktur proyek, migrasi, dan ORM yang tidak dibutuhkan. Image Docker jadi lebih besar. |
| **Flask + Gunicorn + marshmallow** | Mencapai paritas fitur dengan FastAPI tetapi butuh perakitan manual (schema, OpenAPI, async). Risiko bug lebih besar dalam 2 minggu. |

## Alasan Memilih FastAPI
1. **Validasi otomatis via Pydantic** — tipe konten gambar, ukuran berkas, dan
   bentuk respons divalidasi tanpa kode manual. Mengurangi permukaan bug.
2. **Dokumentasi interaktif** — Swagger UI di `/docs` memungkinkan dosen/penguji
   mengunggah gambar langsung dari browser; tidak perlu Postman.
3. **Async + Uvicorn** — upload gambar bersifat I/O-bound. Model Pydantic dan
   `UploadFile` dirancang untuk aliran async, cocok ketika inferensi CPU
   berjalan di thread pool.
4. **Ukuran dependensi kecil** — hanya `fastapi`, `uvicorn`, `python-multipart`.
   Dockerfile tetap sederhana (satu stage, image `python:3.11-slim`).
5. **Kurva belajar landai** — anggota tim yang baru mengenal Python web
   framework dapat produktif dalam hitungan jam; type hints membantu IDE.

## Konsekuensi
- **Positif:** Kode endpoint < 100 baris, respons & error konsisten, OpenAPI
  gratis untuk demo video.
- **Negatif:** Terikat pada ekosistem Pydantic v2 (perilaku validasi dapat
  berubah antar minor version). Mitigasi: versi dependensi dikunci di
  `requirements.txt`.

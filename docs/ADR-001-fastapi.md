# ADR-001: Pemilihan Framework Web — FastAPI

- **Status:** Diterima
- **Tanggal:** 2026-12-03
- **Konteks:** UAS Teknologi Perangkat Lunak — Layanan API Klasifikasi Gambar

## Konteks
Layanan hanya butuh dua endpoint (`POST /predict` dan `GET /health`), harus mudah
dibungkus dalam satu Dockerfile, dan sebaiknya punya dokumentasi otomatis agar
penguji dapat mencobanya tanpa klien tambahan. Tim hanya punya waktu dua minggu.

## Keputusan
Menggunakan **FastAPI 0.115** dengan server ASGI **Uvicorn**.

## Alternatif yang Ditolak

| Alternatif | Alasan ditolak |
|---|---|
| **Flask** | Sinkronus, tanpa validasi request bawaan, dan dokumentasi OpenAPI harus ditambahkan manual (mis. flasgger). Upload gambar jadi butuh kode boilerplate lebih banyak. |
| **Django REST Framework** | Terlalu berat untuk dua endpoint: butuh struktur proyek, migrasi, dan ORM yang tidak dipakai, serta membuat image Docker lebih besar. |
| **Flask + Gunicorn + marshmallow** | Fiturnya bisa menyamai FastAPI, tetapi harus dirakit manual (skema, OpenAPI, async) sehingga risiko bug lebih besar dalam waktu dua minggu. |

## Alasan Memilih FastAPI
1. **Validasi otomatis (Pydantic).** Tipe konten, ukuran berkas, dan bentuk respons divalidasi tanpa kode manual, sehingga permukaan bug lebih kecil.
2. **Dokumentasi interaktif.** Swagger UI di `/docs` memungkinkan dosen mengunggah gambar langsung dari browser tanpa Postman.
3. **Async + Uvicorn.** Upload gambar bersifat I/O-bound; `UploadFile` mendukung aliran async, dan inferensi CPU dijalankan di thread pool agar server tetap responsif.
4. **Dependensi kecil.** Cukup `fastapi`, `uvicorn`, dan `python-multipart`, sehingga Dockerfile tetap satu stage dengan base image `python:3.11-slim`.
5. **Kurva belajar landai.** Anggota tim yang baru mengenal web framework Python dapat produktif dalam hitungan jam berkat type hints.

## Konsekuensi
- **Positif:** kode endpoint kurang dari 100 baris, format respons dan error konsisten, dan dokumentasi OpenAPI tersedia otomatis untuk video demo.
- **Negatif:** terikat pada ekosistem Pydantic v2 yang perilaku validasinya dapat berubah antar minor version. **Mitigasi:** versi dependensi dikunci di `requirements.txt`.

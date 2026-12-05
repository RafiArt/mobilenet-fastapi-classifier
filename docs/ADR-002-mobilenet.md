# ADR-002: Pemilihan Model Pretrained — MobileNetV3-Large

- **Status:** Diterima
- **Tanggal:** 2026-12-03
- **Konteks UAS:** Teknologi Perangkat Lunak — Layanan API Klasifikasi Gambar

## Konteks
Soal UAS mewajibkan penggunaan model pretrained dari `torchvision` tanpa
training. Layanan dijalankan dalam satu container Docker di laptop/mesin kelas
umum (CPU, tanpa GPU). Akurasi tidak dinilai, tetapi layanan harus responsif
saat demo video (≤ 3 menit).

## Keputusan
Menggunakan **`torchvision.models.mobilenet_v3_large`** dengan bobot
`MobileNet_V3_Large_Weights.IMAGENET1K_V2` (1000 kelas ImageNet).

## Alternatif yang Dipertimbangkan

| Alternatif | Top-1 Acc | Params | Ukuran bobot | Alasan Ditolak |
|---|---|---|---|---|
| **ResNet50** | ~80.9% | 25.6 M | ~98 MB | Latensi CPU ~2–3× lebih lambat; memory footprint lebih besar; image Docker membengkak. Keuntungan akurasi tidak relevan karena akurasi tidak dinilai. |
| **ResNet18** | ~69.8% | 11.7 M | ~45 MB | Akurasi lebih rendah daripada MobileNetV3-Large dengan latensi CPU setara. Tidak ada keuntungan jelas. |
| **EfficientNet-B0** | ~77.7% | 5.3 M | ~21 MB | Akurasi bagus tetapi preprocessing sedikit lebih lambat pada CPU karena SiLU. MobileNetV3 lebih cepat untuk latensi yang terasa pada demo. |
| **ViT-B/16** | ~81.1% | 86 M | ~346 MB | Model berat, memperlambat cold-start dan membesarkan image Docker secara signifikan. Berlebihan untuk layanan demo. |

## Alasan Memilih MobileNetV3-Large
1. **Latensi CPU rendah** — dirancang untuk edge; inferensi satu gambar
   224×224 di CPU biasanya < 150 ms, membuat demo terasa cepat.
2. **Bobot kecil (~22 MB)** — image Docker tetap ramping; pre-download saat
   build cepat, tidak butuh akses jaringan saat runtime.
3. **Akurasi memadai** — Top-1 ~75% di ImageNet V2 cukup untuk menunjukkan
   prediksi masuk akal pada gambar demo (anjing, kucing, mobil, dst.).
4. **Transform resmi dari weights** — `weights.transforms()` menyediakan
   pipeline preprocessing yang benar (resize, crop, normalisasi), menghindari
   bug mismatch mean/std yang umum terjadi.
5. **Lisensi & provenance jelas** — bagian dari `torchvision`, aman digunakan
   untuk tugas akademik.

## Konsekuensi
- **Positif:** Startup container cepat, memori < 500 MB, demo video mulus
  tanpa jeda inferensi yang mencolok.
- **Negatif:** Jika kelak diminta mengenali objek di luar domain ImageNet
  (mis. karakter tulisan tangan), model harus diganti. Untuk cakupan UAS, ini
  bukan masalah.

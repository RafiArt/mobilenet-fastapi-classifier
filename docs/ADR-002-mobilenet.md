# ADR-002: Pemilihan Model Pretrained — MobileNetV3-Large

- **Status:** Diterima
- **Tanggal:** 2026-12-03
- **Konteks:** UAS Teknologi Perangkat Lunak — Layanan API Klasifikasi Gambar

## Konteks
Soal mewajibkan model pretrained dari `torchvision` tanpa training. Layanan berjalan
dalam satu container Docker di laptop biasa (CPU, tanpa GPU). Akurasi tidak dinilai,
tetapi layanan harus responsif saat demo video (maksimal 3 menit).

## Keputusan
Menggunakan **`torchvision.models.mobilenet_v3_large`** dengan bobot
**`MobileNet_V3_Large_Weights.IMAGENET1K_V2`** (1000 kelas ImageNet).

## Alternatif yang Ditolak

| Model | Top-1 | Param. | GFLOPs | Alasan ditolak |
|---|---|---|---|---|
| **MobileNetV3-Large (dipilih)** | 75,3% | 5,5 M | 0,22 | Komputasi terkecil di antara kandidat dengan akurasi yang masih memadai. |
| **ResNet50** | 80,9% | 25,6 M | 4,09 | Komputasi lebih dari 15× lebih besar, memori dan image Docker lebih besar (bobot ±98 MB). Selisih akurasi tidak relevan karena akurasi tidak dinilai. |
| **ResNet18** | 69,8% | 11,7 M | 1,81 | Akurasi lebih rendah daripada MobileNetV3-Large dan komputasi lebih besar, jadi tidak ada keunggulan yang jelas. |
| **EfficientNet-B0** | 77,7% | 5,3 M | 0,39 | Akurasi bagus, tetapi komputasi sekitar 1,8× MobileNetV3-Large sehingga latensi CPU lebih tinggi pada demo. |
| **ViT-B/16** | 81,1% | 86,6 M | 17,56 | Sangat berat (bobot ±330 MB): memperlambat cold-start dan membesarkan image Docker. Berlebihan untuk layanan demo. |

*Sumber angka: dokumentasi torchvision (https://pytorch.org/vision/stable/models.html).*

## Alasan Memilih MobileNetV3-Large
1. **Latensi CPU rendah.** Dirancang untuk perangkat edge; inferensi satu gambar 224×224 di CPU umumnya di bawah 150 ms sehingga demo terasa cepat.
2. **Bobot kecil (±21 MB).** Image Docker ramping; bobot diunduh saat build sehingga tidak butuh jaringan saat runtime.
3. **Akurasi memadai.** Top-1 sekitar 75% di ImageNet cukup untuk menghasilkan prediksi masuk akal pada gambar demo (anjing, kucing, mobil, dll.).
4. **Preprocessing resmi.** `weights.transforms()` menyediakan resize, crop, dan normalisasi yang benar sehingga terhindar dari kesalahan mean/std.
5. **Provenance jelas.** Bagian dari `torchvision`, aman dipakai untuk tugas akademik.

## Konsekuensi
- **Positif:** startup container cepat, memori di bawah 500 MB, dan demo berjalan mulus.
- **Negatif:** jika kelak perlu mengenali objek di luar domain ImageNet (mis. tulisan tangan), model harus diganti. Untuk cakupan UAS ini bukan masalah.

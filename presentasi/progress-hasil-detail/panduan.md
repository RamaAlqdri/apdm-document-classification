---
judul: Paket presentasi hasil detail APDM
tipe: referensi
tahap: "13"
tanggal: 2026-11-17
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Presentasi hasil detail

- Slide 1–4 mengulang rumusan masalah, data, dan alur model.
- Slide 5–11 menampilkan E1–E4, termasuk OA per seed, McNemar, dan gain.
- Slide 12–14 menampilkan E5, yaitu F1 TEXT pada 10 kelas untuk empat kondisi OCR, serta precision, recall, F1, dan jumlah dokumen uji untuk CONCAT + PaddleOCR seed 42.
- Slide 15–17 membandingkan proyek dengan Tabel 3 Audebert, lalu menempatkan hasil dalam konteks Kanchi dan Kashyap.
- Slide 18–21 memperinci E6 untuk penggantian teks, citra, dan lonjakan prediksi Note.
- Slide 22–24 memuat status hipotesis, jawaban RM, dan rujukan.

Kompilasi dari folder ini dengan `latexmk -pdf presentasi.tex`. Folder `png/` memuat slide 1920 × 1080 untuk Canva. Pertahankan folder `tabel/` dan `gambar/` saat memindahkan sumber LaTeX.

F1 TEXT berasal dari `reports/fase2/f1_per_kelas_text.csv` dan merupakan rerata tiga seed. Precision, recall, F1, dan jumlah uji pada tabel CONCAT + PaddleOCR berasal dari keluaran classification report yang tersimpan di `notebooks/pipeline.ipynb` untuk seed 42. Tabel Fase 1 berasal dari `reports/tabel_utama.csv`. Semua nilai pembanding Audebert pada Tobacco3482 berasal dari Tabel 3, dengan F1 dikonversi dari skala 0–1 ke persen. Lihat [[peta-proyek]] dan [[sintesis-fase-2]] untuk konteks eksperimen.

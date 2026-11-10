---
judul: Panduan paket metodologi dan eksperimen
tipe: referensi
tahap: "13"
tanggal: 2026-11-10
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Isi paket

- `presentasi.tex` dan `presentasi.pdf`: 13 slide 16:9, mengikuti gaya presentasi sebelumnya.
- `laporan.tex` dan `laporan.pdf`: laporan pendamping berisi spesifikasi, E1–E4, pembanding, evaluasi, hasil, keterbatasan, dan kesimpulan.
- `narasi.md`: narasi 13 slide, perkiraan 12–15 menit, serta jawaban cadangan.
- `png/`: slide 1920 × 1080 untuk unggah langsung ke Canva.
- `tabel/`: tabel dari CSV per seed, dipakai bersama slide dan laporan.
- `tema.tex`, `pipeline.tex`, `eksperimen.tex`, `pembanding.tex`, `referensi.tex`: sumber bersama.

Kompilasi dari folder ini:

```sh
latexmk -pdf presentasi.tex
latexmk -pdf laporan.tex
```

Pertahankan struktur folder ketika menyalin ke Overleaf atau komputer lain. Kedua sumber utama memakai file pendamping sehingga bukan file tunggal yang berdiri sendiri. Tidak memerlukan file gambar eksternal atau bibliografi Biber.

# Batas isi dan jejak angka

Fokus pelaporan tetap dua RM: pengaruh OCR pada TEXT dan manfaat penggabungan dengan citra. Penomoran RM presentasi berbeda dari naskah lengkap yang juga memuat pertanyaan BERT. Label E1–E4 adalah pengelompokan hasil yang sudah ada, tidak mengubah hipotesis historis.

Sumber tabel hasil adalah `reports/fase2/grid_per_seed.csv`. Rerata dan SD populasi (`ddof=0`) dihitung dari nilai penuh sebelum pembulatan. Tabel statistik memakai `uji_h3_mcnemar_late_vs_concat.csv`; klaim PaddleOCR versus Tesseract pada TEXT memakai `uji_h1_mcnemar_antar_ocr.csv`. Nilai OA dan macro-F1 dikalikan 100. Gain dan potensi dihitung dari rerata dan dilaporkan sebagai poin persentase.

Jumlah model adalah 12 TEXT, 3 IMAGE, dan 12 head CONCAT. Dua belas keluaran LATE tidak membutuhkan training tambahan. Ada 24 evaluasi fusion utama. Kombinasi itu tidak dianggap sebagai 24 sampel independen.

Gain adalah ukuran manfaat kinerja, bukan bukti tunggal ketergantungan internal jaringan. Oracle adalah acuan pemilih prediksi unimodal, bukan batas universal model berbasis fitur. Lihat [[sintesis-fase-2]] untuk hasil lebih lengkap. Indeks proyek: [[peta-proyek]].

---
judul: Validasi silang 5 lipatan x 3 seed
tipe: eksperimen
tahap: "14"
tanggal: 2026-12-31
status: todo
tags: [tipe/eksperimen, tahap/14, modal/fusion, komponen/evaluasi, status/todo]
terkait: ["[[rencana-v0.1]]", "[[16-fusi-per-ocr]]", "[[14-kurasi-dan-eda]]", "[[peta-eksperimen]]"]
---

# Validasi silang 5 lipatan x 3 seed

`status: belum-dijalankan`. Kode: `src/crossval.py`, diuji pada data buatan.

model:: IMAGE, TEXT, LATE, CONCAT (sama dengan [[16-fusi-per-ocr]])
dataset:: Tobacco3482, tiga mesin OCR pada JPG yang sama
split:: 5 lipatan terstratifikasi; sekitar 2.507 latih / 279 val / 696 uji; halaman kembar satu lipatan
seed:: 42, 43, 44
oa:: belum-dijalankan
macro_f1:: belum-dijalankan
durasi:: belum-dijalankan

## Tujuan

Tiga pembagian acak belum cukup: empat dari enam selang kenaikan fusi masih memuat nol
([[rencana-v0.1]]). Di sini setiap dokumen diuji sekali per seed dan ada 15 selisih per
perbandingan.

## Analisis

- Uji-t terkoreksi Nadeau-Bengio atas 15 lipatan, Holm per keluarga, untuk OA dan macro-F1:
  fusi vs IMAGE, fusi vs TEXT, LATE vs CONCAT, antar-mesin.
- Rerata per kelas, tumpang tindih kesalahan, McNemar per seed, bootstrap (`src/compare.py`).

## Kriteria, ditulis sebelum run

- **Fusi lebih baik daripada citra:** selang OA terkoreksi di atas nol dan p Holm < 0,05.
- **Mesin OCR berpengaruh:** PaddleOCR vs Tesseract pada TEXT memenuhi syarat yang sama.
- **Teks lebih baik, kenaikan lebih besar:** urutan rerata kenaikan sama dengan urutan TEXT.
- Selang yang memuat nol dilaporkan sebagai belum terbukti, bukan sebagai setara.

## Batas

- Data latih 3,5 kali lebih banyak daripada run lama, jadi angkanya tidak menggantikan hasil
  800 dokumen dan tidak disandingkan dengan Audebert.
- OCR dijalankan ulang karena hasil antara di laptop GPU terhapus. Teks lama tidak tersimpan;
  yang bisa dibandingkan hanya jumlah kata per halaman (`reports/cv5/cek_ocr_ulang.csv`).

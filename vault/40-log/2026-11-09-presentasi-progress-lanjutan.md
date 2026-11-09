---
judul: Presentasi progress lanjutan setelah tanggapan dosen
tipe: log
tahap: "13"
tanggal: 2026-11-09
status: selesai
tags: [tipe/log, tahap/13, komponen/ocr, komponen/evaluasi]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Presentasi progress lanjutan

Presentasi 12 slide dibuat pada `presentasi/progress-lanjutan/main.tex` dengan PDF
dan ekspor PNG 1920 × 1080 untuk Canva. Gaya isi mengikuti presentasi pengguna:
tabel perbandingan dan diagram pipeline dalam format 16:9, latar terang.

Menjawab catatan dosen: gap ketiga paper, empat kondisi OCR, struktur FC yang
mengadaptasi Audebert, serta rincian preprocessing, split, dan urutan pelatihan.
Kemajuan hasil dibatasi pada TEXT tiga seed dari [[sintesis-fase-2]], tidak melaporkan
seluruh hasil fusion dan ablasi sekaligus.

Angka memakai CSV yang sudah ada. Tidak ada eksperimen, download, atau training baru.
QS-OCR dipisahkan dari OCR ulang JPG, label split dijelaskan sebagai adaptasi, dan
CONCAT dijelaskan sebagai encoder beku dengan proyeksi/head yang tetap dilatih.
PDF diperiksa melalui render seluruh halaman dan angka ringkasan dihitung ulang.

Tautan indeks: [[peta-proyek]].

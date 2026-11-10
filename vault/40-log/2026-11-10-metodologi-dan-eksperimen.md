---
judul: Presentasi dan laporan metodologi serta eksperimen
tipe: log
tahap: "13"
tanggal: 2026-11-10
status: selesai
tags: [tipe/log, tahap/13, komponen/evaluasi, modal/fusion]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Paket metodologi dan eksperimen

Tanggapan dosen meminta spesifikasi metode, rancangan eksperimen, inventaris
eksperimen, metode pembanding terdahulu, dan keterkaitannya dengan rumusan masalah.
Paket baru ada pada `presentasi/progress-eksperimen/`:

- `presentasi.tex` dan PDF: 13 slide 16:9, meneruskan gaya presentasi sebelumnya.
- `laporan.tex` dan PDF: laporan 10 halaman termasuk sampul.
- `narasi.md`: narasi per slide dan jawaban cadangan.
- Tabel bersama dihitung dari CSV per seed; PNG per slide dan paket ZIP untuk Canva.

Ruang lingkup memakai dua RM presentasi terakhir. E1 menguji OCR pada TEXT, E2
baseline IMAGE, E3 CONCAT vs LATE, E4 manfaat fusion dari gain dan oracle.
Label E1--E4 adalah pengelompokan pelaporan, bukan praregistrasi atau training baru.
Hasil mengacu [[sintesis-fase-2]], tanpa perubahan angka atau hipotesis historis.

Audebert menjadi acuan baseline dan pola CONCAT, Kashyap acuan rata-rata logit,
Kanchi referensi konseptual yang belum diimplementasikan sebagai BERT + HAN.
Deviasi training encoder beku, split, sumber QS-OCR, micro-batch, dan interpretasi
gain dicantumkan. Oracle dibatasi sebagai pemilih dua prediksi unimodal.

Verifikasi: kompilasi kedua LaTeX, render seluruh halaman, pemeriksaan keterbacaan,
dan penghitungan ulang agregat CSV. Tidak ada eksperimen atau unduhan baru.
Indeks: [[peta-proyek]].

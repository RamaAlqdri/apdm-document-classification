---
judul: Draf artikel Springer Nature APDM
tipe: hasil
tahap: "14"
tanggal: 2026-11-29
status: selesai
tags: [tipe/hasil, tahap/14, modal/fusion, komponen/evaluasi]
terkait: ["[[peta-proyek]]", "[[2026-11-29-jurnal-dan-presentasi]]"]
---

# Draf artikel jurnal

Artikel berbahasa Inggris disusun untuk dibahas bersama penulis dan dosen, dengan target format **SN Computer Science**. Statusnya draf ilmiah; artikel belum diajukan, diterima, atau diterbitkan oleh jurnal.

Judul: **Effects of OCR Choice on Text–Image Fusion for Document Classification: An Empirical Study on Tobacco3482**.

Daftar penulis memuat Yulian Anggreaif Rudamaga, Zalzabila Rani, Ramadhani Al-Qadri, dan Fitra Abdurrachman Bachtiar. Email Pak Fitra adalah `fitra.bachtiar@ub.ac.id`. Nama penulis pada artikel mengikuti gaya jurnal tanpa gelar akademik. Corresponding author belum ditetapkan.

## Berkas dan kompilasi

- `article.pdf`: hasil kompilasi 13 halaman, 11 tabel, satu diagram, dan 14 referensi.
- `main.tex`: sumber lengkap yang dapat diedit langsung dan dipilih sebagai main document di Overleaf.
- `references.bib`, `sn-jnl.cls`, `sn-mathphys-num.bst`: bibliografi dan kelas resmi Springer Nature.
- `main.bbl`: bibliografi hasil kompilasi sebagai pendamping.
- `article.body.tex` dan `generate_results.py`: sumber pengembangan dalam proyek. Menjalankan generator memerlukan CSV pada `reports/fase2/`; kompilasi `main.tex` tidak memerlukannya.
- `results-audit.json`: ringkasan pemeriksaan angka utama.

Untuk kompilasi lokal, jalankan dari folder ini:

```sh
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Alternatif: `pdflatex main`, `bibtex main`, lalu `pdflatex main` dua kali. Paket ZIP sumber dapat langsung diunggah ke Overleaf; pilih compiler pdfLaTeX dan main document `main.tex`.

Kelas dan BST berasal dari [paket resmi Springer Nature](https://www.springernature.com/gp/authors/campaigns/latex-author-support), versi paket Desember 2024, diunduh pada 28 November 2026. Keduanya dipertahankan tanpa perubahan. Struktur abstrak mengikuti [panduan SN Computer Science](https://link.springer.com/journal/42979/submission-guidelines) yang diperiksa pada tanggal tersebut. Pemakaian template tidak menyatakan afiliasi editorial atau penerimaan jurnal.

## Dasar hasil dan batas pelaporan

Isi berfokus pada eksperimen Fase 2 E1–E6: empat kondisi OCR, FastText tetap, CNN1D, MobileNetV2, CONCAT pada encoder beku, dan LATE rata-rata logit. Seluruh angka utama berasal dari hasil tersimpan; tidak ada training baru saat penulisan ini. Rerata dan simpangan baku menggunakan tiga seed 42/43/44 dengan SD populasi (`ddof=0`).

Perbandingan Audebert, Kanchi, dan Kashyap adalah konteks literatur dengan protokol berbeda. Audebert menyebut validasi kecil untuk tuning; pembagian 720/80 dan early stopping patience 15 merupakan keputusan implementasi proyek. QS-OCR juga berbeda versi mesin dan sumber TIFF dibandingkan OCR ulang pada JPEG. Tidak ada CER/WER acuan.

F1 TEXT per kelas merupakan rerata tiga seed. Laporan precision/recall/F1 fusion yang lengkap tersedia untuk CONCAT PaddleOCR seed 42 dan ditandai sebagai satu run, bukan rerata atau seed terbaik. Pengganti kosong dan rerata latih dibahas sebagai sensitivitas; kehilangan akurasi tidak ditafsirkan sebagai besarnya kontribusi kausal modalitas.

Sebelum pengajuan sungguhan, penulis perlu meninjau naskah, menetapkan urutan/kontribusi/corresponding author, dan mengisi deklarasi pendanaan serta konflik kepentingan. Draf menyatakan status konfirmasi tersebut secara terbuka dan tidak mengarang deklarasi atas nama penulis. Kebijakan jurnal dan metadata perlu diperiksa kembali ketika waktu pengajuan sudah ditetapkan.

Jejak proyek: [[peta-proyek]] dan [[2026-11-29-jurnal-dan-presentasi]].

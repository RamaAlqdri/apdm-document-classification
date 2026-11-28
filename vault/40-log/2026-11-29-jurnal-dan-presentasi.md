---
judul: Artikel LaTeX Springer dan presentasi penelitian lengkap
tipe: log
tahap: "14"
tanggal: 2026-11-29
status: selesai
tags: [tipe/log, tahap/14, modal/fusion, komponen/evaluasi, status/selesai]
terkait: ["[[peta-proyek]]", "[[2026-11-20-draf-manuskrip]]", "[[limitasi-dan-lanjutan]]"]
---

# Artikel dan presentasi penelitian lengkap

Menindaklanjuti permintaan penyusunan jurnal dan presentasi awal sampai akhir dari `Projek APDM.pdf`, serta penambahan Dr.Eng. Fitra Abdurrachman Bachtiar, S.T., M.Eng., email `fitra.bachtiar@ub.ac.id`. Pengerjaan dimulai 28 November dan diselesaikan 29 November 2026. Melanjutkan [[2026-11-20-draf-manuskrip]] dan terhubung dengan [[peta-proyek]].

## Keluaran

- `manuscript/springer/`: artikel Inggris dengan template resmi `sn-jnl`, 13 halaman, 11 tabel, diagram pipeline, dan 14 referensi. Paket sumber mandiri tersedia di `manuscript/jurnal-springer-latex.zip`.
- `presentasi/penelitian-lengkap/`: PowerPoint 37 slide dan PDF tampilan, narasi satu paragraf per slide, serta sumber konten/builder. Font Montserrat, logo, warna, dan gaya tabel mengikuti PDF referensi.
- Nama Pak Fitra ditambahkan sebagai penulis keempat pada draf artikel, tanpa gelar sesuai gaya jurnal; sampul presentasi menggunakan nama beserta gelar lengkap. Corresponding author serta peran CRediT tidak ditentukan tanpa informasi penulis.

## Dasar ilmiah

Seluruh hasil menggunakan keluaran tersimpan pada `reports/fase2/`; tidak ada training baru. Dua rumusan masalah dibatasi pada pengaruh kondisi OCR terhadap TEXT dan manfaat TEXT pada fusion. Tabel per kelas TEXT adalah rerata tiga seed, sedangkan precision/recall fusion lengkap ditandai sebagai CONCAT PaddleOCR seed 42. Perbandingan acuan bersifat deskriptif.

Koreksi penting dari pelaporan lama: Audebert menyebut validasi kecil untuk tuning; proyek menggunakan pembagian 720/80 dan patience 15 sendiri. Empat kondisi OCR mewakili tiga keluarga mesin; QS-OCR memiliki sumber TIFF dan versi Tesseract berbeda. Ablasi input kosong dibandingkan rerata fitur/logit latih, dengan interpretasi sensitivitas, bukan kontribusi kausal. Angka PaddleOCR TEXT F1 Form/Note adalah 74,73/52,86, sesuai CSV.

## Pemeriksaan

LaTeX berhasil dikompilasi dengan pdfLaTeX/BibTeX tanpa peringatan referensi, sitasi tidak terdefinisi, atau overfull box. Halaman dirender dan ditinjau. Pemeriksaan PPTX final mencakup 37 slide, 854 penggunaan font Montserrat, tabel native pada 30 slide, dan import ulang; nol temuan serta nol peringatan. Semua slide dirender dari PPTX final, identik secara piksel dengan render authoring yang telah ditinjau. PDF presentasi dibuat dari render tersebut. Tidak dilakukan pengujian interaktif PowerPoint/Canva.

Pembuatan live presentation sempat dicoba, tetapi penyimpanan logo gagal dua kali. Mengikuti fallback authoring, keluaran akhir diberikan sebagai PowerPoint lokal yang telah diperiksa, bukan live page yang belum lengkap.

Naskah merupakan draf untuk peninjauan; tidak ada pengajuan jurnal. Pendanaan, konflik kepentingan, urutan penulis final, dan kontribusi masih perlu dikonfirmasi penulis sebelum submission. Batas ilmiah lain tetap dilaporkan, sesuai [[limitasi-dan-lanjutan]].

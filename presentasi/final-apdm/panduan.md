# Paket akhir APDM

- `sambungan.pdf` berisi slide 12–19 untuk melanjutkan langsung setelah slide E4 pada presentasi sebelumnya. Gunakan versi ini jika E1–E4 sudah dipaparkan. Slide kesimpulan dan referensi lama dapat diganti dengan rangkaian ini.
- `presentasi.pdf` berisi presentasi akhir 19 slide lengkap.
- `laporan.pdf` berisi laporan akhir 13 halaman, dari metode sampai evaluasi per kelas, missing modality, dan kesimpulan.
- `narasi.md` berisi naskah pembicara untuk kedua versi. Mulai dari slide 12 untuk versi sambungan.
- `png/` berisi PNG 1920 × 1080 dari seluruh slide. Gunakan slide 12–19 untuk Canva jika hanya menambahkan bagian akhir.

Jalankan `latexmk -pdf presentasi.tex sambungan.tex laporan.tex` dari direktori ini untuk membuat ulang PDF. Pertahankan struktur sumber dan folder `tabel/`.

Tabel E5 diambil dari `reports/fase2/f1_per_kelas_text.csv`. E6 memakai rerata tiga seed dari `uji_lanjutan_selisih.csv` dan `uji_lanjutan_porsi_note.csv`. Nilai E1–E4 mempertahankan sumber paket sebelumnya. Uji ini melaporkan hasil yang sudah tersedia di proyek.

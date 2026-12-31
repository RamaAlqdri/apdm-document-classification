# Paket akhir APDM (v0.1)

- `laporan.pdf`: laporan akhir berformat UB.
- `presentasi.pdf`: slide akhir, 19 slide. Naskah pembicara ada di `narasi.md`.
- `laporan-sementara-gdocs.docx`: isi laporan yang sama untuk Google Docs.
- `narasi-canva.md`: naskah untuk dek Canva versi v0.0. Dek itu belum memuat perubahan v0.1.

Membuat ulang semuanya dari folder ini:

```bash
../../venv/bin/python hasil.py
latexmk laporan.tex presentasi.tex
../../venv/bin/python buat_docx.py
```

`hasil.py` menulis semua tabel angka di `tabel/` dan grafik di `gambar/` dari `reports/`. Jangan menyunting berkas di `tabel/` dengan tangan.

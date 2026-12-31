---
judul: Rancangan subset RVL-CDIP sebagai dataset kedua
tipe: eksperimen
tahap: "14"
tanggal: 2026-12-31
status: todo
tags: [tipe/eksperimen, tahap/14, modal/fusion, komponen/ocr, komponen/evaluasi, status/todo]
terkait: ["[[rencana-v0.1]]", "[[18-validasi-silang]]", "[[14-kurasi-dan-eda]]", "[[peta-eksperimen]]"]
---

# Rancangan subset RVL-CDIP

`status: belum-dijalankan`. Kode belum ditulis. Menunggu jawaban dosen soal komputasi dan ukuran subset.

model:: IMAGE, TEXT, LATE, CONCAT (sama dengan [[18-validasi-silang]])
dataset:: subset RVL-CDIP bersih, 16 kelas x 300 = 4.800 halaman
split:: 5 lipatan terstratifikasi; halaman kembar satu lipatan
seed:: 42, 43, 44
oa:: belum-dijalankan
macro_f1:: belum-dijalankan
durasi:: belum-dijalankan

## Pertanyaan

Apakah temuan di Tobacco3482 (pengaruh mesin OCR dan kenaikan fusi) berlaku di dataset kedua?
Dataset ini menambah Tobacco3482, bukan menggantikannya.

## Fakta sumber (dibaca 2026-12-31)

- 400.000 citra abu-abu, 16 kelas, sisi terpanjang maksimum 1.000 piksel. Satu arsip 38,8 GB,
  tidak ada versi terpisah (huggingface.co/datasets/aharley/rvl_cdip).
- 12,00% label bermasalah: 6,67% tanpa label yang sah, 3,84% salah, 1,49% ganda. Letter
  terparah, 31,68%. 35,20% data uji punya (hampir) duplikat di data latih; pendeteksinya
  menangkap 82,9% pasangan pada sampel kalibrasi (Larson dkk., 2026, arXiv 2606.31446).
- Situs rvlcdip-errors.com menampilkan koreksi per gambar, tetapi pada halaman yang diperiksa
  tidak ada berkas unduhan. **Label koreksi harus diminta ke penulisnya.**
- RVL-CDIP dan Tobacco3482 beririsan sebagian; jumlahnya tidak disebut (README QS-OCR).

## Ukuran: 4.800 halaman

Halaman uji yang dibutuhkan McNemar (daya 80%, alfa 0,05/3), dihitung dengan pendekatan normal
dari proporsi ketidaksepakatan antar-mesin di `reports/fase2/uji_h1_mcnemar_antar_ocr.csv`:

| Selisih OA antar-mesin | LATE | CONCAT | TEXT |
|---|---|---|---|
| 1 poin | 7.137 | 8.932 | 19.585 |
| 2 poin | 1.783 | 2.231 | 4.894 |
| 3 poin | 791 | 991 | 2.174 |

Dengan validasi silang semua 4.800 halaman teruji, cukup untuk selisih 2 poin pada fusi dan
hampir cukup pada TEXT. Selisih 1 poin tidak akan terbukti. Angka ini perkiraan: proporsinya
dari Tobacco3482 dan 10 kelas.

| Halaman | Tesseract | PaddleOCR | EasyOCR | Total OCR |
|---|---|---|---|---|
| 3.200 | 1,3 jam | 6,2 jam | 28,6 jam | 36,1 jam |
| **4.800** | 1,9 jam | 9,3 jam | 42,9 jam | 54,1 jam |
| 8.000 | 3,2 jam | 15,5 jam | 71,4 jam | 90,2 jam |

Memakai kecepatan run lama di RTX 3050; citra RVL-CDIP bisa lebih cepat atau lebih lambat.
Lama pelatihan belum diketahui.

## Cara mengambil subset

1. Ambil kandidat acak 600 per kelas (seed 42) dari daftar label resmi, dari ketiga split.
2. Baca arsip sebagai aliran dan simpan kandidat saja, supaya disk tidak perlu 38,8 GB.
3. Buang yang labelnya tidak sah, ganda, atau ragu. Label yang salah dibuang, bukan dipindah
   kelas, supaya peluang tiap kelas tetap jelas.
4. Buang yang hampir kembar dengan Tobacco3482. Sisa kembar di dalam subset dijaga satu lipatan
   (`duplicate_groups`). Ambang 0,98 disetel di Tobacco3482, jadi periksa dulu sampel pasangan
   secara manual karena resolusinya berbeda.
5. Ambil 300 pertama per kelas. Daftar id dibekukan dan di-commit; citranya tidak.

Bila label koreksi tidak didapat: periksa kandidat secara manual dengan dua penilai per halaman,
laporkan kesepakatannya, dan sebut subset ini "dibersihkan sendiri".

## Analisis dan kriteria, ditulis sebelum run

- Protokol dan uji sama persis dengan [[18-validasi-silang]].
- **Temuan berlaku** bila arah selisihnya sama dan selang terkoreksinya di atas nol. Arah sama
  tetapi selang memuat nol dilaporkan sebagai belum terbukti.
- Tiap dataset dilaporkan terpisah; angkanya tidak digabung karena kelasnya berbeda.

## Batas

- Hasil subset **tidak** bisa disandingkan dengan angka RVL-CDIP di literatur (320.000 data latih).
  Untuk tolok ukur itu perlu data latih penuh dan uji pada split resmi, setelah ada komputasi.
- Seimbang per kelas, jadi tidak mewakili sebaran dokumen nyata.

## Kode yang perlu diubah

Protokol di `src/crossval.py` dipakai ulang. Yang perlu ditambah: pengambil subset, serta
daftar kelas, jumlah dokumen, dan folder data dan hasil tersendiri di `CONFIG` supaya tidak
menimpa hasil Tobacco3482 di `reports/cv5/`.

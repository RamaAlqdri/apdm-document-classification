---
judul: Rencana Tugas Besar v0.1 (tindak lanjut konsultasi dosen)
tipe: log
tahap: "14"
tanggal: 2026-12-31
status: wip
tags: [tipe/log, tahap/14, modal/fusion, komponen/evaluasi, status/wip]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]", "[[limitasi-dan-lanjutan]]"]
---

# Rencana v0.1

Menindaklanjuti catatan konsultasi 2026-12-31. Titik awal: [[sintesis-fase-2]] dan
[[limitasi-dan-lanjutan]]. Belum ada eksperimen baru yang dijalankan. Kemajuan v0.1a: [[2026-12-31-v0.1a]].

## Pemetaan catatan dosen

| Catatan | Keadaan sekarang | Tindakan | Butuh |
|---|---|---|---|
| Klaim kontribusi | Tersebar di pendahuluan | Tulis eksplisit beserta bukti dan batasnya | Tulis |
| Future work, belum dan akan dilakukan | Satu paragraf umum | Pisahkan: akan dilakukan vs di luar lingkup | Tulis |
| Laporan format jurnal/conference | Ada versi IEEE (8 halaman) | Lengkapi versi IEEE mengikuti contoh Park; versi LNCS anonim menyusul untuk ICDAR | Tulis |
| OCR pada gambar yang sama; QS-OCR keluar | 3 mesin sudah pada JPG yang sama; QS-OCR masih di tabel utama | QS-OCR menjadi baris acuan; Holm dihitung ulang untuk 3 mesin | Jalankan ulang analisis |
| Rata-rata per kelas | Hanya TEXT (3 seed) | Rerata per kelas untuk IMAGE, TEXT, LATE, CONCAT | Jalankan ulang analisis |
| Statistik usulan vs baseline | Hanya antar-OCR dan LATE vs CONCAT | McNemar + Holm fusi vs IMAGE dan TEXT; bootstrap berpasangan | Jalankan ulang analisis |
| Tumpang tindih kesalahan, oracle | Oracle ada | Tabel benar/salah teks x citra per kelas | Jalankan ulang analisis |
| Ulangi/jelaskan Audebert | Replikasi end-to-end Fase 1 ada: FUSION 83,42% vs 87,8% | Masukkan ke naskah beserta penjelasan selisih | Tulis |
| CV 5/10-lipat + interval kepercayaan | 3 pembagian acak, uji bisa tumpang tindih | CV 5-lipat x 3 seed | GPU |
| Dataset kedua | Rancangan siap: [[19-subset-rvl-cdip]] | Subset RVL-CDIP versi bersih | Label koreksi dari penulis, GPU, unduhan 38,8 GB |
| BERT, LayoutLMv3, Donut | Belum | BERT dulu, lalu LayoutLMv3, lalu Donut | GPU besar |
| Kesalahan OCR pada transkripsi manual | Belum | Transkrip sampel dokumen, hitung CER/WER | Kerja manual |
| Gangguan OCR terkendali; fusi dipelajari | Belum | Rusak teks bertingkat; fusi berbobot kualitas OCR | GPU |

"Jalankan ulang analisis" berarti memakai cache `.npz` di laptop pelatihan, tanpa
training encoder. Cache itu tidak ada di mesin ini.

## Temuan yang mengubah klaim

Kenaikan OA atas IMAGE dengan selang kepercayaan 95% (t, df=2) dari tiga seed di
`reports/fase2/grid_per_seed.csv`:

| OCR | LATE | CONCAT |
|---|---|---|
| QS-OCR | 2,87 [1,56; 4,18] | 1,47 [-6,92; 9,85] |
| Tesseract-JPG | 2,06 [-1,55; 5,68] | 1,80 [-4,95; 8,56] |
| EasyOCR | 3,69 [0,64; 6,74] | 3,98 [-2,88; 10,84] |
| PaddleOCR | 4,83 [0,33; 9,33] | 5,05 [-3,14; 13,23] |

Selang CONCAT-PaddleOCR masih memuat nol, sebagian besar karena IMAGE seed 44 lemah
(78,08%). Tiga seed belum cukup untuk klaim "fusi terbukti lebih baik" dari sisi
antar-pembagian. Selang ini hanya kasar: pembagian data saling tumpang tindih.

Perkiraan biaya CV 5-lipat x 3 seed di RTX 3050, dari durasi run lama dan dengan asumsi
jumlah epoch sama: IMAGE sekitar 39 jam, TEXT tiga mesin sekitar 6 jam. Data latih naik
dari 720 ke sekitar 2.500 dokumen, jadi hasil CV tidak bisa lagi disandingkan dengan
anggaran 800 dokumen Audebert. Hasil lama dipertahankan untuk perbandingan itu.
Duplikat harus satu lipatan: EDA menemukan 12 pasang.

## Tenggat dan aturan ICDAR 2027

Dari https://icdar2027.org/call-for-papers (dibaca 2026-12-31): abstrak 26 Februari 2027,
naskah 5 Maret 2027, LNCS, maksimum 17 halaman termasuk referensi, double blind, tidak
boleh diajukan bersamaan ke tempat lain. Beberapa situs agregator menulis 31 Januari dan
20 Februari; periksa ulang sebelum mengirim. Jalur jurnal ICDAR-IJDAR sudah tutup
(15 November 2026), jadi IJDAR lewat jalur biasa setelah konferensi.

Versi double blind tidak boleh memuat nama, afiliasi, foto, atau biografi.

## Acuan pembahasan: contoh jurnal dari dosen

Park dkk. (2025), "Interpreting Stress Detection Models Using SHAP and Attention for
MuSe-Stress 2022", IEEE Trans. Affective Computing 16(2), 1031-1043,
doi:10.1109/TAFFC.2024.3488112. Topiknya berbeda; yang diikuti adalah susunannya.

| Bagian di Park | Naskah IEEE kita | Yang dikerjakan |
|---|---|---|
| Daftar butir kontribusi di pendahuluan | Satu paragraf | Jadikan 3 butir, tiap butir dengan bukti dan batasnya |
| Tabel ringkasan penelitian terkait di awal | Tabel X di bagian hasil | Tambah tabel di Related Work: fitur, metode, fusi, OA |
| Hasil dijelaskan dengan gambar (7 gambar, 5 tabel) | 1 gambar, 11 tabel | Tambah grafik OA, F1 per kelas, matriks konfusi, tumpang tindih kesalahan; sebagian tabel ke lampiran |
| Tiap hasil diberi tafsir | Sebagian besar angka | Tambah "mengapa" per temuan, dibedakan dari dugaan |
| Diskusi: Key Findings, batas metode, batas dataset | Jawaban RQ, uji pengganti, keterbatasan | Susun ulang ke tiga subbagian itu |
| Kesimpulan memuat arah lanjutan rinci | Singkat | Pisahkan: akan dilakukan vs di luar lingkup |
| 63 referensi | 14 referensi | Tambah: OCR, LayoutLMv3, Donut, mutu label, fusi adaptif; tiap sumber diverifikasi |

Yang tidak diikuti: Park tidak memuat uji signifikansi atau selang kepercayaan pada
naskah utama, sedangkan dosen memintanya dari kita.

SHAP/attention tidak diminta dosen. Analisis kontribusi modalitas dengan Shapley bisa
dipertimbangkan untuk memperkuat E6, tetapi hanya sebagai opsi.

## Mutu label

- RVL-CDIP: sekitar 12% salah label dan 35% data uji punya (hampir) duplikat di data
  latih (Larson dkk., 2026, arXiv 2606.31446; versi bersih di rvlcdip-errors.com).
- Tobacco3482: 11,7% salah label (Lim dkk., 2024, arXiv 2412.13140, dari abstrak).
  Belum dibahas di naskah kita. Anotasinya publik, jadi model lama bisa dinilai ulang
  pada label bersih tanpa training.
- Tumpang tindih RVL-CDIP dengan Tobacco3482 belum diperiksa; wajib sebelum dipakai.

## Urutan kerja

1. **v0.1a, tanpa GPU:** kode analisis per kelas, uji statistik, tumpang tindih, dan label
   bersih; lalu naskah IEEE (klaim kontribusi, pembahasan, future work), folder v0.1, catatan
   perubahan. Versi LNCS anonim dibuat setelah hasil CV masuk.
2. **v0.1b, laptop:** CV 5-lipat x 3 seed ([[18-validasi-silang]], kode siap); mulai transkripsi manual.
3. **v0.2, komputasi dosen:** BERT dan LayoutLMv3, RVL-CDIP bersih, gangguan OCR, fusi
   berbobot kualitas OCR, Donut bila sempat.

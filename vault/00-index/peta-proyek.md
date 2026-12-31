---
judul: Peta Proyek
tipe: referensi
tahap: "00"
tanggal: 2026-09-28
status: selesai
tags:
  - tipe/referensi
  - tahap/00
terkait:
  - "[[peta-tag]]"
  - "[[peta-metode]]"
  - "[[peta-eksperimen]]"
  - "[[papan-progress]]"
  - "[[rencana-prompt]]"
---

# Peta Proyek

Pintu masuk vault. MOC induk.

## Draf manuskrip jurnal

- Artikel LaTeX Springer Nature: `manuscript/springer/main.tex` dan PDF
  `manuscript/springer/article.pdf`; paket Overleaf `manuscript/jurnal-springer-latex.zip`.
- Presentasi penelitian lengkap: `presentasi/penelitian-lengkap/`, 37 slide,
  gaya `Projek APDM.pdf`, meliputi metodologi, E1–E6, dan perbandingan Audebert.
- Penulis tambahan: Fitra Abdurrachman Bachtiar, `fitra.bachtiar@ub.ac.id`.
  Naskah tetap draf; deklarasi dan metadata final memerlukan peninjauan penulis.
- Jejak penyusunan terbaru: [[2026-11-29-jurnal-dan-presentasi]].
- Draf kasar DOCX: `manuscript/draft-manuskrip-ocr-fusi.docx`.
- Menyusun hasil Fase 2 sebagai artikel dengan 11 tabel, perbandingan Audebert,
  analisis per kelas, dan sensitivitas penggantian modalitas.
- Jejak penyusunan dan verifikasi: [[2026-11-20-draf-manuskrip]].

## Tujuan

Mereplikasi Audebert et al. (arXiv:1907.06370): klasifikasi dokumen dengan
menggabungkan modalitas **citra** (MobileNetV2) dan **teks hasil OCR**
(FastText + CNN1D), lalu menguji sendiri klaim bahwa fusion memberi nilai
tambah. Di atas replikasi, proyek ini menambah **ablasi degradasi modalitas**
yang tidak dikerjakan penulis, untuk menjawab kapan multimodal benar-benar
menolong.

Target relatif yang harus terlihat: TEXT < IMAGE < FUSION < Oracle.
Angka paper pada Tobacco3482: 73,8% / 84,5% / 87,8% / 92,1%.

## Hasil, per 2026-09-30

Keenam notebook sudah dijalankan penuh di laptop Windows (RTX 3050, CUDA).

| Model | Kita | Paper |
|---|---|---|
| TEXT (CNN1D) | 0,7266 ± 0,0059 | 0,738 |
| IMAGE | 0,8086 ± 0,0210 | 0,845 |
| FUSION concat | 0,8342 ± 0,0105 | 0,878 |
| FUSION sum | 0,8275 ± 0,0164 | tidak dilaporkan |
| Oracle | 0,8977 | 0,921 |

Urutan terpenuhi, semuanya 1-4% di bawah paper. Tabel lengkap dengan F1 per kelas:
[[tabel-utama]].

**Tapi angka itu bukan keseluruhan ceritanya.** Ablasi menunjukkan cabang teks pada
model fusion **praktis tidak terpakai** — menolkan seluruh masukan teks menurunkan
akurasi hanya 0,0015. Jadi kenaikan +2,56% di atas baseline citra bukan berasal dari
modalitas kedua, meski komplementaritasnya sendiri terbukti ada (oracle 0,8977, 239
dokumen hanya benar lewat teks).

Penyebabnya ditelusuri sampai mekanismenya: cabang teks **kolaps** (varians 38x lebih
kecil dari CNN1D standalone, 67 dari 128 unit mati) dan skalanya **timpang 3,7x**
terhadap cabang citra ([[11-diagnostik-cabang-teks]]). Keduanya bisa diperbaiki, dan
setelah diperbaiki cabang teks jadi sama informatifnya dengan CNN1D standalone —
probe 0,7468 melawan 0,7479 ([[12-perbaikan-norm-dan-init]]).

Ongkosnya OA turun 0,0194 sementara macro F1 identik. **Yang berubah bukan besarnya
akurasi, melainkan dari mana akurasinya berasal.**

Pelajaran metodologis yang dibawa keluar: *OA fusion yang tinggi bukan bukti bahwa
fusion memakai kedua modalitas.* Cerita lengkapnya di [[sintesis-akhir]], daftar
limitasinya di [[limitasi-dan-lanjutan]].

## Tahap

- [x] **00** — Brief proyek (`CLAUDE.md`) → lihat [[rencana-prompt]]
- [x] **01** — Scaffolding + vault + template + MOC
- [x] **02** — Sintesis jurnal → [[1907.06370-ringkasan]],
      [[1907.06370-spesifikasi-implementasi]], 10 catatan konsep, 8 catatan pustaka
- [x] **03** — Audit data, pairing citra↔teks, EDA → [[00-audit-data]]
- [x] **04** — Split + representasi teks → [[01-ekstraksi-fitur-teks]]
- [x] **05** — Baseline unimodal TEXT dan IMAGE → [[02-baseline-mlp-sif]],
      [[03-baseline-cnn1d]], [[04-baseline-mobilenetv2]]
- [x] **06** — FUSION (concat vs penjumlahan adaptif) + Oracle →
      [[05-fusion-concat]], [[06-fusion-sum]], [[tabel-utama]]
- [x] **07** — Ablasi: degradasi citra, missing modality, degradasi teks →
      [[07-ablasi-degradasi-citra]], [[08-ablasi-missing-modality]],
      [[09-ablasi-degradasi-teks]]. Ablasi 4 dilewati, tapi syaratnya kini terpenuhi
- [x] **08** — Sintesis akhir + limitasi → [[sintesis-akhir]],
      [[limitasi-dan-lanjutan]]

**Ditambahkan di luar rencana**, karena hasil Tahap 6-7 menuntutnya:

- [x] Uji lanjutan early stopping dan missing modality pada `sum` →
      [[10-uji-lanjutan-early-stopping]]
- [x] Diagnostik kolaps cabang teks → [[11-diagnostik-cabang-teks]]
- [x] Perbaikan LayerNorm + inisialisasi cabang teks → [[12-perbaikan-norm-dan-init]]

## Fase 2 — tanggapan dosen 2026-10-09

Dosen meminta tiga hal: referensi utama **minimal 2025 dan sudah terbit**, **gap** yang
dirumuskan sendiri, dan eksplorasi **mesin OCR** (EasyOCR, PaddleOCR, Keras-OCR) serta
**embedding**. "Teks yang dideteksi sebagai objek" disiapkan untuk tahap berikutnya.

Referensi utama kini [[kashyap-2026-ringkasan]]. Gap dibingkai dengan
[[mironczuk-2026-review-fusion]]. Fase 1 tidak dibuang: hasilnya menjadi sel acuan
(Tesseract + FastText) dan alat ukurnya (uji missing modality, probe linear) dipakai di
setiap sel Fase 2. Prompt lengkap per tahap ada di [[rencana-prompt]].

- [x] **09** — Revisi landasan: referensi, gap, proposal → [[kashyap-2026-ringkasan]],
      [[mironczuk-2026-review-fusion]], [[2026-10-09-tahap-09-revisi-arah]]
- [x] **10** — Ekstraksi OCR multi-mesin (+ simpan kotak teks) → [[13-ocr-multi-mesin]].
      Kode siap dan diverifikasi ([[2026-10-09-tahap-10-ocr-multi-mesin]]), belum dijalankan
- [x] **10b** — Kurasi dataset + EDA (permintaan dosen) → [[14-kurasi-dan-eda]], kode siap
      ([[2026-10-11-kurasi-eda]]), belum dijalankan
      · kata khas dan t-SNE per mesin OCR: selesai ([[2026-10-29-eda-teks-per-ocr]])
- [x] **11** — Grid teks OCR × FastText → [[15-grid-teks-ocr]] (BERT ditunda, *future work*)
- [x] **12** — Fusion per kondisi OCR: LATE (rata-rata logit) vs CONCAT (fitur beku) →
      [[16-fusi-per-ocr]]
- [x] **12b** — Missing modality lanjutan (pengganti rerata, *head* tanpa teks kosong) →
      [[17-missing-modality-lanjutan]], log [[2026-10-24-missing-modality-lanjutan]]

Sejak 2026-10-22 tahap 10-12 dijalankan oleh satu notebook, `notebooks/pipeline.ipynb`
([[2026-10-22-pipeline-end-to-end]]). Notebook per tahap lama ada di `notebooks/arsip/`.
- [x] **13** — Sintesis Fase 2 → [[sintesis-fase-2]], log [[2026-10-24-hasil-fase-2]]
- [x] Presentasi progress lanjutan (12 slide, gap + pipeline + hasil TEXT) → [[2026-11-09-presentasi-progress-lanjutan]]; sumber `presentasi/progress-lanjutan/main.tex`
- [x] Narasi pembicara 12 slide dan jawaban cadangan → [[2026-11-10-narasi-presentasi]]
- [x] Spesifikasi metode, E1--E4, pembanding, dan hasil fusion: presentasi 13 slide + laporan LaTeX + narasi → [[2026-11-10-metodologi-dan-eksperimen]]; sumber `presentasi/progress-eksperimen/`
- [x] Penutup APDM: analisis per kelas, missing modality, dan kesimpulan → [[2026-11-15-penutup-apdm]]; sumber `presentasi/final-apdm/`
- [x] Hasil detail E1–E6 dan pembanding Audebert per kelas → [[2026-11-17-presentasi-hasil-detail]]
- [ ] **14** — Rancangan teks sebagai objek, dengan kontrol [[larson-2025-id-codes]]

## MOC lain

- [[peta-tag]] — daftar resmi tag dan kapan dipakai
- [[peta-metode]] — peta konsep metode
- [[peta-eksperimen]] — tabel agregat seluruh run
- [[papan-progress]] — status per tahap
- [[rencana-prompt]] — prompt bertahap + basis rujukan tiap klaim
- [[rencana-v0.1]] — tindak lanjut konsultasi dosen 2026-12-31: pemetaan catatan, tenggat ICDAR 2027, urutan kerja
- [[2026-12-31-v0.1a]] — kode uji fusi vs baseline (belum dijalankan) dan revisi naskah IEEE

## Cara kerja: dua mesin

Mesin penulisan kode **tidak memegang dataset dan tidak menjalankan model**. Semua
akuisisi data, training, dan evaluasi dikerjakan di mesin compute terpisah.

Konsekuensinya untuk seluruh vault: notebook dan modul `src/` ditulis lengkap dan
diperiksa sintaksnya di sini, tapi catatan eksperimennya berstatus
`belum-dijalankan` sampai dieksekusi di sana. Angka hanya masuk vault setelah
benar-benar dihitung — aturan 3 `CLAUDE.md` berlaku tanpa pengecualian.

## Lingkungan eksekusi

Mesin compute memakai **Python 3.12.10** lewat `.venv` proyek, kernel Jupyter
`apdam-py312`. Dua batasan yang tidak terlihat dari kode:

- **Plafonnya 3.12, bukan versi terbaru.** `fasttext-wheel` 0.9.2 hanya punya wheel
  Windows sampai cp312; di 3.13 `fasttext` harus dibangun dari source dan butuh MSVC.
- **torch wajib dari index cu121.** Wheel PyPI untuk Windows adalah build CPU-only,
  jadi `pip install torch` menghasilkan lingkungan yang jalan tapi tanpa GPU — gagal
  senyap. `requirements.txt` memaksa sumbernya lewat `--extra-index-url` dan pin
  `torch==2.5.1+cu121`.

Migrasi dari 3.10 ke 3.12 diverifikasi setara: split dan metrik checkpoint identik
di kedua lingkungan. Rinciannya di
[[2026-09-30-migrasi-lingkungan-py312]].

## Deviasi dari paper yang sudah pasti

Dicatat sejak awal supaya tidak tersalahartikan sebagai gap replikasi:

1. Paper pakai TensorFlow 1.12 + Keras, kita PyTorch. Bobot pretrained
   MobileNetV2 tidak identik.
2. Paper pakai k-fold cross-validation; kita 3 random split terstratifikasi
   (800 train) dengan validation dipotong dari train untuk early stopping.
3. Citra kita JPG re-encode dari Kaggle, sedangkan teks QS-OCR di-OCR dari TIF
   asli. Sumber kedua modalitas tidak identik.
4. Budget epoch kemungkinan dipotong dari 200 karena keterbatasan compute —
   dicatat per eksperimen kalau terjadi.

Daftar lengkap 11 ambiguitas paper beserta asumsi yang kita ambil ada di
[[1907.06370-spesifikasi-implementasi]].

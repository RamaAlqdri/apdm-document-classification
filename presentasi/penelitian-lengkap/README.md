---
judul: Presentasi penelitian lengkap APDM
tipe: hasil
tahap: "14"
tanggal: 2026-11-29
status: selesai
tags: [tipe/hasil, tahap/14, modal/fusion]
terkait: ["[[peta-proyek]]", "[[2026-11-29-jurnal-dan-presentasi]]"]
---

# Presentasi penelitian lengkap

`presentasi-penelitian-lengkap.pptx` berisi 37 slide berbahasa Indonesia dengan teks, tabel, dan diagram yang dapat diedit. `presentasi-penelitian-lengkap.pdf` adalah salinan tampilan untuk dibaca atau diambil screenshot; teks pada salinan PDF berupa render. `narasi.md` menyediakan satu paragraf penjelasan per slide dan juga tersimpan pada speaker notes PowerPoint.

Desain mengikuti `Projek APDM.pdf`: ukuran 16:9, font Montserrat, judul biru tua, tabel dengan header abu-abu, latar putih, sampul arsitektural, dan penutup biru. Logo UB, FILKOM, dan CS diambil dari PDF referensi. File asli referensi tidak diubah.

## Alur materi

- Slide 1–5: latar belakang, tiga acuan, gap, dan dua rumusan masalah aktual.
- Slide 6–15: dataset, OCR, split, preprocessing, encoder, pipeline, FC, pelatihan, dan rancangan evaluasi.
- Slide 16–24: hasil E1–E5, rerata, per seed, gain, dan per kelas.
- Slide 25–26: perbandingan deskriptif dengan penelitian acuan, terutama Audebert.
- Slide 27–32: E6, dua saklar informasi, penjelasan rerata fitur, pengganti teks/citra, dan diagnosis Note.
- Slide 33–37: kesimpulan setiap eksperimen, jawaban rumusan masalah, keterbatasan, referensi, dan penutup.

Nama lengkap Dr.Eng. Fitra Abdurrachman Bachtiar, S.T., M.Eng. dan email `fitra.bachtiar@ub.ac.id` tercantum pada sampul. Angka hasil bersumber dari CSV tersimpan; provenance ringkas terdapat pada speaker notes setiap slide. Perbandingan kelas fusion tersedia untuk seed 42 saja dan diberi label jelas.

## Penggunaan dan sumber

Buka PPTX di PowerPoint atau impor ke Canva. Montserrat diperlukan agar tampilan tetap sesuai; font tersebut sudah terpasang pada komputer penyusun. Gunakan PDF jika hanya memerlukan tampilan atau screenshot.

`prepare_content.py` menghasilkan `content.json` dan `narasi.md` dari data proyek. `build.mjs` membangun native PowerPoint dengan `@oai/artifact-tool` pada runtime authoring. Untuk menjalankan ulang, set `APDM_PROJECT_ROOT` ke root proyek, `APDM_BUILD_DIR` ke direktori kerja privat, dan sediakan dependency runtime serta font Montserrat. Builder bukan pipeline training.

Seluruh 37 slide dirender dan ditinjau. Final PPTX lulus pemeriksaan struktur paket, ukuran slide, font referensi, geometri, keberadaan tabel native, dan import ulang, tanpa temuan atau peringatan pada pemeriksaan final. Tidak dilakukan pengujian interaktif pada PowerPoint atau Canva.

Jejak proyek: [[peta-proyek]] dan [[2026-11-29-jurnal-dan-presentasi]].

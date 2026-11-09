---
judul: Panduan presentasi progress lanjutan
tipe: referensi
tahap: "13"
tanggal: 2026-11-09
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Pemakaian

Presentasi berisi 12 slide 16:9. `main.tex` berdiri sendiri, tanpa gambar eksternal.
Kompilasi dari direktori ini: `latexmk -pdf main.tex`.

- Buka `main.pdf` untuk membaca atau screenshot.
- PNG pada folder `png/` berukuran 1920 × 1080. Unggah langsung ke Canva agar tidak
  kehilangan kualitas melalui screenshot. Semua halaman sudah mengikuti urutan PDF.
- Untuk mempertahankan logo dan header template Canva, potong area judul/footer PNG
  sesuai kebutuhan, atau ambil screenshot bagian isi PDF saja.
- `paket-canva.zip` memuat sumber, PDF, PNG, dan panduan ini.

# Batas isi

Pembahasan utama adalah gap tiga paper, rincian pipeline, FC, dan hasil cabang TEXT.
Hasil fusion, diagnosis kolaps, LayerNorm, dan missing modality lanjutan tidak dibahas.
Pekerjaan itu sudah tersedia dalam proyek; jangan menyatakan bahwa semuanya belum
dijalankan apabila dosen menanyakan status keseluruhan. Lihat [[sintesis-fase-2]].

Daftar gap merupakan sintesis atas tiga paper yang direview, bukan penelusuran
kebaruan seluruh literatur. FC mengadaptasi Audebert, sedangkan lebar head dan training
pada encoder beku merupakan keputusan implementasi proyek.

# Catatan bicara

1. Judul: fokus pelaporan adalah OCR dan pipeline, dilanjutkan bukti awal klasifikasi.
2. Gap OCR: ketiga paper memperlakukan OCR sebagai komponen tetap. Audebert sudah
   punya oracle dan analisis per kelas, sehingga jangan mengatakan kontribusi modalitas
   sama sekali tidak pernah dievaluasi.
3. Gap lain: daftar peluang pengembangan tidak berarti seluruhnya dikerjakan.
4. Fokus: OCR sebagai variabel. Struktur classifier tetap agar perbandingan terkendali.
5. Data: empat kondisi keluaran, tiga keluarga mesin. QS-OCR berasal dari TIF asli.
   Pembagian 720/80/2682 adalah adaptasi proyek, bukan protokol identik Audebert.
6. Pipeline: OCR menerima halaman JPG asal. Resize classifier tidak diterapkan sebagai
   langkah bersama sebelum OCR. QS-OCR masuk melalui pencocokan ID.
7. Preprocessing: token tanda baca dibuang, tetapi kapitalisasi, angka, dan stopword
   dipertahankan. FastText adalah representasi fitur, bukan koreksi ejaan.
8. FC: encoder dibekukan setelah pelatihan unimodal, proyeksi dan head tetap dilatih.
   Struktur mengikuti pola Audebert, training berbeda dari end-to-end pada paper.
9. OCR: OOV tinggi belum berarti teks tidak berguna. Tanpa ground truth, jangan klaim
   CER atau akurasi pengenalan OCR.
10. Hasil baru: FastText + CNN1D, tiga seed. OA berbeda 5,44 poin persentase. Klaim
    signifikansi pada slide khusus pasangan PaddleOCR–Tesseract-JPG, bukan semua pasangan.
    Koreksi Holm dilakukan per seed untuk enam pasangan OCR pada model TEXT.
11. Ringkasan: bukti baru menjawab pengaruh OCR pada TEXT. Kontribusi pada fusion belum
    disimpulkan pada presentasi ini. Pembahasan berikutnya menyajikan hasil fusion.
12. Referensi: cadangan untuk pertanyaan.

# Jejak angka dan sumber

- Slide 9: `reports/fase2/ocr_ringkasan.csv`, seluruh 3.482 dokumen.
- Slide 10: `reports/fase2/unimodal_per_seed.csv`, dikonfirmasi dengan tabel utama OA
  dan F1. Rerata dan simpangan baku populasi (`ddof=0`) tiga seed dikalikan 100.
- Selisih 5,44 = (rerata OA PaddleOCR − rerata OA Tesseract-JPG) × 100, dihitung
  dari nilai CSV penuh sebelum pembulatan.
- Uji pasangan: `reports/fase2/uji_h1_mcnemar_antar_ocr.csv`, model TEXT, pasangan
  Tesseract–PaddleOCR pada seed 42/43/44. Seluruh p Holm < 0,05 dan arah sama.
- Versi OCR: `reports/fase2/ocr_meta.json`. Tesseract 5.4, EasyOCR 1.7.2,
  PaddleOCR 3.7.0 dengan PP-OCRv5 mobile.
- Metode: `src/splits.py`, `src/text_features.py`, `src/models/image_model.py`,
  `src/models/fusion.py`, dan `src/experiment.py`.
- Gap: paper asli Audebert, Kanchi, dan Kashyap di `references/`.

Indeks perkembangan: [[peta-proyek]].

---
judul: Narasi presentasi akhir APDM
tipe: referensi
tahap: "14"
tanggal: 2026-12-31
status: selesai
tags: [tipe/referensi, tahap/14]
terkait: ["[[peta-proyek]]", "[[rencana-v0.1]]", "[[sintesis-fase-2]]"]
---

# Narasi Presentasi Akhir APDM (v0.1)

Untuk `presentasi.pdf`, 19 slide, sekitar 15 menit. Dek Canva versi lama memakai `narasi-canva.md`. Dasar angka: [[sintesis-fase-2]] dan `reports/`; perubahan versi ada di [[rencana-v0.1]].

## Slide 1: Judul

Selamat pagi/siang, Bapak/Ibu. Kami dari Kelompok 2. Judul kami adalah Pengaruh Mesin OCR terhadap Pemanfaatan Modalitas Teks pada Klasifikasi Dokumen Multimodal. Versi ini sudah memuat perbaikan dari konsultasi terakhir.

## Slide 2: Rumusan Masalah dan Kontribusi

Tiga studi rujukan kami masing-masing hanya memakai satu sistem OCR. Jadi belum jelas seberapa besar pengaruh OCR itu sendiri.

Pertanyaan pertama, seberapa besar OCR mengubah kinerja model teks? Pertanyaan kedua, apakah model teks yang lebih kuat memberi manfaat lebih besar saat digabung dengan citra?

Kontribusi kami ada tiga: perbandingan terkendali tiga mesin OCR, uji hubungan mutu teks dengan kenaikan fusi, dan pemeriksaan apakah model fusi benar-benar memakai teksnya.

## Slide 3: Studi Rujukan

Audebert memakai model yang paling dekat dengan kami. Kanchi dan Kashyap memakai BERT, dan Kashyap juga dilatih di RVL-CDIP. Angka mereka lebih tinggi, tetapi datanya berbeda, jadi tabel ini konteks dan bukan peringkat.

## Slide 4: Data, Kondisi OCR, dan Preprocessing

Datanya Tobacco3482, 3.482 dokumen dalam sepuluh kelas. Setiap seed memakai 720 dokumen latih, 80 validasi, dan 2.682 uji.

Tesseract, EasyOCR, dan PaddleOCR membaca gambar yang sama. QS-OCR kami keluarkan dari perbandingan utama karena berasal dari gambar TIFF dan versi mesin yang berbeda. Angkanya tetap ditampilkan sebagai acuan.

## Slide 5: Alur Model dan Dua Aturan Fusi

Model citra memakai MobileNetV2. Model teks memakai FastText dan CNN satu dimensi. CONCAT menggabungkan fitur keduanya lalu melatih lapisan klasifikasi baru. LATE hanya merata-ratakan skor akhir kedua model. Keduanya memakai model dasar yang sama, jadi perbandingannya setara.

## Slide 6: Rancangan Eksperimen

Ada tujuh eksperimen. E1 dan E5 menjawab pertanyaan pertama. E2, E3, E4, E6, dan E7 menjawab pertanyaan kedua. Setiap selisih diuji dengan McNemar pada dokumen uji yang sama, dengan koreksi Holm untuk tiga mesin.

## Slide 7: E1, Cabang Teks

PaddleOCR paling tinggi, 75,14 persen, dan Tesseract 69,70 persen. Selisihnya 5,44 poin. PaddleOCR lebih baik daripada kedua mesin lain di ketiga seed.

EasyOCR menghasilkan lebih banyak kata yang tidak ada di kosakata, tetapi hasilnya lebih baik daripada Tesseract. Jadi jumlah kata asing tidak cukup untuk memilih mesin OCR.

## Slide 8: E2 dan E3, Akurasi Fusi

Model citra saja mencapai 81,69 persen. Semua rerata fusi lebih tinggi. Yang terbaik adalah CONCAT dengan PaddleOCR, 86,74 persen.

Selisih PaddleOCR dan Tesseract mengecil setelah fusi, dari 5,44 poin menjadi 2,77 poin pada LATE dan 3,24 poin pada CONCAT. Perbedaannya tetap signifikan di ketiga seed.

## Slide 9: E3, Selang Kenaikan

Grafik ini menunjukkan kenaikan fusi atas model citra beserta selang 95 persen. Garis yang melewati nol berarti kenaikannya belum bisa dipastikan.

Hanya dua dari enam yang tidak melewati nol, yaitu LATE dengan EasyOCR dan PaddleOCR. Kenaikan terbesar, 5,05 poin, masih melewati nol. Penyebab utamanya, model citra pada seed 44 lemah sehingga kenaikan antarseed sangat berbeda. Karena itu kami merencanakan validasi silang.

## Slide 10: E3, LATE dan CONCAT

Tidak ada aturan yang selalu unggul. Dari sembilan perbandingan, hanya tiga yang signifikan. LATE menang satu kali dan CONCAT dua kali, keduanya pada seed dengan model citra yang lemah.

## Slide 11: E4, Teks dan Kenaikan Fusi

Pada tiga mesin yang membaca gambar sama, urutannya konsisten: teks lebih baik, kenaikan fusi lebih besar. Ini berlaku di setiap seed.

Namun, besarnya tidak sebanding. Dari EasyOCR ke PaddleOCR, teks naik 3,59 poin, tetapi kenaikan fusi hanya bertambah sekitar 1,1 poin. Sebagian perbaikan teks jatuh pada dokumen yang sudah dikenali benar oleh model citra.

Di versi sebelumnya kami menulis hubungannya tidak searah. Itu hanya karena QS-OCR ikut dihitung, padahal gambarnya berbeda.

## Slide 12: E5, Hasil per Kelas

Pengaruh OCR tidak merata. Pada Advertisement rentangnya 17,66 poin, sedangkan pada Email hanya 0,15 poin. PaddleOCR terbaik pada delapan kelas, tetapi paling rendah pada Note.

## Slide 13: E6, Teks Diganti

Apa yang terjadi jika teksnya hilang? Jawabannya bergantung pada cara menggantinya. CONCAT dengan PaddleOCR turun 30 poin jika teks dikosongkan, tetapi hanya 2,7 poin jika memakai rerata data latih. Pada LATE polanya terbalik.

Jadi penurunan akurasi tidak bisa langsung dibaca sebagai besarnya sumbangan teks.

## Slide 14: E6, Lonjakan Note

Teks kosong membuat CONCAT menebak Note terlalu sering, sampai 75,58 persen pada Tesseract. Kami melatih ulang tanpa contoh berteks kosong, tetapi lonjakan tetap ada. Sebabnya belum kami ketahui.

## Slide 15: E7, Replikasi Audebert

Kami mengulang jaringan Audebert. Hasilnya 83,42 persen, lebih rendah daripada 87,8 persen di paper. Selisih terbesar sudah muncul di model citra. Perbedaannya ada pada gambar JPG, jumlah data latih, ukuran batch untuk BatchNorm, dan early stopping. Baru early stopping yang kami uji, dan pengaruhnya kecil.

Yang penting, jaringan ini hampir tidak memakai teks. Saat teks dikosongkan, akurasinya hanya turun 0,15 poin. Jadi akurasi fusi yang naik tidak membuktikan kedua modalitas dipakai.

## Slide 16: Keterbatasan

Seed kami hanya tiga. Uji fusi terhadap model citra dan teks belum dijalankan. Label dataset juga tidak bersih, 11,7 persen dilaporkan salah. Kami tidak punya transkripsi acuan, jadi yang kami ukur adalah manfaat teks, bukan akurasi baca OCR.

## Slide 17: Status dan Rencana Lanjutan

Empat analisis pertama kodenya sudah siap dan tinggal dijalankan pada model yang ada. Setelah itu validasi silang lima lipatan, transkripsi manual, dan gangguan teks terkendali. Dataset kedua dan model besar membutuhkan komputasi tambahan.

## Slide 18: Kesimpulan

Pilihan OCR mengubah kinerja model teks, dengan selisih 5,44 poin yang signifikan di ketiga seed. Teks yang lebih kuat memberi kenaikan fusi lebih besar, tetapi tidak sebanding. Hasil terbaik 86,74 persen, dan kenaikannya masih perlu dipastikan dengan lebih banyak pembagian data.

Saran kami: bandingkan OCR lewat tugas akhirnya, dan uji apakah model fusi benar-benar memakai kedua masukan.

## Slide 19: Referensi

Demikian presentasi kami. Terima kasih. Kami siap menerima pertanyaan dan masukan.

# Jawaban Cadangan

**Mengapa hasilnya di bawah paper lain?** Data latih kami 720 dokumen per seed, tanpa RVL-CDIP, dengan model yang lebih ringan. Tujuan kami mengukur pengaruh OCR, sehingga bagian lain dibuat tetap.

**Mengapa QS-OCR dikeluarkan?** Teksnya dibaca dari gambar TIFF dengan versi Tesseract yang lebih lama. Perbedaannya tidak bisa dikaitkan dengan mesin OCR saja.

**Apakah fusi terbukti lebih baik daripada citra?** Reratanya lebih tinggi, tetapi dengan tiga seed hanya dua dari enam selang yang di atas nol. Uji per dokumen dan validasi silang sedang disiapkan.

**Mengapa tidak memakai BERT?** Embedding dibuat tetap agar perubahan hasil dapat dikaitkan dengan OCR. BERT masuk rencana lanjutan.

**Apakah PaddleOCR paling akurat membaca teks?** Belum bisa dijawab tanpa transkripsi acuan. Yang kami ukur adalah manfaatnya untuk klasifikasi.

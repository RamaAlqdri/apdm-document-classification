---
judul: Narasi presentasi akhir APDM (versi Canva)
tipe: referensi
tahap: "13"
tanggal: 2026-12-27
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Narasi Presentasi Akhir APDM

Nomor slide mengikuti PDF, dengan slide "Presentasi Akhir" sebagai slide 1. Di Canva, slide 1 adalah halaman 98 dan slide 18 adalah halaman 115.

## Slide 1: Presentasi Akhir

Selamat pagi/siang, Bapak/Ibu. Kami dari Kelompok 2 akan menyampaikan presentasi akhir proyek Analisis dan Pemrosesan Data Multimodal.

## Slide 2: Judul

Judul kami adalah Pengaruh Mesin OCR terhadap Pemanfaatan Modalitas Teks pada Klasifikasi Dokumen Multimodal. Anggota kelompok kami adalah Yulian, Zalzabila, dan Ramadhani.

OCR adalah proses membaca tulisan dari gambar dokumen menjadi teks. Kami ingin tahu apakah pilihan mesin OCR ikut menentukan hasil klasifikasi dokumen, baik saat teks dipakai sendiri maupun saat digabung dengan citra.

## Slide 3: Rumusan Masalah

Kami berangkat dari tiga paper, yaitu Audebert, Kanchi, dan Kashyap. Ketiganya belum menguji pengaruh pilihan OCR secara terpisah pada model dan pembagian data yang sama.

Dari situ ada dua pertanyaan. Pertama, seberapa besar OCR mengubah kinerja model teks? Kedua, apakah model teks yang lebih kuat juga memberi manfaat lebih besar ketika digabung dengan citra?

Pertanyaan pertama dijawab oleh eksperimen E1 dan E5. Pertanyaan kedua dijawab oleh E2 sampai E4, lalu E6 memeriksa apa yang terjadi saat teks atau citra diganti.

## Slide 4: Data dan Preprocessing

Kami memakai Tobacco3482, berisi 3.482 dokumen dalam sepuluh kelas. Setiap percobaan memakai 720 dokumen latih, 80 validasi, dan 2.682 uji. Percobaan diulang dengan tiga seed.

Ada empat kondisi OCR. QS-OCR adalah teks acuan yang sudah tersedia. Tesseract, EasyOCR, dan PaddleOCR kami jalankan sendiri pada citra JPG yang sama.

Citra diubah menjadi grayscale dan berukuran 384 kali 384. Teks dipecah menjadi token, diambil 500 token pertama, lalu diubah menjadi vektor dengan FastText. Perlu dicatat, QS-OCR memakai citra asal dan versi mesin yang berbeda, jadi perbandingannya tidak hanya soal mesin OCR.

## Slide 5: Pipeline dan Dua Metode Fusion

Ada dua cabang. Cabang citra memakai MobileNetV2, cabang teks memakai FastText dan CNN satu dimensi. Hasil keduanya kami gabungkan dengan dua cara.

CONCAT menggabungkan fitur citra dan fitur teks, lalu melatih lapisan klasifikasi baru di atasnya. LATE lebih sederhana: skor akhir kedua model dirata-ratakan tanpa pelatihan tambahan.

Kedua cara memakai model citra dan model teks yang sama, sehingga perbandingannya setara.

## Slide 6: E1, Pengaruh OCR terhadap Cabang Teks

Ini hasil model yang hanya memakai teks. PaddleOCR paling tinggi dengan akurasi 75,14 persen, dan Tesseract-JPG paling rendah dengan 69,70 persen. Selisihnya 5,44 poin, padahal arsitektur modelnya sama.

Yang menarik, EasyOCR menghasilkan lebih banyak kata yang tidak dikenal kamus, atau OOV, tetapi hasil klasifikasinya tetap lebih baik daripada Tesseract-JPG. Jadi jumlah kata tidak dikenal saja belum cukup untuk memilih mesin OCR.

## Slide 7: E1, Uji McNemar

Untuk memastikan selisih tadi bukan kebetulan, kami memakai uji McNemar dengan koreksi Holm. Kolom terakhir menunjukkan pada berapa seed perbedaannya signifikan.

Tiga pasangan signifikan di semua seed: PaddleOCR mengungguli Tesseract-JPG, PaddleOCR mengungguli EasyOCR, dan QS-OCR mengungguli Tesseract-JPG. Sebaliknya, QS-OCR dan EasyOCR tidak menunjukkan perbedaan signifikan di seed mana pun.

## Slide 8: E2 dan E3, Grafik Akurasi

Grafik ini merangkum hasil utama. Garis putus-putus adalah akurasi model citra saja, yaitu 81,69 persen. Titik oranye adalah model teks saja, titik hijau adalah LATE, dan titik biru adalah CONCAT.

Semua titik oranye ada di kiri garis. Artinya teks saja masih di bawah citra. Setelah digabung, rerata LATE dan CONCAT ada di kanan garis untuk keempat OCR. Jadi teks yang lebih lemah pun tetap membantu ketika digabung dengan citra.

## Slide 9: E3, Akurasi Fusion

Ini angka lengkapnya. Hasil tertinggi adalah CONCAT dengan PaddleOCR, 86,74 persen, atau naik 5,05 poin dari citra saja.

Kolom ORACLE menunjukkan hasil jika kita selalu bisa memilih prediksi yang benar dari model teks atau citra. Ini bukan model yang bisa dipakai, melainkan gambaran ruang perbaikan yang masih tersisa.

Di bawah ada hasil Audebert sebagai rujukan, dengan fusion 87,8 persen. Hasil kami mendekati angka itu, tetapi pembagian data dan cara pelatihannya tidak sama persis. Selain itu, tabel ini memuat rerata. Pada dua percobaan, yaitu QS-OCR seed 43 dan Tesseract-JPG seed 42, CONCAT masih di bawah model citra.

## Slide 10: E3, Macro-F1 dan Perbandingan Antar-Fusion

Jumlah dokumen tiap kelas tidak seimbang, karena itu kami juga melihat macro-F1 yang memberi bobot sama untuk setiap kelas. Hasil tertinggi tetap CONCAT dengan PaddleOCR, yaitu 85,24 persen. Model citra saja memperoleh 78,80 persen.

Lalu mana yang lebih baik, LATE atau CONCAT? Belum ada pemenang tetap. Pada PaddleOCR, LATE unggul signifikan di seed 43, sedangkan CONCAT unggul di seed 44.

## Slide 11: E4, Manfaat Teks terhadap Fusion

Gain adalah kenaikan akurasi setelah teks ditambahkan ke citra. PaddleOCR memiliki model teks terbaik dan juga gain terbesar, yaitu 4,83 poin pada LATE dan 5,05 poin pada CONCAT.

Namun polanya tidak selalu searah. Model teks EasyOCR lebih lemah daripada QS-OCR, tetapi gain-nya justru lebih besar. Jadi akurasi teks saja belum cukup untuk memperkirakan manfaatnya setelah digabung dengan citra.

## Slide 12: E5, Cabang Teks per Kelas

Di sini kami melihat hasil model teks untuk tiap kelas. Email dan Resume tinggi pada semua OCR, sekitar 95 sampai 97 persen.

Perbedaan terbesar ada pada Advertisement, dari 44,52 persen dengan Tesseract-JPG sampai 62,18 persen dengan PaddleOCR. PaddleOCR juga tidak selalu terbaik. Pada kelas Note, hasilnya paling rendah, yaitu 52,86 persen.

## Slide 13: E5, Hasil Fusi per Kelas

Tabel ini menunjukkan hasil konfigurasi terbaik, CONCAT dengan PaddleOCR, khusus pada seed 42. Kolom paling kanan adalah hasil Audebert.

Advertisement mencapai F1 91,6 persen, dekat dengan 93 persen di paper. Kelas yang masih sulit adalah Scientific. Recall-nya 45,8 persen, artinya lebih dari separuh dokumen Scientific masih ditebak sebagai kelas lain.

## Slide 14: E6, Pengaruh Pengganti Teks

Pada E6 kami bertanya: apa yang terjadi jika teksnya tidak tersedia? Citra tetap dipakai, sedangkan teks diganti dengan dua cara, yaitu teks kosong dan nilai rata-rata dari data latih. Angka di tabel adalah selisih terhadap model citra saja.

Pada CONCAT, teks kosong menjatuhkan akurasi sampai 59,10 poin. Dengan nilai rata-rata, penurunannya jauh lebih kecil. Pada LATE polanya terbalik: dengan teks kosong hasilnya tetap dekat dengan model citra, sedangkan nilai rata-rata justru menjauhkannya.

Jadi besar penurunan sangat bergantung pada penggantinya. Angka ini tidak bisa langsung dibaca sebagai besarnya kontribusi teks.

## Slide 15: E6, Pengaruh Pengganti Citra

Sekarang dibalik: teks tetap dipakai dan citra diganti. Angka di tabel adalah selisih terhadap model teks saja.

Citra kosong menurunkan akurasi 11,15 sampai 34,85 poin. Dengan nilai rata-rata, hasilnya mendekati model teks, paling jauh 4,24 poin di bawahnya.

Dari dua slide ini, kesimpulannya adalah sistem multimodal perlu disiapkan untuk kasus salah satu masukan hilang, dan cara mengisinya harus disesuaikan dengan metode fusion.

## Slide 16: Konteks Penelitian Rujukan

Tabel ini menempatkan hasil kami di antara tiga paper rujukan. Audebert melaporkan 87,8 persen, Kanchi 90,30 persen, Kashyap 92 persen, dan proyek ini 86,74 persen.

Angka ini tidak bisa dibandingkan langsung. Kanchi dan Kashyap memakai model yang lebih besar, dan Kashyap melatih modelnya pada RVL-CDIP yang datanya jauh lebih banyak. Tujuan kami bukan mengejar akurasi tertinggi, melainkan mengukur pengaruh OCR pada kondisi yang sama.

## Slide 17: Kesimpulan

Untuk rumusan masalah pertama, pilihan OCR terbukti memengaruhi model teks. Selisih PaddleOCR dan Tesseract-JPG adalah 5,44 poin dan signifikan di ketiga seed.

Untuk rumusan masalah kedua, teks yang lebih kuat dapat memberi manfaat lebih besar, tetapi tidak selalu. Hasil terbaik adalah CONCAT dengan PaddleOCR, 86,74 persen. Sementara itu, EasyOCR memberi gain lebih besar daripada QS-OCR meskipun model teksnya lebih lemah.

Batasan kami adalah satu dataset, satu embedding, dan tiga seed. Pengembangan berikutnya dapat mencoba BERT, informasi posisi teks, dan dataset lain.

## Slide 18: Terima Kasih

Demikian presentasi dari kami. Terima kasih atas perhatian Bapak/Ibu. Kami siap menerima pertanyaan dan masukan.

# Jawaban Cadangan

**Mengapa hasilnya di bawah paper lain?** Data latih kami hanya 720 dokumen per seed, tanpa RVL-CDIP, dan encoder dibekukan saat melatih CONCAT. Fokus kami adalah pengaruh OCR, sehingga komponen lain dibuat tetap.

**Mengapa tidak memakai BERT?** Embedding sengaja dibuat tetap agar perubahan hasil dapat dikaitkan dengan kondisi OCR. BERT menjadi penelitian lanjutan.

**Mengapa memakai tiga seed?** Agar hasil tidak bergantung pada satu pembagian data. Model citra, misalnya, memperoleh 83,15, 83,86, dan 78,08 persen pada tiga seed.

**Mana yang disarankan, LATE atau CONCAT?** CONCAT dengan PaddleOCR memiliki rerata tertinggi, tetapi uji signifikansi tidak menunjukkan pemenang tetap. LATE lebih sederhana karena tidak perlu pelatihan tambahan.

**Apakah PaddleOCR paling akurat membaca teks?** Kami tidak mengukur akurasi transkripsi. Yang kami ukur adalah manfaat teksnya untuk klasifikasi.

Sumber angka: [[sintesis-fase-2]] dan `reports/fase2/`.

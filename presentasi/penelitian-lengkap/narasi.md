---
judul: Narasi presentasi penelitian lengkap
tipe: hasil
tahap: "14"
tanggal: 2026-11-29
status: selesai
tags: [tipe/hasil, tahap/14, modal/fusion]
terkait: ["[[peta-proyek]]", "[[limitasi-dan-lanjutan]]"]
---

# Narasi presentasi penelitian lengkap

## Slide 1 — Pengaruh Mesin OCR terhadap Pemanfaatan Modalitas Teks pada Klasifikasi Dokumen Multimodal

Selamat pagi, Bapak dan Ibu. Kami menyampaikan hasil penelitian klasifikasi dokumen multimodal dari latar belakang, penelitian acuan, metodologi, hingga evaluasi E1 sampai E6. Fokus aktual penelitian ini adalah kondisi OCR dan aturan fusion; embedding FastText dipertahankan pada seluruh eksperimen.

## Slide 2 — Latar belakang dan masalah

Klasifikasi dokumen dapat memanfaatkan citra halaman dan isi teks hasil OCR. Keduanya dapat saling melengkapi, tetapi kualitas masukan teks bergantung pada proses OCR. Karena itu, kami memeriksa pengaruh OCR pada classifier teks dan manfaatnya setelah digabungkan dengan citra.

## Slide 3 — Tiga penelitian acuan

Audebert menjadi dasar komponen teks, citra, serta evaluasi oracle. Kanchi memperkuat jalur teks dengan BERT dan HAN, sedangkan Kashyap menggunakan penggabungan keputusan melalui rata-rata logit. Dalam proyek ini kami mengadaptasi komponen dan aturan yang relevan, bukan mengklaim mereplikasi ketiga sistem secara penuh.

## Slide 4 — Gap dan posisi pengembangan

Gap yang kami gunakan adalah ruang evaluasi terhadap tiga penelitian acuan. Kami mempertahankan backbone dan pembagian data agar perbedaan OCR serta aturan penggabungan dapat dibaca lebih jelas. Analisis penggantian modalitas kemudian digunakan untuk membatasi interpretasi, bukan untuk mengklaim besarnya kontribusi kausal teks.

## Slide 5 — Rumusan masalah dan batas lingkup

Pelaporan akhir berfokus pada dua rumusan masalah yang telah memiliki hasil eksperimen. Pertama tentang perubahan kinerja teks akibat OCR, kedua tentang manfaat teks pada fusion. Rencana lama mengenai perbandingan embedding tidak dimasukkan sebagai hasil karena BERT belum dijalankan.

## Slide 6 — Dataset Tobacco3482

Tobacco3482 berisi sepuluh jenis dokumen dengan jumlah kelas yang tidak seimbang. Memo merupakan kelas terbesar dan Resume terkecil. Kami memasangkan citra dan teks berdasarkan identitas dokumen, kemudian menggunakan OA dan macro-F1 agar kinerja keseluruhan serta keseimbangan antarkelas sama-sama terlihat.

## Slide 7 — Empat kondisi OCR

QS-OCR adalah dataset keluaran Tesseract yang sudah dirilis dari TIF asli. Tiga kondisi lainnya dijalankan ulang pada JPEG yang sama. Karena itu, perbandingan ketiga OCR ulang lebih terkendali dari sisi sumber citra; perbandingan QS-OCR juga mencakup perubahan versi dan format sumber.

## Slide 8 — Pembagian data dan keadilan perbandingan

Kami mengadaptasi anggaran data Audebert, tetapi membaginya menjadi 720 latih dan 80 validasi. Nilai seed dipilih proyek untuk reproduktibilitas, bukan seed resmi paper. Audebert menyebut validasi kecil untuk tuning, sehingga kami tidak menyatakan bahwa mereka tidak memakai validasi. Perbedaan pembagian dan early stopping tetap membatasi perbandingan langsung.

## Slide 9 — Preprocessing citra dan teks

Pada jalur citra, halaman disiapkan untuk MobileNetV2 dengan resize dan normalisasi. Pada jalur teks, kami membersihkan token tanda baca dan whitespace tanpa memperbaiki ejaan. Urutan dibatasi ke 500 token lalu dipetakan menjadi embedding FastText. Kedua jalur preprocessing ini perlu dibedakan dari proses OCR.

## Slide 10 — Encoder unimodal

Cabang teks mempelajari pola dari urutan embedding menggunakan empat lapis CNN1D dan menghasilkan fitur 128 dimensi. Cabang citra menggunakan MobileNetV2 dan menghasilkan 1.280 fitur. Kedua model juga memiliki classifier sepuluh kelas yang menyediakan logit untuk LATE.

## Slide 11 — Pipeline dan dua metode fusion

Model unimodal dilatih terlebih dahulu dan checkpoint terbaiknya dipakai untuk menghasilkan fitur serta logit. CONCAT mempelajari penggabungan fitur di atas encoder beku. LATE langsung merata-ratakan logit kedua classifier. Prediksi akhirnya diambil dari kelas dengan skor terbesar.

## Slide 12 — Struktur head CONCAT

Head CONCAT menerima dua representasi yang sudah dihasilkan encoder terlatih. Hanya proyeksi citra dan head yang diperbarui. Dengan demikian, metode ini berbeda dari fusion end-to-end Audebert. Fitur latih head berasal dari dokumen yang juga melatih encoder, sehingga belum menggunakan fitur out-of-fold.

## Slide 13 — Pelatihan dan jumlah epoch

Batas maksimum TEXT adalah 100 epoch dan IMAGE serta head CONCAT 200 epoch. Namun, early stopping dengan patience 15 membuat model berhenti lebih awal. Checkpoint yang digunakan adalah yang memiliki OA validasi tertinggi. Batas maksimum yang sama dengan paper tidak berarti anggaran training aktualnya sama.

## Slide 14 — Rancangan eksperimen E1–E6

E1 sampai E6 adalah pengelompokan pelaporan hasil. E1 menguji OCR, E2 menyediakan baseline citra, dan E3 membandingkan fusion. E4 membaca manfaat gabungan, E5 memperinci kelas, sedangkan E6 menguji respons terhadap penggantian input. Jumlah konfigurasi bukan jumlah pengamatan independen karena model dan dokumen dipakai bersama.

## Slide 15 — Metrik dan cara membaca hasil

OA memberikan ukuran ketepatan keseluruhan dan macro-F1 menyeimbangkan peran sepuluh kelas. Simbol plus minus menunjukkan variasi tiga run, bukan ketidakpastian populasi yang sudah dihitung sebagai interval kepercayaan. McNemar menguji ketepatan berpasangan dengan koreksi Holm di dalam keluarga perbandingan per seed.

## Slide 16 — E1: Pengaruh OCR pada cabang teks

Pada arsitektur yang sama, PaddleOCR menghasilkan rerata OA TEXT 75,14 persen, sedangkan Tesseract-JPG 69,70 persen. Rentang 5,44 poin menunjukkan bahwa kondisi OCR memengaruhi hasil klasifikasi hilir. Ini bukan pengukuran akurasi transkripsi karena tidak ada transkripsi acuan.

## Slide 17 — E1: Konsistensi perbedaan antar-OCR

Koreksi Holm diterapkan pada enam pasangan OCR di setiap seed. Tiga pasangan memberikan perbedaan signifikan yang searah pada seluruh seed. QS-OCR terhadap EasyOCR tidak signifikan di ketiga seed, sehingga kita tidak dapat menyatakan pemisahan tegas semua kondisi hanya dari urutan rerata.

## Slide 18 — E2: Baseline citra per seed

IMAGE menghasilkan rerata OA 81,69 persen, tetapi seed 44 lebih rendah daripada dua seed lain. Perubahan kekuatan visual ini perlu dipertimbangkan ketika membandingkan aturan fusion. Kami tidak melatih ulang IMAGE untuk setiap OCR; model yang sama digunakan bersama dalam satu seed.

## Slide 19 — E3: Akurasi penggabungan

Kedua aturan memiliki rerata di atas IMAGE pada seluruh kondisi OCR. CONCAT dengan PaddleOCR menghasilkan rerata tertinggi. Oracle hanya menjadi pembanding analitis karena memerlukan label uji; hasilnya bukan sistem yang dapat langsung digunakan pada dokumen baru.

## Slide 20 — E3: Macro-F1 penggabungan

Macro-F1 memberikan bobot yang sama pada semua kelas. CONCAT PaddleOCR kembali memperoleh rerata tertinggi, tetapi keunggulan atas metode lain tetap perlu dilihat bersama pengujian berpasangan. Rerata F1 yang tinggi juga belum menjamin semua kelas membaik.

## Slide 21 — E3: LATE dan CONCAT per seed

Pada PaddleOCR, LATE unggul signifikan di seed 43 dan CONCAT unggul signifikan di seed 44. Seed 44 memang merupakan run CONCAT PaddleOCR terbaik, tetapi nilai tertinggi seluruh fusion PaddleOCR berasal dari LATE seed 43. Kita perlu membedakan pilihan konfigurasi berdasarkan rerata dengan contoh hasil satu run.

## Slide 22 — E4: Kekuatan teks dan manfaat fusion

Gain adalah OA fusion dikurangi IMAGE dan potensi adalah OA oracle dikurangi IMAGE. PaddleOCR memberikan gain terbesar, tetapi EasyOCR menunjukkan bahwa teks yang lebih akurat secara mandiri tidak selalu menghasilkan manfaat gabungan lebih besar. Pola kesalahan yang melengkapi citra juga perlu dipertimbangkan.

## Slide 23 — E5: F1 cabang teks per kelas

Pada tabel per kelas, Email dan Resume konsisten tinggi di semua kondisi. Advertisement memiliki perbedaan besar, sedangkan Note justru paling rendah dengan PaddleOCR. Kolom Audebert adalah konteks dari protokol lain, sehingga bukan perbandingan berpasangan. Nilai Form dan Note PaddleOCR telah dicocokkan kembali dengan CSV sumber.

## Slide 24 — E5: Fusi per kelas — PaddleOCR seed 42

Rincian precision dan recall yang tersimpan lengkap berasal dari CONCAT PaddleOCR seed 42, bukan karena seed ini terbaik. Scientific mempunyai precision tinggi tetapi recall rendah, sehingga banyak anggota kelasnya terlewat. Laporan lengkap seed 43 dan 44 masih diperlukan untuk rerata precision dan recall per kelas.

## Slide 25 — Perbandingan agregat dengan Audebert

Istilah fase awal dan fase berikutnya menunjukkan pengembangan proyek, bukan tahapan Audebert. Kami menuliskannya sebagai end-to-end awal dan eksperimen encoder beku agar jelas. Hasil PaddleOCR mendekati OA fusion paper, tetapi belum dapat dibandingkan sebagai replikasi identik karena split, checkpoint, dan training berbeda.

## Slide 26 — Konteks hasil pada tiga penelitian acuan

Ketiga paper memberi konteks posisi hasil, tetapi backbone dan data pelatihannya berbeda. Kanchi dan Kashyap bukan baseline yang kami jalankan ulang. Karena itu, kontribusi proyek ditekankan pada evaluasi OCR dan sensitivitas fusion dalam protokol bersama, bukan klaim mengalahkan seluruh acuan.

## Slide 27 — E6: Dua saklar informasi modalitas

Ilustrasi saklar membedakan input lengkap, teks diganti, dan citra diganti. Pada pengujian sebenarnya, kami tidak mencabut cabang jaringan. Kami memasukkan pengganti tetap pada salah satu modalitas, sedangkan modalitas lain tetap berasal dari dokumen asli. Hasil dibandingkan dengan classifier unimodal yang masih tersedia.

## Slide 28 — E6: Apa yang dimaksud rerata latih?

Setiap dokumen latih menghasilkan 128 angka fitur teks. Nilai pada posisi pertama dirata-ratakan dari semua dokumen, lalu dilakukan hal yang sama hingga posisi ke-128. Satu vektor hasil ini menggantikan fitur teks seluruh dokumen uji pada kondisi dan seed yang sama. Pada LATE, yang dirata-ratakan adalah sepuluh logit, bukan fitur.

## Slide 29 — E6: Pengganti teks pada CONCAT

Pada CONCAT, penggantian teks kosong dapat menurunkan akurasi jauh di bawah model citra saja. Rerata fitur latih mengurangi penurunan tersebut, tetapi tidak selalu menghilangkannya. Karena pilihan pengganti sangat memengaruhi hasil, penurunan awal tidak dapat langsung disebut besarnya kontribusi teks.

## Slide 30 — E6: Pengganti teks pada LATE

Pada LATE, menggunakan rerata logit justru lebih merugikan daripada keluaran dari teks kosong. Vektor logit tetap dapat membawa kecenderungan kelas dan mengubah keputusan tanpa informasi teks khusus dokumen. Jadi, pengganti rerata tidak selalu lebih netral.

## Slide 31 — E6: Saat informasi citra diganti

Ketika citra diganti, TEXT menjadi baseline pembanding karena teks asli masih tersedia. Rerata fitur atau logit citra membawa hasil lebih dekat ke baseline tersebut dibandingkan pengganti kosong. Hasil ini memperkuat kebutuhan membaca ablasi bersama definisi pengganti dan modalitas yang masih ada.

## Slide 32 — E6: Diagnosis lonjakan prediksi Note

Pada QS-OCR dan Tesseract-JPG, sebagian besar dokumen berubah diprediksi sebagai Note ketika teks diganti kosong. Diagnosis dilakukan dengan melatih ulang head tanpa contoh teks kosong. Bias tidak hilang secara konsisten, sehingga penjelasan bahwa head hanya meniru contoh kosong belum didukung. Pengujian ini tidak mengubah training encoder.

## Slide 33 — Kesimpulan setiap eksperimen

Enam eksperimen memberi jawaban yang saling melengkapi. OCR mengubah classifier teks, fusion memberi manfaat rerata, dan hasil per kelas menunjukkan keuntungan yang tidak merata. Penggantian modalitas kemudian menunjukkan mengapa satu angka penurunan belum cukup untuk menjelaskan kontribusi teks atau citra.

## Slide 34 — Jawaban rumusan masalah

Rumusan masalah pertama dijawab oleh perbedaan kinerja dan uji berpasangan antar-OCR. Rumusan masalah kedua memperoleh jawaban bersyarat: konfigurasi teks terbaik memberi gain tertinggi, tetapi urutan kondisi lain tidak monoton. Karena itu, pemilihan OCR perlu mengevaluasi teks dan fusion sekaligus.

## Slide 35 — Keterbatasan dan pekerjaan lanjutan

Keterbatasan terpenting adalah generalisasi satu dataset dan protokol yang belum identik dengan Audebert. Kami juga belum memiliki transkripsi acuan, fitur out-of-fold, dan laporan kelas fusion lengkap pada tiga seed. Pekerjaan ini dibedakan dari hasil yang sudah ada agar naskah tidak mengklaim eksperimen yang belum dilakukan.

## Slide 36 — Referensi utama

Tiga referensi pertama menjadi landasan utama penelitian. FastText dan MobileNetV2 dirujuk melalui paper pembentuknya. Daftar pustaka lengkap, termasuk evaluasi statistik dan risiko shortcut benchmark, tersedia dalam artikel LaTeX.

## Slide 37 — Terima kasih

Demikian penelitian yang kami sampaikan. Pemilihan OCR berpengaruh pada klasifikasi teks, tetapi keuntungan fusion juga ditentukan oleh komplementaritas dan aturan penggabungan. Terima kasih atas perhatian serta masukan Bapak dan Ibu.

Catatan proyek: [[peta-proyek]] dan [[limitasi-dan-lanjutan]].

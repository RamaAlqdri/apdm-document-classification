# Narasi presentasi progress eksperimen APDM

## Slide 1 · Judul

Selamat pagi/siang, Bapak dan Ibu. Kami dari Kelompok 2 akan menyampaikan perkembangan penelitian kami tentang pengaruh mesin OCR terhadap pemanfaatan modalitas teks pada klasifikasi dokumen multimodal. Dalam penelitian ini, model melihat citra halaman dan membaca teks yang diekstrak dari halaman tersebut.

Pertanyaan yang mendorong eksperimen ini adalah apa yang terjadi pada prediksi ketika sumber teks OCR diganti. Kami akan menjelaskan apa yang dibuat sama pada setiap percobaan, lalu menunjukkan hasil cabang teks dan apa yang berubah setelah teks digabung dengan citra.

## Slide 2 · Rumusan masalah dan bukti yang diperlukan

Tiga paper yang kami tinjau, yaitu Audebert, Kanchi, dan Kashyap, memberi dasar untuk membangun model teks dan citra. Dari ketiganya, masih ada pertanyaan yang bisa kami uji dengan rancangan yang lebih terkontrol. Kalau model dan pembagian dokumennya dibuat sama, seberapa besar pilihan OCR mengubah kinerja cabang teks? Untuk menjawabnya, kami membandingkan empat kondisi OCR dengan arsitektur TEXT yang sama.

Pertanyaan kedua muncul setelah hasil cabang teks diketahui. Kalau suatu OCR menghasilkan TEXT yang lebih akurat, apakah tambahan manfaatnya juga lebih besar ketika teks itu digabung dengan citra? Kami memakai IMAGE sebagai titik awal, lalu melihat kenaikan akurasi pada dua metode fusi. Oracle memberi konteks tentang seberapa sering salah satu dari dua model unimodal sudah membuat prediksi yang benar.

## Slide 3 · Spesifikasi data dan preprocessing

Kami menggunakan Tobacco3482 yang berisi 3.482 dokumen dari sepuluh kelas. Untuk setiap seed, ada 720 dokumen latih, 80 validasi, dan 2.682 uji. Di dalam satu seed, semua kondisi memakai pembagian yang sama. Tesseract 5.4, EasyOCR 1.7.2, dan PaddleOCR 3.7.0 membaca citra JPG yang sama. QS-OCR kami pakai sebagai acuan eksternal dari Tesseract 4 beta pada TIF asli, sehingga perbandingannya juga mencakup perbedaan sumber citra dan versi OCR.

Untuk cabang citra, halaman diubah ke grayscale, disalin menjadi tiga kanal, di-*resize* ke 384 kali 384 piksel, lalu dinormalisasi dengan statistik ImageNet. Di cabang teks, spaCy memecah keluaran OCR menjadi token. Kami membuang token tanda baca dan spasi, lalu menyeragamkan panjang masukan menjadi 500 token dengan pemotongan atau padding. Setiap token mendapat vektor FastText 300 dimensi. Kapitalisasi, angka, *stopword*, dan salah eja dari OCR tetap dipertahankan.

## Slide 4 · Pipeline dan dua metode fusion

Kedua cabang menghasilkan dua keluaran yang bisa dipakai untuk fusi. MobileNetV2 menghasilkan 1.280 fitur citra, sedangkan CNN1D menghasilkan 128 fitur teks. Masing-masing cabang juga menghasilkan sepuluh logit, yaitu skor sebelum pemilihan kelas akhir. Pada CONCAT, fitur citra diproyeksikan ke 128 dimensi dan disambung dengan fitur teks. Vektor gabungan 256 dimensi ini masuk ke *head* yang menghasilkan sepuluh logit.

Pada LATE, kami memakai sepuluh logit dari masing-masing model unimodal. Skor dari kedua cabang dirata-ratakan untuk setiap kelas, lalu model memilih skor tertinggi. Kedua metode memakai model unimodal yang sama untuk kondisi OCR dan seed yang sama. Dengan demikian, kami bisa membandingkan penggabungan pada tingkat fitur dan pada tingkat skor tanpa mengganti encoder.

## Slide 5 · Spesifikasi model dan pelatihan

Cabang TEXT memakai FastText yang bobotnya dibekukan dan CNN1D empat lapis dengan 512 kanal dan ukuran kernel 12. *Pooling* merangkum keluaran konvolusi menjadi representasi yang diteruskan ke fitur akhir 128 dimensi. Pada cabang IMAGE, MobileNetV2 dengan bobot awal ImageNet dilatih pada data proyek. Setelah pelatihan unimodal selesai, kami membekukan kedua encoder dan melatih proyeksi citra beserta *head* CONCAT. *Head* ini memakai lapisan 256 unit, BatchNorm, ReLU, dropout 0,5, dan lapisan keluaran sepuluh kelas.

Kami memakai SGD dengan *learning rate* 0,01, momentum 0,9, dan *cross-entropy*. Batas pelatihan adalah 100 epoch untuk TEXT dan 200 epoch untuk IMAGE serta *head* CONCAT. Kami menyimpan *checkpoint* dengan OA validasi tertinggi dan menghentikan pelatihan setelah 15 epoch tanpa perbaikan. Batch target 40 dipecah menjadi *micro-batch* delapan dengan akumulasi gradien. Statistik BatchNorm tetap dihitung per *micro-batch*, dan pelatihan di CUDA memakai *mixed precision*.

## Slide 6 · Rancangan eksperimen untuk menjawab RM

E1 langsung menjawab rumusan masalah pertama. Kami mengganti kondisi OCR sambil mempertahankan arsitektur TEXT dan pembagian data, kemudian melihat OA, macro-F1, dan perbedaan prediksi antar-OCR. Untuk pertanyaan kedua, E2 menyediakan baseline IMAGE, E3 membandingkan CONCAT dengan LATE, dan E4 memeriksa apakah kinerja TEXT yang lebih tinggi diikuti kenaikan akurasi fusi yang lebih besar.

Empat kondisi OCR dengan tiga seed menghasilkan 12 model TEXT. Model IMAGE cukup dilatih sekali per seed, jadi ada tiga model citra yang dipakai bersama. Kami melatih 12 *head* CONCAT dan menghitung 12 keluaran LATE dari model yang sudah ada. Totalnya 24 evaluasi fusi. Dalam setiap seed, semuanya diuji pada dokumen yang sama sehingga prediksinya dapat dibandingkan secara berpasangan.

## Slide 7 · Metode pembanding dari penelitian terdahulu

Dari Audebert, kami mengambil pasangan FastText plus CNN1D untuk teks, MobileNetV2 untuk citra, dan pola penggabungan fitur pada CONCAT. Kami mengadaptasi cara melatih fusi. Encoder citra dan teks dilatih lebih dulu, lalu dibekukan saat proyeksi dan *head* CONCAT dilatih. Pada Audebert, fusi dilatih secara *end-to-end*.

Dari Kashyap, kami memakai aturan rata-rata logit dengan bobot yang sama untuk kedua cabang. Arsitektur yang menghasilkan logit tetap arsitektur proyek. BERT dan HAN dari Kanchi kami bahas sebagai acuan representasi teks. Perbandingan hasil di sini memakai implementasi yang benar-benar diuji pada split proyek, sementara angka pada paper membantu menjelaskan konteks tiap metode.

## Slide 8 · E1 pengaruh OCR terhadap cabang teks

Perbedaan OCR sudah terlihat sebelum kami menggabungkan teks dan citra. Pada model TEXT, Tesseract-JPG memperoleh akurasi rata-rata 69,70 persen dan PaddleOCR mencapai 75,14 persen. Selisihnya 5,44 poin persentase. PaddleOCR juga unggul pada ketiga seed untuk pasangan tersebut, dan perbedaan prediksinya signifikan menurut uji McNemar setelah koreksi Holm.

Ada hasil lain yang membantu membaca angka ini. EasyOCR mempunyai proporsi kata di luar kosakata, atau OOV, yang lebih tinggi daripada Tesseract-JPG, tetapi akurasi klasifikasinya tetap lebih baik. Jadi ukuran OOV saja kurang cukup untuk menilai seberapa berguna teks bagi classifier. Dengan arsitektur FastText dan CNN1D yang kami gunakan, pemilihan OCR memang mengubah hasil cabang teks.

## Slide 9 · E2–E3 baseline citra dan akurasi fusion

Baseline IMAGE menghasilkan akurasi rata-rata 81,69 persen. Angka acuannya sama untuk semua kondisi OCR karena kami memakai ulang model citra di dalam setiap seed. Jika dirata-ratakan, CONCAT dan LATE sama-sama melampaui IMAGE pada keempat kondisi. Hasil fusi tertinggi diperoleh CONCAT dengan PaddleOCR, yaitu 86,74 persen atau 5,05 poin di atas baseline citra.

Rerata itu menyembunyikan dua pengecualian. CONCAT berada di bawah IMAGE pada QS-OCR seed 43 dan Tesseract-JPG seed 42. Kolom oracle membantu membaca potensi yang masih tersedia. Untuk setiap dokumen, oracle diberi label benar dan dapat memilih prediksi yang tepat jika salah satu model unimodal benar. Untuk PaddleOCR, acuan ini mencapai 90,79 persen.

## Slide 10 · E3 macro-F1 dan perbandingan antar-fusion

Karena jumlah dokumen tiap kelas berbeda, kami juga melihat macro-F1 yang memberi bobot sama pada setiap kelas. IMAGE mencapai rata-rata 78,80 persen. CONCAT dengan PaddleOCR menghasilkan macro-F1 tertinggi di antara metode fusi yang diuji, yaitu 85,24 persen. Setelah membaca rerata itu, kami memeriksa apakah arah perbedaan antara CONCAT dan LATE bertahan ketika seed berubah.

Tabel bawah merangkum uji McNemar terhadap prediksi benar atau salah pada dokumen uji yang sama. Nilai *p* dikoreksi dengan Holm untuk empat kondisi OCR di setiap seed. Sebagai contoh, pada PaddleOCR, perbedaan pada seed 42 tidak signifikan, LATE unggul pada seed 43, dan CONCAT unggul pada seed 44. Jadi hasil terbaik pada rerata perlu dibaca bersama variasi antar-seed.

## Slide 11 · E4 manfaat teks terhadap fusion

Di sini kami menghitung *gain* sebagai akurasi fusi dikurangi akurasi IMAGE. Nilainya dalam poin persentase. Kami juga menghitung potensi sebagai akurasi oracle dikurangi akurasi IMAGE. Jika Tesseract-JPG dibandingkan dengan PaddleOCR, kenaikan akurasi TEXT diikuti kenaikan *gain* pada kedua aturan fusi.

Polanya berubah saat EasyOCR dibandingkan dengan QS-OCR. TEXT EasyOCR lebih rendah, 71,55 persen dibanding 72,66 persen, tetapi *gain* CONCAT-nya lebih tinggi, 3,98 poin dibanding 1,47 poin. Dua kondisi ini menunjukkan mengapa kami perlu melihat bagaimana kesalahan teks dan citra saling melengkapi. *Gain* mengukur manfaat pada prediksi gabungan dibanding IMAGE. Cara model bergantung pada masukan teks memerlukan uji sensitivitas tersendiri.

## Slide 12 · Jawaban rumusan masalah dan batas kesimpulan

Untuk rumusan masalah pertama, kondisi OCR memengaruhi kinerja TEXT pada eksperimen kami. Selisih akurasi terbesar mencapai 5,44 poin persentase. Untuk rumusan masalah kedua, cabang teks yang lebih kuat dapat memberi kenaikan fusi lebih besar, seperti pada perbandingan Tesseract-JPG dengan PaddleOCR. Contoh EasyOCR dan QS-OCR menunjukkan bahwa hubungan itu tidak selalu searah. Perbandingan CONCAT dengan LATE juga berubah menurut kondisi dan seed.

Kesimpulan ini berlaku untuk Tobacco3482, arsitektur yang kami pakai, dan tiga seed. Angka klasifikasi mengukur kegunaan teks untuk menebak kelas dokumen, sementara akurasi transkripsi perlu diukur terhadap teks acuan. Jika kontribusi teks dinilai dengan uji *missing modality*, cara mengganti masukan perlu diperhitungkan. Masukan kosong dapat menghasilkan representasi yang menyimpang dari data yang dilihat model saat pelatihan.

## Slide 13 · Referensi dan sumber hasil

Tiga rujukan utama kami adalah Audebert untuk baseline dan fusi fitur, Kashyap untuk rata-rata logit, serta Kanchi untuk konteks representasi teks. Hasil kelompok yang ditampilkan berasal dari keluaran eksperimen per seed. Angka OA, macro-F1, dan hasil McNemar pada slide dapat ditelusuri kembali ke berkas evaluasi proyek.

Perbandingan ini memberi jawaban untuk dua pertanyaan yang kami ajukan tentang OCR dan manfaat fusi. Kami siap membahas lebih lanjut pilihan pembanding, cara membaca hasil antar-seed, dan batas interpretasinya. Terima kasih, Bapak dan Ibu.

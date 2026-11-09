---
judul: Narasi presentasi progress lanjutan APDM
tipe: referensi
tahap: "13"
tanggal: 2026-11-10
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Narasi Presentasi Progress Lanjutan APDM

Narasi mengikuti 12 slide pada `main.pdf`. Perkiraan penyampaian 10–12 menit. Bagian jawaban pertanyaan di akhir merupakan cadangan, bukan materi yang harus dibacakan. Dasar hasil: [[sintesis-fase-2]]. Indeks proyek: [[peta-proyek]].

## Slide 1 — Judul

Selamat pagi/siang, Bapak/Ibu. Kami dari kelompok dua akan menyampaikan perkembangan penelitian mengenai pengaruh mesin OCR terhadap pemanfaatan modalitas teks pada klasifikasi dokumen multimodal.

Pada pertemuan sebelumnya, kami mendapat masukan untuk merangkum gap dari ketiga paper, memperjelas posisi eksplorasi OCR, serta merinci pipeline dan bagian fully connected atau FC yang digunakan. Presentasi ini menindaklanjuti masukan tersebut. Kami juga menambahkan hasil klasifikasi cabang teks sebagai kemajuan dari eksplorasi keluaran OCR yang sebelumnya sudah disampaikan.

## Slide 2 — Gap Penelitian: OCR dan Model Teks

Kami meninjau kembali tiga penelitian, yaitu Audebert, Kanchi, dan Kashyap, untuk melihat pertanyaan yang belum mereka jawab.

Audebert menggunakan Tesseract bersama FastText dan CNN satu dimensi. Penelitian ini sudah menunjukkan manfaat penggabungan citra dan teks, termasuk melalui analisis per kelas dan oracle. Namun, mesin OCR belum divariasikan, sehingga pengaruh pergantian OCR belum diketahui.

Kanchi menggunakan Tesseract empat, kemudian memakai BERT dan hierarchical attention network. Karena representasi dan model teksnya juga berubah, hasil antarpaper belum dapat menjelaskan pengaruh OCR secara terpisah. Kinerja klasifikasi cabang teks tersendiri juga tidak dilaporkan.

Kashyap menggunakan OCR komersial yang namanya tidak disebutkan. Kondisi ini membatasi kemampuan untuk mengulang proses ekstraksi teks dan menilai sensitivitas hasil terhadap pilihan OCR.

Dari ketiganya, gap yang paling sesuai dengan proyek kami adalah pengaruh pilihan OCR yang belum diisolasi pada kondisi model dan data yang sama. Pernyataan ini dibatasi pada tiga paper yang kami tinjau.

## Slide 3 — Gap Penelitian: Evaluasi dan Arah Pengembangan

Selain gap OCR, terdapat keterbatasan evaluasi dan beberapa peluang pengembangan lain.

Pada Audebert, hasil tiga percobaan dilaporkan sebagai rerata tanpa simpangan baku. Detail pembagian Tobacco3482 juga terbatas. Pengujian pada foto dokumen dan kondisi pengambilan yang beragam masih menjadi arah pengembangan.

Pada Kanchi, pelaporan hasil cabang teks dan ablasi embedding belum lengkap. Metrik klasifikasi terutama berupa akurasi, sehingga evaluasi menggunakan macro-F1 dan hasil per kelas dapat memperjelas perilaku model pada data yang tidak seimbang.

Pada Kashyap, fusion memakai rata-rata logit dengan bobot tetap. Penggunaan bobot adaptif dan representasi yang lebih tahan terhadap degradasi OCR menjadi peluang lanjutan. Protokol datanya juga berbeda dari dua paper lain, sehingga angka antarpaper tidak bisa dibandingkan secara langsung.

Ketiga penelitian juga belum memasukkan koordinat dua dimensi teks sebagai masukan eksplisit. Namun, daftar ini merupakan pilihan arah pengembangan. Untuk tahap sekarang, kami memilih OCR sebagai fokus dan mempertahankan komponen model lainnya.

## Slide 4 — Fokus Pengembangan dan Rumusan Masalah

Berdasarkan sintesis tersebut, kami memfokuskan penelitian pada dua pertanyaan.

Pertama, seberapa besar pilihan kondisi OCR mengubah kinerja cabang teks pada Tobacco3482? Kedua, apakah cabang teks yang lebih kuat memberi manfaat lebih besar ketika digabung dengan citra?

Untuk menguji pertanyaan tersebut, kami mengontrol representasi FastText, arsitektur CNN satu dimensi, backbone MobileNetV2, preprocessing, struktur FC, dan pembagian data. Arsitektur yang sama tetap dilatih pada teks masing-masing kondisi OCR, sehingga bobot hasil pelatihannya tidak harus sama.

Pada presentasi ini, kami menjelaskan rancangan tersebut dan menyajikan hasil cabang teks. Pembahasan hasil fusion kami pisahkan agar bukti untuk masing-masing pertanyaan dapat dijelaskan secara bertahap.

## Slide 5 — Kondisi OCR dan Pembagian Data

Perbandingan kami mencakup empat kondisi keluaran OCR, tetapi berasal dari tiga keluarga mesin.

QS-OCR merupakan teks acuan yang dirilis penulis Audebert. Teks tersebut dihasilkan menggunakan Tesseract empat dari citra TIF asli. Sementara itu, Tesseract versi lima, EasyOCR, dan PaddleOCR kami jalankan pada citra JPG proyek yang sama.

Perbedaan asal ini perlu diperhatikan. Perbandingan tiga mesin pada JPG menggunakan sumber citra yang sama. Namun, perbandingan dengan QS-OCR juga melibatkan perbedaan versi mesin dan sumber citra, sehingga hasilnya tidak dapat ditafsirkan semata-mata sebagai efek mesin.

Dataset berisi 3.482 dokumen dan sepuluh kelas. Setiap seed membagi data menjadi 720 dokumen latih, 80 validasi, dan 2.682 uji. Pembagian dilakukan secara acak terstratifikasi untuk menjaga proporsi kelas, dengan seed 42, 43, dan 44. Dalam setiap seed, seluruh kondisi memakai indeks yang sama.

Protokol ini mengadaptasi anggaran 800 dokumen pengembangan dari Audebert. Namun, split acak terstratifikasi dan pemisahan validasi merupakan adaptasi proyek, bukan penerapan k-fold yang identik dengan paper.

## Slide 6 — Pipeline Klasifikasi yang Diajukan

Pipeline memiliki cabang citra dan cabang teks.

Pada cabang citra, halaman JPG melalui preprocessing, kemudian masuk ke MobileNetV2 untuk menghasilkan vektor fitur berdimensi 1.280.

Pada cabang teks, tiga mesin membaca citra JPG, sedangkan QS-OCR masuk sebagai teks acuan yang dipasangkan berdasarkan ID dokumen. Teks melalui tokenisasi, penyeragaman panjang, dan pemetaan FastText. CNN satu dimensi kemudian menghasilkan fitur teks berdimensi 128.

Untuk CONCAT, fitur citra diproyeksikan menjadi 128 dimensi, lalu digabung dengan fitur teks. Hasil konkatenasi sepanjang 256 dimensi masuk ke head klasifikasi untuk menghasilkan prediksi sepuluh kelas.

Secara keseluruhan, proyek memiliki dua pembanding fusion: intermediate fusion berupa CONCAT dan late fusion berupa rata-rata logit. Diagram ini memperinci CONCAT sebagai jalur acuan. Perbandingan hasil kedua metode akan dibahas terpisah.

Mekanisme pelatihan CONCAT kami berbeda dari end-to-end pada Audebert. Model citra dan teks dilatih terlebih dahulu sebagai unimodal. Setelah itu, encoder dibekukan dan bagian proyeksi serta head fusion dilatih pada fitur data latih. Data validasi digunakan untuk memilih checkpoint.

## Slide 7 — Preprocessing Citra dan Teks

Pada citra, preprocessing mencakup konversi ke grayscale, duplikasi menjadi tiga kanal, dan resize langsung ke ukuran 384 kali 384 tanpa padding. Selanjutnya, citra dikonversi menjadi tensor dan dinormalisasi menggunakan statistik ImageNet. Transformasi yang sama digunakan pada data latih, validasi, dan uji.

Pada teks, kami melakukan tokenisasi menggunakan spaCy, kemudian membuang token tanda baca dan whitespace. Panjang masukan dibatasi pada 500 token pertama. Dokumen yang lebih pendek mendapat zero-padding.

Kami mempertahankan kapitalisasi, angka, stopword, dan salah eja dari OCR. Tidak ada stemming, lemmatization, atau koreksi ejaan tambahan. Dengan begitu, perbandingan tidak sekaligus melibatkan perubahan strategi pembersihan teks.

Setiap token kemudian dipetakan ke vektor FastText sepanjang 300 dimensi. Langkah ini merupakan pembentukan representasi fitur. FastText memakai informasi subword untuk menghasilkan vektor bagi kata yang tidak ada dalam kosakata, tetapi tidak otomatis memperbaiki teks OCR.

Resize 384 kali 384 tadi berlaku untuk masukan classifier citra. Citra tidak melalui resize tersebut sebagai langkah bersama sebelum OCR.

## Slide 8 — Struktur FC dan Mekanisme Pelatihan

Bagian ini memperjelas fully connected yang digunakan setelah ekstraksi fitur.

Fitur citra sepanjang 1.280 dimensi diproyeksikan menjadi 128 dimensi. Fitur tersebut dikonkatenasi dengan 128 dimensi fitur teks, sehingga menghasilkan vektor sepanjang 256 dimensi.

Vektor gabungan masuk ke lapisan FC dengan 256 keluaran, diikuti BatchNorm, ReLU, dan dropout sebesar 0,5. Lapisan terakhir menghasilkan sepuluh logit kelas. Kelas prediksi dipilih dari nilai tertinggi.

Yang kami pertahankan pada seluruh kondisi OCR adalah struktur proyeksi dan head ini. Bobotnya tetap dilatih. Bagian yang dibekukan saat pelatihan fusion adalah encoder citra dan teks yang sebelumnya sudah dilatih secara unimodal.

Pola penggabungan fitur mengadaptasi Audebert. Namun, lebar head 256 merupakan keputusan implementasi proyek, dan cara pelatihannya berbeda dari end-to-end pada paper. Mempertahankan struktur ini membantu kami menilai pengaruh OCR tanpa sekaligus mengganti classifier.

## Slide 9 — Eksplorasi OCR: Ringkasan dan Pembacaan

Slide ini merangkum eksplorasi yang sebelumnya sudah disampaikan, dengan penekanan pada cara membaca hasilnya.

Median jumlah kata relatif dekat, yaitu sekitar 157 hingga 162 kata per halaman. Jadi, perbedaan keluaran tidak cukup dijelaskan hanya dari panjang teks.

PaddleOCR menghasilkan proporsi halaman tanpa kata alfabetik paling kecil. EasyOCR juga menghasilkan lebih sedikit halaman kosong daripada Tesseract-JPG, tetapi memiliki proporsi OOV median tertinggi.

Hal tersebut menunjukkan bahwa setiap indikator menangkap aspek yang berbeda. Lebih sedikit halaman kosong belum tentu berarti seluruh kata terbaca dengan benar. OOV tinggi juga tidak otomatis berarti teks tidak berguna untuk klasifikasi, karena nama diri, singkatan, atau istilah khusus dapat berada di luar kosakata.

Karena tidak ada transkripsi acuan pada evaluasi ini, statistik tersebut merupakan proksi. Untuk melihat kegunaannya pada tugas penelitian, kami melanjutkan ke evaluasi model TEXT.

## Slide 10 — Hasil Klasifikasi Teks pada Empat Kondisi OCR

Ini merupakan kemajuan hasil yang kami tambahkan pada presentasi sekarang.

Dengan FastText, CNN satu dimensi, dan pembagian data yang dikontrol, rerata akurasi QS-OCR mencapai 72,66 persen. Tesseract-JPG mencapai 69,70 persen, EasyOCR 71,55 persen, dan PaddleOCR 75,14 persen.

Selisih antara PaddleOCR dan Tesseract-JPG mencapai 5,44 poin persentase. Urutan macro-F1 juga sama, dengan PaddleOCR memperoleh hasil tertinggi. Macro-F1 memberi bobot yang sama kepada setiap kelas, sehingga melengkapi akurasi pada dataset yang jumlah anggotanya tidak seimbang.

Temuan lainnya adalah EasyOCR menghasilkan klasifikasi lebih baik daripada Tesseract-JPG meskipun OOV mediannya lebih tinggi. Artinya, indikator OOV saja belum cukup untuk memilih OCR berdasarkan kegunaan klasifikasinya.

Untuk pasangan PaddleOCR dan Tesseract-JPG, perbedaan ketepatan prediksi signifikan pada ketiga seed setelah koreksi Holm menggunakan uji McNemar. Klaim ini khusus untuk pasangan tersebut, bukan berarti semua pasangan OCR berbeda signifikan.

Angka plus-minus pada tabel merupakan simpangan baku populasi dari tiga seed, bukan interval kepercayaan. Kesimpulan ini juga terbatas pada FastText dan CNN satu dimensi yang kami gunakan.

## Slide 11 — Ringkasan Progress dan Pembahasan Berikutnya

Pada tahap ini, kami sudah merangkum gap ketiga paper dan memilih pengaruh OCR sebagai fokus pengembangan. Kami juga memperjelas asal data OCR, preprocessing, split, struktur FC, dan urutan pelatihan.

Kemajuan hasil yang ditambahkan adalah evaluasi cabang teks pada tiga seed. Hasilnya menunjukkan bahwa pilihan OCR berkaitan dengan perbedaan kinerja klasifikasi hingga 5,44 poin persentase. Statistik keluaran OCR saja belum menjelaskan seluruh perbedaan tersebut.

Pembahasan berikutnya adalah hasil fusion terhadap baseline IMAGE dan TEXT, untuk melihat apakah manfaat dari teks OCR tersebut terbawa ke klasifikasi multimodal.

Pada presentasi ini kami belum menyimpulkan besarnya pemanfaatan teks oleh fusion. Hasil TEXT menunjukkan kekuatan cabang teks, sedangkan manfaat penggabungannya perlu dibaca dari evaluasi model gabungan.

## Slide 12 — Referensi dan Sumber Hasil

Tiga referensi utama yang menjadi dasar pembahasan adalah Audebert, Kanchi, dan Kashyap. Audebert menjadi dasar pola penggabungan fitur, Kanchi memberi pembanding representasi teks, dan Kashyap memberi pembanding late fusion.

Seluruh hasil kelompok yang kami tampilkan berasal dari eksekusi pipeline proyek dan tersimpan dalam laporan hasil. Demikian perkembangan yang kami sampaikan. Terima kasih, Bapak/Ibu. Kami siap menerima masukan dan pertanyaan.

# Jawaban Cadangan untuk Tanya Jawab

## Apakah hanya menggunakan intermediate fusion dari Audebert?

Proyek memiliki CONCAT pada tingkat fitur dan LATE pada tingkat keputusan. CONCAT menggabungkan fitur sebelum klasifikasi akhir. LATE merata-ratakan sepuluh logit dari masing-masing model unimodal. Presentasi ini memperinci CONCAT, sedangkan perbandingan hasil fusion dibahas terpisah. Oracle merupakan batas atas evaluasi, bukan metode prediksi yang digunakan pada dokumen baru.

## Mengapa FC tidak diganti?

Fokus perbandingan saat ini adalah kondisi OCR. Struktur FC dipertahankan agar perubahan hasil tidak sekaligus berasal dari perubahan classifier. Mengganti FC akan menjadi faktor eksperimen tambahan. Struktur yang sama tetap memiliki bobot yang dilatih untuk masing-masing kondisi.

## Apakah empat OCR berarti empat mesin berbeda?

Lebih tepat disebut empat kondisi keluaran dari tiga keluarga mesin. QS-OCR dan Tesseract-JPG sama-sama berasal dari Tesseract, tetapi berbeda versi serta sumber citranya.

## Apakah PaddleOCR terbukti paling akurat membaca teks?

Yang terbukti pada eksperimen ini adalah teks PaddleOCR menghasilkan kinerja klasifikasi tertinggi pada model yang digunakan. Kami belum mengukur akurasi transkripsi atau CER karena tidak menggunakan transkripsi acuan.

## Apakah fusion dan analisis lain belum dijalankan?

Eksperimen fusion dan beberapa evaluasi lanjutan sudah tersedia dalam proyek. Pada pertemuan ini kami membatasi pembahasan pada kejelasan rancangan dan hasil cabang teks. Hasil berikutnya akan disampaikan beserta interpretasinya secara bertahap.

## Apakah semua gap dalam tabel akan dikerjakan?

Tidak. Tabel memetakan pilihan pengembangan dari tiga paper. Fokus sekarang adalah OCR dengan komponen lain dikontrol. BERT, tata letak, dan pembobotan fusion adaptif merupakan arah terpisah yang tidak menjadi tambahan pekerjaan pada tahap ini.

## Mengapa split tidak sama dengan Audebert?

Audebert menyebut 800 dokumen latih dan evaluasi k-fold, tetapi detail fold terbatas. Proyek menggunakan tiga split acak terstratifikasi yang eksplisit. Jatah 800 dokumen pengembangan dibagi menjadi 720 latih dan 80 validasi untuk memilih checkpoint. Perbedaan tersebut dicatat sebagai adaptasi dan membatasi perbandingan langsung dengan angka paper.

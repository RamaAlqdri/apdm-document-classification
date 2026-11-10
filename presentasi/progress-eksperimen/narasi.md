---
judul: Narasi progress metodologi dan eksperimen APDM
tipe: referensi
tahap: "13"
tanggal: 2026-11-10
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Narasi Presentasi Metodologi dan Eksperimen

Mengikuti 13 slide pada `presentasi.pdf`. Perkiraan 12–15 menit. Narasi memprioritaskan penjelasan metode dan hubungan eksperimen dengan rumusan masalah. Dasar hasil ada pada [[sintesis-fase-2]], dengan indeks [[peta-proyek]]. Jawaban cadangan tidak perlu dibacakan seluruhnya.

## Slide 1 — Judul

Selamat pagi/siang, Bapak/Ibu. Kami dari kelompok dua akan menyampaikan perkembangan penelitian mengenai pengaruh mesin OCR terhadap pemanfaatan modalitas teks pada klasifikasi dokumen multimodal.

Presentasi ini menindaklanjuti masukan tentang spesifikasi metodologi, rancangan eksperimen, serta metode pembanding. Kami memperjelas eksperimen yang digunakan untuk menjawab setiap rumusan masalah, kemudian melanjutkan hasil cabang teks dengan evaluasi dua metode fusion yang sudah tersedia dalam proyek.

## Slide 2 — Rumusan Masalah dan Bukti yang Diperlukan

Dasar pengembangan kami tetap sama. Ketiga paper rujukan belum mengisolasi pengaruh pilihan OCR pada model dan pembagian data yang sama. Karena itu, kami membatasi pembahasan pada dua pertanyaan yang sebelumnya sudah disampaikan.

Pertama, seberapa besar kondisi OCR mengubah kinerja cabang teks? Untuk menjawabnya, model teks dibandingkan pada empat kondisi OCR dengan arsitektur dan split yang sama.

Kedua, apakah cabang teks yang lebih kuat memberi manfaat lebih besar ketika digabung dengan citra? Bukti yang diperlukan adalah baseline citra, hasil fusion, dan besarnya kenaikan kinerja setelah menambahkan teks. Kami juga memakai oracle untuk membaca potensi komplementaritas kedua unimodal.

Manfaat prediksi dan ketergantungan internal model perlu dibedakan. Pada presentasi ini, manfaat terutama dibaca melalui perubahan kinerja. Besarnya ketergantungan pada teks memerlukan analisis sensitivitas yang valid.

## Slide 3 — Spesifikasi Data dan Preprocessing

Dataset yang digunakan adalah Tobacco3482, berisi 3.482 dokumen dalam sepuluh kelas. Setiap seed menggunakan 720 dokumen latih, 80 validasi, dan 2.682 uji. Semua kondisi dalam satu seed memakai indeks dokumen yang sama.

Ada empat kondisi keluaran OCR. QS-OCR merupakan teks acuan dari Tesseract empat pada TIF asli. Tesseract lima, EasyOCR, dan PaddleOCR dijalankan pada citra JPG proyek yang sama. Jadi, perbandingan dengan QS-OCR juga melibatkan versi mesin dan sumber citra.

Untuk classifier citra, kami memakai grayscale, tiga kanal, resize 384 kali 384, dan normalisasi ImageNet. Untuk teks, kami menggunakan tokenisasi spaCy, membuang token tanda baca dan whitespace, lalu truncation atau padding hingga 500 token. Angka, stopword, kapitalisasi, dan salah eja tetap dipertahankan.

FastText kemudian membentuk vektor 300 dimensi per token. Resize classifier tidak diterapkan sebagai langkah bersama sebelum OCR. Pembagian data kami juga merupakan adaptasi protokol Audebert, bukan k-fold identik dengan paper.

## Slide 4 — Pipeline dan Dua Metode Fusion

Pada cabang citra, MobileNetV2 menghasilkan fitur sepanjang 1.280 dimensi dan classifier unimodal menghasilkan sepuluh logit. Pada cabang teks, CNN satu dimensi menghasilkan fitur sepanjang 128 dimensi dan classifier teks juga menghasilkan sepuluh logit.

Kami memakai dua metode fusion. CONCAT termasuk intermediate atau feature-level fusion. Fitur citra diproyeksikan ke 128 dimensi, lalu digabung dengan fitur teks. Head FC memproses fitur gabungan menjadi sepuluh logit kelas.

LATE termasuk decision-level fusion. Metode ini merata-ratakan logit dari kedua classifier unimodal. Kelas dengan nilai tertinggi dipilih sebagai prediksi. Tidak ada training fusion tambahan pada LATE.

Kedua metode menggunakan model unimodal yang sama dalam setiap kondisi dan seed. CONCAT memiliki head tambahan yang dipelajari, sedangkan LATE menggunakan aturan rata-rata tetap. Perbedaan ini merupakan bagian dari perbandingan metodenya.

## Slide 5 — Spesifikasi Model dan Pelatihan

TEXT menggunakan FastText beku dan CNN satu dimensi empat lapis, dengan 512 kanal dan kernel 12. Fitur akhirnya sepanjang 128 dimensi. IMAGE menggunakan MobileNetV2 pretrained ImageNet yang di-fine-tune, dengan fitur akhir sepanjang 1.280 dimensi.

Head CONCAT terdiri dari proyeksi citra, konkatenasi, FC dengan 256 keluaran, BatchNorm, ReLU, dropout 0,5, dan FC sepuluh kelas. Pola penggabungan mengadaptasi Audebert. Lebar head merupakan keputusan implementasi proyek.

Optimizer yang digunakan adalah SGD dengan learning rate 0,01 dan momentum 0,9, memakai cross-entropy. Batas epoch TEXT adalah 100, IMAGE 200, dan head CONCAT 200. Akurasi validasi menentukan checkpoint terbaik, dengan early stopping patience 15. Data test tidak digunakan untuk memilih checkpoint.

Karena GPU memiliki VRAM empat gigabyte, batch target 40 dipecah menjadi micro-batch delapan. Ini tetap mengubah statistik BatchNorm, sehingga kami mencatatnya sebagai deviasi. Encoder dilatih lebih dahulu, kemudian dibekukan saat melatih proyeksi dan head CONCAT. Jadi, training fusion proyek berbeda dari end-to-end pada Audebert.

## Slide 6 — Rancangan Eksperimen untuk Menjawab RM

Kami mengelompokkan pekerjaan menjadi empat eksperimen agar hubungannya dengan rumusan masalah terlihat jelas.

E1 membandingkan empat kondisi OCR pada model TEXT yang sama. Eksperimen ini langsung menjawab rumusan masalah pertama.

E2 menghasilkan baseline IMAGE pada tiga seed. Hasilnya dipakai sebagai acuan untuk mengetahui apakah penambahan teks bermanfaat.

E3 membandingkan CONCAT dan LATE pada setiap kondisi OCR, dengan model unimodal dan test set yang sama. E4 membaca hubungan antara kekuatan TEXT, gain fusion, dan potensi oracle. E2 sampai E4 mendukung jawaban rumusan masalah kedua.

Jumlahnya adalah 12 model TEXT, tiga model IMAGE, dan 12 head CONCAT. LATE menghasilkan 12 keluaran tanpa training tambahan. Jadi, 24 evaluasi fusion tidak berarti 24 model fusion semuanya dilatih. E4 juga merupakan analisis dari hasil yang sudah ada.

## Slide 7 — Metode Pembanding dari Penelitian Terdahulu

Kami membedakan metode yang diadaptasi dalam proyek dari sistem lengkap paper aslinya.

Baseline TEXT dan IMAGE mengadaptasi Audebert, begitu juga pola CONCAT. Namun, proyek menggunakan encoder beku saat melatih fusion, sedangkan Audebert melatihnya secara end-to-end.

Aturan LATE mengadaptasi rata-rata logit Kashyap. Kami tetap menggunakan MobileNetV2 dan FastText dengan CNN satu dimensi, sehingga ini bukan replikasi seluruh sistem EfficientNetB3 dan BERT milik Kashyap.

Kanchi digunakan sebagai referensi representasi teks dan dasar identifikasi gap. BERT dan HAN belum diimplementasikan sebagai pembanding eksperimen tahap ini.

Karena protokol dan backbone antarpaper berbeda, angka paper asli menjadi konteks. Kesimpulan utama berasal dari perbandingan yang kami jalankan pada kondisi proyek yang sama.

## Slide 8 — E1: Pengaruh OCR terhadap Cabang Teks

Hasil pertama menjawab rumusan masalah tentang pengaruh OCR pada TEXT. QS-OCR memperoleh rerata OA 72,66 persen, Tesseract-JPG 69,70 persen, EasyOCR 71,55 persen, dan PaddleOCR 75,14 persen.

Selisih terbaik dan terendah mencapai 5,44 poin persentase. Pasangan PaddleOCR dan Tesseract-JPG berbeda nyata setelah koreksi Holm di ketiga seed, dengan arah yang sama. Macro-F1 juga menunjukkan PaddleOCR sebagai kondisi terbaik.

OOV EasyOCR lebih tinggi daripada Tesseract-JPG, tetapi klasifikasinya lebih baik. Jadi, statistik OOV saja belum cukup untuk menjelaskan kegunaan hasil OCR bagi model.

Angka plus-minus menunjukkan simpangan baku populasi tiga seed, bukan interval kepercayaan. Klaim signifikansi di slide ini khusus untuk pasangan PaddleOCR dan Tesseract-JPG. Hasil ini menunjukkan kegunaan klasifikasi, bukan akurasi transkripsi OCR.

## Slide 9 — E2–E3: Baseline Citra dan Akurasi Fusion

Baseline IMAGE memperoleh rerata OA 81,69 persen. Model citra pada setiap seed dipakai bersama oleh semua kondisi OCR, sehingga baseline tidak berubah ketika kondisi OCR diganti.

Pada rerata tiga seed, CONCAT dan LATE pada seluruh kondisi lebih tinggi daripada IMAGE. Hasil tertinggi adalah CONCAT dengan PaddleOCR, mencapai 86,74 persen. Kenaikannya terhadap IMAGE sekitar 5,05 poin persentase.

Namun, rerata yang lebih tinggi tidak berarti semua run mengalami peningkatan. CONCAT berada di bawah IMAGE pada dua kombinasi, yaitu QS-OCR seed 43 dan Tesseract-JPG seed 42. Karena itu, kami membaca hasil per seed dan variasinya, bukan hanya sel terbaik.

Oracle menunjukkan hasil pemilih ideal dari dua prediksi unimodal tersebut. Oracle memakai label benar untuk analisis, sehingga tidak dapat dijalankan sebagai sistem prediksi pada dokumen baru dan bukan batas mutlak semua classifier.

## Slide 10 — E3: Macro-F1 dan Perbandingan Antar-Fusion

Macro-F1 melengkapi OA karena jumlah dokumen tiap kelas tidak seimbang. Hasil terbaik juga berasal dari CONCAT dengan PaddleOCR, yaitu 85,24 persen. Baseline IMAGE memiliki macro-F1 sekitar 78,80 persen.

Tabel berikutnya membandingkan prediksi LATE dan CONCAT memakai McNemar dengan koreksi Holm. Nama metode hanya ditulis jika perbedaannya nyata pada seed tersebut. Keterangan tidak nyata tidak membuktikan kedua metode setara.

Pada QS-OCR, LATE unggul pada seed 42 dan 43, tetapi CONCAT unggul pada seed 44. Pada PaddleOCR, tidak ada perbedaan nyata pada seed 42, LATE unggul pada seed 43, dan CONCAT pada seed 44.

Jadi, hasil ini belum mendukung satu metode fusion sebagai pemenang universal. McNemar membandingkan ketepatan prediksi, bukan langsung menguji perbedaan macro-F1.

## Slide 11 — E4: Manfaat Teks terhadap Fusion

Untuk membaca manfaat penggabungan, kami menghitung gain sebagai akurasi fusion dikurangi akurasi IMAGE. Potensi dihitung dari oracle dikurangi IMAGE. Satuan gain dan potensi adalah poin persentase.

Dari Tesseract-JPG ke PaddleOCR, kinerja TEXT dan gain kedua fusion sama-sama meningkat. Akan tetapi, hubungan seluruh kondisi tidak selalu searah.

Contohnya, TEXT EasyOCR lebih rendah daripada QS-OCR, tetapi gain LATE dan CONCAT EasyOCR lebih besar. Artinya, classifier teks yang lebih akurat belum tentu selalu memberikan tambahan manfaat yang lebih besar. Komplementaritas kesalahan dan cara penggabungan juga perlu diperhatikan.

Analisis ini bersifat eksploratif. Kombinasi OCR dan seed berbagi model serta dokumen, sehingga tidak diperlakukan sebagai 12 sampel yang independen. Gain menunjukkan manfaat prediksi, bukan bukti langsung tentang cara jaringan menggunakan teks secara internal.

## Slide 12 — Jawaban Rumusan Masalah dan Batas Kesimpulan

Untuk rumusan masalah pertama, pilihan OCR memengaruhi kinerja TEXT pada FastText dan CNN satu dimensi. Rentang akurasi mencapai 5,44 poin persentase.

Untuk rumusan masalah kedua, teks yang lebih kuat dapat meningkatkan manfaat fusion, tetapi hubungan tersebut tidak selalu searah. Kedua aturan memiliki rerata di atas baseline citra, namun tidak ada pemenang fusion yang konsisten untuk seluruh kondisi dan seed.

Kesimpulan ini terbatas pada satu dataset, satu representasi teks, serta tiga seed. Perbandingan QS-OCR memiliki perbedaan sumber dan versi. CONCAT juga merupakan adaptasi training di atas fitur beku.

Kami tidak memakai penurunan akibat teks kosong sebagai dasar tunggal klaim pemanfaatan modalitas. Evaluasi tambahan dalam proyek menunjukkan pengganti kosong dapat keluar distribusi. Untuk pembahasan berikutnya, kami dapat memperinci hasil per kelas dan contoh kesalahan dari konfigurasi yang sudah tersedia.

## Slide 13 — Referensi dan Sumber Hasil

Tiga referensi utama tetap Audebert, Kanchi, dan Kashyap. Metode pembanding yang diadaptasi dijelaskan beserta perbedaannya. Seluruh angka berasal dari CSV hasil eksekusi proyek, dan label eksperimen dipakai untuk memperjelas kaitannya dengan rumusan masalah.

Demikian perkembangan yang kami sampaikan. Terima kasih, Bapak/Ibu. Kami siap menerima pertanyaan dan masukan.

# Jawaban Cadangan

## Apakah eksperimen ini semuanya baru dijalankan?

Hasil training dan evaluasinya sudah tersedia dalam proyek. Pada tahap sebelumnya, pembahasan dibatasi pada eksplorasi OCR dan TEXT. Tahap sekarang melanjutkan ke rancangan eksperimen dan hasil fusion. E1–E4 merupakan pengelompokan pelaporan, bukan klaim eksperimen baru atau praregistrasi baru.

## Apa yang dikembangkan jika model mengikuti Audebert?

Pengembangannya adalah evaluasi terkontrol terhadap kondisi OCR dan dua aturan fusion, dengan baseline, model unimodal, serta split yang sama. Arsitektur dasar dipertahankan agar efek OCR tidak sekaligus bercampur dengan pergantian model. Kontribusi tahap ini berupa bukti empiris dan analisis, bukan klaim arsitektur baru.

## Mengapa tidak mengimplementasikan metode lengkap ketiga paper?

Ruang lingkup yang dipilih adalah pengaruh OCR pada backbone yang dikontrol. Mengganti ke BERT + HAN atau EfficientNetB3 bersamaan akan menambah faktor model. Kanchi tetap menjadi acuan tinjauan, sedangkan pembanding eksperimen mengadopsi pola CONCAT Audebert dan aturan rata-rata logit Kashyap.

## Apakah gain positif sudah membuktikan teks benar-benar dipakai?

Gain menunjukkan manfaat kinerja model gabungan dibanding IMAGE. Kesimpulan mengenai ketergantungan atau mekanisme internal memerlukan analisis tambahan. Uji missing modality perlu pengganti yang wajar agar penurunan bukan akibat masukan yang keluar distribusi.

## Mengapa tiga seed tidak diuji sebagai satu set besar?

Set uji antarseed beririsan dan beberapa perbandingan berbagi model. Menggabungkannya seolah semua prediksi independen dapat memberi keyakinan statistik yang berlebihan. McNemar dilakukan berpasangan dalam satu seed, lalu konsistensi arah dan signifikansi diperiksa antar-seed.

## Apakah CONCAT lebih baik daripada LATE?

CONCAT + PaddleOCR memiliki rerata tertinggi pada percobaan ini. Namun, hasil McNemar berubah menurut seed dan kondisi. Belum ada bukti satu aturan selalu lebih baik secara konsisten.

---
judul: Narasi presentasi akhir APDM
tipe: referensi
tahap: "13"
tanggal: 2026-11-15
status: selesai
tags: [tipe/referensi, tahap/13]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

# Narasi Presentasi Akhir APDM

Untuk presentasi utuh, ikuti slide 1–19 (sekitar 17–21 menit). Untuk menyambung paparan E1–E4 yang sudah disampaikan, buka `sambungan.pdf` dan mulai dari **slide 12** di bawah (sekitar 7–9 menit). Nomor slide mengikuti PDF. Dasar hasil ada pada [[sintesis-fase-2]] dan [[peta-proyek]].

## Slide 1 — Judul

Selamat pagi/siang, Bapak/Ibu. Kami dari kelompok dua akan menyampaikan perkembangan penelitian mengenai pengaruh mesin OCR terhadap pemanfaatan modalitas teks pada klasifikasi dokumen multimodal.

Presentasi ini menindaklanjuti masukan tentang spesifikasi metodologi, rancangan eksperimen, serta metode pembanding. Kami memperjelas eksperimen yang digunakan untuk menjawab setiap rumusan masalah, kemudian menyampaikan hasil fusi, hasil per kelas, dan uji missing modality sebagai dasar kesimpulan akhir.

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

## Slide 12 — Dari E4 ke Evaluasi Akhir

Pada presentasi sebelumnya, kami sudah sampai pada E4. Pilihan OCR mengubah akurasi cabang teks hingga 5,44 poin persentase. Kombinasi CONCAT dengan PaddleOCR memberi akurasi gabungan tertinggi dan melampaui baseline citra sebesar 5,05 poin. Namun, hasil EasyOCR dan QS-OCR menunjukkan bahwa urutan akurasi teks tidak selalu sama dengan urutan manfaat fusi.

Untuk menutup pembahasan, kami melihat dua hal. E5 menunjukkan kelas dokumen mana yang mengalami perubahan terbesar. E6 memeriksa seberapa besar hasil berubah saat modalitas yang hilang diganti dengan nilai yang berbeda.

## Slide 13 — E5: Kinerja Cabang Teks per Kelas

Tabel menampilkan F1 cabang teks untuk sepuluh kelas. Nilainya dirata-ratakan dari tiga seed.

Email dan Resume memperoleh F1 tinggi pada semua kondisi. Perbedaan terbesar terlihat pada Advertisement. Nilai terendahnya sekitar 44,52 persen pada Tesseract-JPG dan tertingginya 62,18 persen pada PaddleOCR. Rentangnya sekitar 17,66 poin.

PaddleOCR memberikan macro-F1 terbaik secara keseluruhan. Pada kelas Note, hasilnya justru menjadi yang terendah di antara empat kondisi. Karena itu kami membaca akurasi keseluruhan bersama macro-F1 dan hasil tiap kelas. Tabel ini menunjukkan kelas yang terdampak, sedangkan penyebab kesalahan pembacaan per dokumen memerlukan pemeriksaan tersendiri.

## Slide 14 — E6: Pengaruh Pengganti Teks pada CONCAT

Pada uji ini kami memakai dokumen uji dan model yang sama. Masukan citra dipertahankan. Yang diubah adalah fitur teks. Kami membandingkan keluaran encoder dari teks kosong dengan rerata fitur teks pada data latih.

Tabel menampilkan selisih terhadap IMAGE dalam poin persentase. Nilai minus berarti OA CONCAT setelah teks diganti berada di bawah baseline citra. Pada PaddleOCR, jaraknya 30,08 poin ketika teks diganti dengan keluaran kosong. Jaraknya menjadi 2,70 poin ketika memakai rerata fitur latih. QS-OCR dan Tesseract-JPG masih tertinggal sekitar 11 sampai 13 poin dengan pengganti rerata.

Karena besarnya penurunan berubah menurut pengganti, kami menafsirkan uji ini sebagai sensitivitas terhadap jenis masukan yang digunakan dalam uji.

## Slide 15 — E6: Pengganti Modalitas pada LATE dan CONCAT

Pada LATE, kedua cabang digabungkan pada tingkat logit. Saat teks diganti, keluaran model untuk teks kosong membawa hasil lebih dekat ke IMAGE. Rerata logit dari data latih justru menambah bias skor tetap antarkelas dan membuat hasil lebih jauh dari IMAGE.

Saat citra diganti, hasilnya berbeda. Untuk kedua aturan, rerata representasi citra dari data latih membawa akurasi lebih dekat ke TEXT. Pada rerata setiap kondisi, selisih terjauhnya sekitar 4,24 poin di bawah TEXT.

Jadi pembacaan sensitivitas perlu mempertimbangkan dua hal, yaitu representasi pengganti dan baseline dari modalitas yang masih tersedia. Ini juga menjelaskan mengapa hasil dengan teks kosong pada CONCAT dan LATE tidak dapat dibaca dengan cara yang sama.

## Slide 16 — E6: Lonjakan Prediksi Kelas Note

Kami juga melihat kelas apa yang paling sering diprediksi ketika teks diganti. Kelas Note sebenarnya mencakup sekitar 5,78 persen dari data uji. Dengan pengganti kosong, proporsi prediksi Note naik menjadi sekitar 73 persen pada QS-OCR dan 76 persen pada Tesseract-JPG.

Untuk menguji apakah lonjakan ini berasal dari contoh kosong di data latih, head CONCAT dilatih kembali setelah contoh kosong dikeluarkan dari latih dan validasi. Set uji tetap sama. Lonjakan prediksi Note masih terjadi. Untuk Tesseract-JPG, porsinya malah naik menjadi sekitar 82 persen. Pengganti rerata fitur mengurangi lonjakan pada keempat kondisi.

Hasil ini melemahkan dugaan bahwa contoh kosong saat pelatihan menjelaskan lonjakan tersebut. Mekanisme spesifik yang membuat representasi kosong mengarahkan prediksi ke Note masih terbuka.

## Slide 17 — Ringkasan Hasil Pengujian Hipotesis

Penomoran di slide ini mengikuti naskah penelitian. H1 didukung. Perbedaan PaddleOCR dan Tesseract-JPG pada TEXT signifikan dengan arah yang sama di ketiga seed.

Untuk H3a, hubungan antara kekuatan cabang teks dan gain terlihat lebih jelas pada LATE dibanding CONCAT. Korelasi ini bersifat eksploratif karena kombinasi kondisi dan seed berbagi sebagian dokumen dan model. H3b tidak didukung dalam pengujian ini karena pemenang LATE dan CONCAT berubah menurut kondisi serta seed.

Uji pengganti mendukung sebagian H4a. Pengganti rerata membawa hasil tanpa citra lebih dekat ke TEXT dan memulihkan sebagian hasil CONCAT tanpa teks. H4b tidak didukung, karena prediksi Note yang berlebihan tetap terlihat setelah contoh kosong dikeluarkan. H2 tentang BERT belum diuji karena penelitian ini memusatkan evaluasi pada FastText.

## Slide 18 — Kesimpulan Akhir dan Batas Hasil

Untuk RM1, pilihan kondisi OCR memengaruhi kinerja cabang teks pada Tobacco3482. PaddleOCR mencapai akurasi 75,14 persen dan Tesseract-JPG 69,70 persen. Perubahan itu berbeda menurut kelas. Perbandingan masing-masing kelas memperlihatkan variasi yang tidak tampak dari rerata saja.

Untuk RM2, penggabungan citra dan teks memberi manfaat yang besarnya bergantung pada kondisi OCR dan metode fusi. CONCAT dengan PaddleOCR memberi kenaikan terbesar, yaitu 5,05 poin di atas IMAGE. Cabang teks yang lebih akurat tidak selalu menghasilkan gain lebih tinggi. Uji penggantian modalitas menunjukkan bahwa sensitivitas model juga dipengaruhi oleh jenis representasi yang digunakan sebagai pengganti.

Kesimpulan ini berlaku untuk FastText, CNN1D, MobileNetV2, dan tiga seed pada Tobacco3482. QS-OCR merupakan acuan dengan sumber citra dan versi OCR berbeda. BERT, fitur spasial, dan generalisasi ke dataset lain menjadi kemungkinan pengembangan berikutnya.

## Slide 19 — Referensi dan Sumber Hasil

Audebert menjadi rujukan baseline dan penggabungan fitur. Kashyap menjadi rujukan rata-rata logit. Kanchi digunakan untuk menempatkan pilihan representasi teks dalam tinjauan. Semua angka kelompok pada presentasi bersumber dari hasil eksekusi yang juga dicantumkan pada laporan.

Terima kasih, Bapak/Ibu. Kami siap menerima pertanyaan.

# Jawaban Cadangan

**Apa tambahan setelah progress sebelumnya?** Analisis F1 untuk sepuluh kelas menutup pembahasan pengaruh OCR pada TEXT. Uji missing modality membandingkan dua pengganti dan memeriksa lonjakan kelas Note. Kedua analisis dipakai untuk membatasi kesimpulan tentang manfaat dan sensitivitas fusi.

**Apakah CONCAT selalu lebih baik?** CONCAT dengan PaddleOCR memiliki rerata tertinggi pada konfigurasi yang diuji. Hasil perbandingan prediksi dengan LATE berubah menurut seed dan kondisi. Karena itu, kesimpulannya berlaku pada konfigurasi tersebut.

**Apakah pengganti rerata selalu lebih baik?** Untuk CONCAT, rerata fitur mengurangi kejatuhan yang terlihat saat memakai teks kosong. Untuk LATE tanpa teks, rerata logit justru membuat hasil lebih jauh dari IMAGE. Baseline unimodal membantu menilai kewajaran hasil tiap pengganti.

**Apa artinya penelitian selesai?** Dua rumusan masalah telah dijawab dalam lingkup empat kondisi OCR, dua aturan fusi, dan tiga seed pada Tobacco3482. H2 tentang BERT dan rencana fitur spasial tercatat sebagai pengembangan lanjutan.

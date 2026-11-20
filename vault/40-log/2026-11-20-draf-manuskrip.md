---
judul: Draf manuskrip jurnal dalam DOCX
tipe: log
tahap: "13"
tanggal: 2026-11-20
status: selesai
tags: [tipe/log, tahap/13, komponen/evaluasi]
terkait: ["[[peta-proyek]]", "[[sintesis-fase-2]]"]
---

Draf kasar berbahasa Indonesia disusun dalam
`manuscript/draft-manuskrip-ocr-fusi.docx`, berdasarkan [[sintesis-fase-2]] dan
hasil tersimpan proyek. Struktur artikel meliputi abstrak Indonesia dan Inggris,
pendahuluan, penelitian terkait, metodologi, hasil, pembahasan, kesimpulan,
pernyataan pendukung, daftar pustaka, serta lampiran per seed dan jejak bukti.
Indeks artefak terhubung dari [[peta-proyek]].

Sebelas tabel mencakup spesifikasi OCR, rancangan eksperimen, OA dan macro-F1,
McNemar terkoreksi Holm, F1 TEXT per kelas tiga seed, gain dan oracle,
perbandingan tiga paper, precision/recall/F1 CONCAT PaddleOCR seed 42,
penggantian modalitas, diagnosis Note, dan OA per seed.

Angka agregat dihitung ulang dari CSV presisi penuh tanpa training baru.
Rerata tiga seed dibedakan dari hasil satu seed; pembandingan Audebert bersifat
deskriptif karena protokol berbeda. Empat kondisi OCR berasal dari tiga keluarga
mesin. Penggantian kosong dijelaskan sebagai keluaran encoder atas input kosong,
bukan penolkan langsung fitur atau logit. Penafsiran dibatasi sesuai bukti.

Ketersediaan hasil per kelas yang belum lengkap serta informasi kepengarangan,
pendanaan, konflik kepentingan, dan arsip kode publik dicatat secara eksplisit,
tanpa pernyataan yang belum dikonfirmasi. Naskah memakai format manuskrip umum
dan belum mengikuti template jurnal tertentu.

Verifikasi meliputi kecocokan agregat OA dengan ringkasan CSV, kelengkapan
sitasi 1–11, pengulangan header tabel, dua persamaan Word native, serta render
DOCX dan pemeriksaan halaman PNG. PDF dan PNG hasil render hanya untuk QA.

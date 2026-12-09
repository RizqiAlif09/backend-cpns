# Laporan Pipeline RAG CPNS 2026

## Status ingest
- PDF ditemukan: 25; baris katalog tanpa PDF: 0; PDF di luar katalog: 0.
- URL sumber sudah dipasangkan pada 25/25 baris katalog; belum ada URL untuk: Tidak ada.
- Halaman diekstrak: 1277; halaman OCR: 54; potongan: 2950; tabel terdeteksi: 1162 di 1002 halaman (kandidat tabel 1134, belum terurai 132).
- Dokumen dengan halaman OCR: 00006-PENGUMUMAN PEMBUKAAN SELEKSI PENGADAAN CPNS KEMLU TA 2026-signed.pdf, Lampiran I Pengumuman CPNS Tahun Anggaran 2026.pdf, Pengumuman Pengadaan CPNS Kementerian Kehutanan TA 2026.pdf, Pengumuman tentang Pengadaan Calon Pegawai Negeri Sipil Kementerian Agama Tahun Anggaran 2026.pdf, SELEKSI PENERIMAAN CALON PEGAWAI NEGERI SIPIL BADAN INTELIJEN NEGARA TAHUN ANGGARAN 2026.pdf
- Halaman bertanda perlu review: 135. Setelah OCR, tidak ada halaman dengan teks kosong/sangat pendek; review juga mencakup tabel yang belum terurai dan sumber mirror, bukan klaim salah identitas.
- Dokumen jadwal nasional BKN dan siaran pers PANRB sudah dimasukkan sebagai NASIONAL. Salinan PDF surat BKN berasal dari host mirror non-BKN dan ditandai `needs_review`; verifikasi tanda tangan digital/sumber resmi masih diperlukan.
- PDF Kehutanan sudah ditambahkan dari folder sumber lokal; tautan berkas Drive dan portal CASN Kehutanan dicatat terpisah di metadata.
- PDF Badan Gizi Nasional sudah ditambahkan; URL BGN menjadi sumber utama dan URL Drive yang sebelumnya belum terpetakan dicatat sebagai tautan salinan.
- Tanggal unduh katalog: 2026-12-09. Tautan sumber yang masih belum cocok: 0.
- OCR berhasil pada 54 halaman di 5 PDF menggunakan Tesseract dan model bahasa Indonesia lokal `.tools/tessdata/ind.traineddata`. Ekstraksi tabel membutuhkan `pdfplumber`.
- Uji kriteria "syarat pendidikan analis kebijakan Kemenkeu": PDF Kemenkeu yang diberikan tidak memuat frasa/jabatan "Analis Kebijakan"; endpoint hanya mengembalikan potongan umum, sehingga kecocokan halaman formasi yang diminta belum terpenuhi.

## Evaluasi

- Jumlah butir: 40
- Butir dengan halaman acuan tersedia: 40
- Recall@6 hybrid PostgreSQL + pgvector + leksikal (halaman acuan): 29/40 = 0.725
- Pembanding leksikal saja: 29/40 = 0.725
- Butir tanpa halaman acuan: 0. Jawaban acuan ekstraktif masih memerlukan review manusia untuk kebenaran semantik.
- Pertanyaan jadwal nasional: 10; sumber BKN/PANRB kini tersedia dalam ingest.
- Target 0,85: BELUM TERCAPAI (Recall@6 halaman acuan melalui retrieval lokal hybrid; bukan evaluasi kebenaran jawaban chatbot).

## Belum selesai
- Memverifikasi salinan surat BKN dari host mirror.
- Melengkapi tanggal dokumen yang belum tersedia.
- Embedding BAAI/bge-m3 lokal: sudah dibuat di `output/04_embeddings.jsonl` (2.950 vektor, dimensi 1.024, seluruh ID cocok dengan chunks). PostgreSQL + pgvector belum dijalankan: `DATABASE_URL` tidak tersedia; PostgreSQL lokal pada port 5432 meminta password; `psql`, Docker, dan `pg_config` tidak tersedia di PATH sehingga status ekstensi server belum dapat diperiksa. Compose dipersiapkan memakai host port 5433 dan membutuhkan `POSTGRES_PASSWORD` eksplisit.
- Memverifikasi manual 40 acuan ekstraktif, lalu mengukur ulang Recall@6 dan kebenaran jawaban.
- Meninjau 132 kandidat tabel yang belum terurai dan memverifikasi surat BKN mirror terhadap salinan bertanda tangan/sumber resmi; belum dilakukan dalam sesi ini.

## Jalankan ulang
Embedding yang sudah ada dapat dimuat ulang tanpa OCR dengan `make embed` setelah `DATABASE_URL` tersedia. Untuk Docker: set `POSTGRES_PASSWORD` dan `DATABASE_URL` (port host default 5433), lalu `docker compose up -d db`; jalankan `psql "$DATABASE_URL" -f migrations/001_init.sql`, `make embed`, dan `make eval`. Pastikan server menyediakan ekstensi pgvector sebelum migrasi.

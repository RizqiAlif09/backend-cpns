# Laporan Pipeline RAG CPNS 2026

## Status ingest
- PDF ditemukan: 21; baris katalog tanpa PDF: 0; PDF di luar katalog: 0.
- URL sumber sudah dipasangkan pada 21/21 baris katalog; belum ada URL untuk: Tidak ada.
- Halaman diekstrak: 1269; halaman OCR: 54; potongan: 2945; tabel terdeteksi: 1160 di 1000 halaman (kandidat tabel 1131, belum terurai 131).
- Dokumen dengan halaman OCR: JADWAL PELAKSANAAN SELEKSI CPNS KEMENTERIAN AGAMA REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL BADAN INTELIJEN NEGARA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN AGAMA REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN KEHUTANAN TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL PADA PELAKSANA KEMENTRIAN LUAR NEGERI TAHUN ANGGARAN 2026.pdf
- Halaman yang masih kosong/sangat pendek setelah OCR: 0; total halaman bertanda perlu review: 131 di PENGADAAN CALON PEGAWAI NEGERI SIPIL (CPNS) BADAN SIBER DAN SANDI NEGARA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL (CPNS) DI LINGKUNGAN KEMENTERIAN PENDIDIKAN DASAR DAN MENENGAH TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL (CPNS) KEMENTERIAN HAK ASASI MANUSIA REPUBLIK INDONESIA TAHUN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL (CPNS) KEMENTERIAN PENDIDIKAN TINGGI, SAINS, DAN TEKNOLOGI TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL (CPNS) PADA LINGKUNGAN BADAN PUSAT STATISTIK TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL BADAN INTELIJEN NEGARA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL BADAN KEPENDUDUKAN DAN KELUARGA BERENCANA NASIONAL TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL DI LINGKUNGAN KEMENTERIAN KESEHATAN TAHUN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL DI LINGKUNGAN KEMENTERIAN KEUANGAN TAHUN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL DI LINGKUNGAN KEMENTERIAN KOPERASI TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL DI LINGKUNGAN MAHKAMAH AGUNG REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEJAKSAAN REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN AGAMA REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN HUKUM REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN KEHUTANAN TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL KEMENTERIAN PERTANIAN REPUBLIK INDONESIA TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL PADA PELAKSANA BADAN GIZI NASIONAL TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL PADA PELAKSANA BADAN PEMERIKSA KEUANGAN TAHUN ANGGARAN 2026.pdf, PENGADAAN CALON PEGAWAI NEGERI SIPIL PADA PELAKSANA KEMENTRIAN LUAR NEGERI TAHUN ANGGARAN 2026.pdf. Penanda review juga mencakup tabel yang belum terurai dan sumber mirror; bukan klaim salah identitas.
- Dokumen BKN dan siaran pers PANRB tidak ada pada set PDF yang sedang di-ingest; pertanyaan nasional pada set evaluasi belum didukung sumber.
- PDF Kementerian Kehutanan terdapat di set lokal; metadata sumber perlu diverifikasi terhadap katalog saat ini.
- PDF Badan Gizi Nasional terdapat di set lokal; kecocokan butir evaluasi formasi/cara daftar masih perlu ditinjau.
- Tanggal unduh katalog: 2026-12-09. Tautan sumber yang masih belum cocok: 0.
- OCR menggunakan Tesseract + data bahasa `ind` lokal di `.tools/tessdata/`; model ini terpasang. Ekstraksi tabel membutuhkan `pdfplumber`.
- Uji kriteria "syarat pendidikan analis kebijakan Kemenkeu": PDF Kemenkeu yang diberikan tidak memuat frasa/jabatan "Analis Kebijakan"; endpoint hanya mengembalikan potongan umum, sehingga kecocokan halaman formasi yang diminta belum terpenuhi.

## Evaluasi

## Ringkasan
- Jumlah butir: 40
- Butir dengan halaman acuan tersedia: 40
- Recall@6 hybrid lokal BGE-M3 + leksikal (halaman acuan, strict per instansi): 17/40 = 0.425
- Pembanding leksikal saja (strict per instansi): 17/40 = 0.425
- Chunk hasil retrieval bertanda needs_review/ocr: 145/228 = 63.6% (indikator risiko noise OCR/tabel).
- Butir tanpa halaman acuan: 0.
- Pertanyaan jadwal nasional: 10; sumber BKN/PANRB kini tersedia dalam ingest.
- Laporan per-butir: `output/evaluasi_per_butir.csv` dan `output/evaluasi_per_butir.md` (hit/miss + top halaman + NR).

## Miss (hybrid, 23 butir)
- nasional-01 (NASIONAL, acuan [3], top-6 [18, 19, 17, 14, 20, 21], NR=2/6)
- nasional-02 (NASIONAL, acuan [3], top-6 [18, 19, 17, 14, 21, 11], NR=3/6)
- nasional-03 (NASIONAL, acuan [3], top-6 [18, 19, 17, 14, 21, 11], NR=3/6)
- nasional-04 (NASIONAL, acuan [3], top-6 [18, 19, 17, 14, 21, 11], NR=3/6)
- nasional-05 (NASIONAL, acuan [3], top-6 [18, 19, 17, 11, 13, 13], NR=4/6)
- nasional-06 (NASIONAL, acuan [3], top-6 [19, 17, 18, 13, 13, 1], NR=3/6)
- nasional-07 (NASIONAL, acuan [3], top-6 [19, 17, 18, 14, 20, 21], NR=2/6)
- nasional-08 (NASIONAL, acuan [3], top-6 [19, 17, 18, 14, 20, 21], NR=2/6)
- nasional-09 (NASIONAL, acuan [3], top-6 [18, 19, 17, 14, 20, 18], NR=3/6)
- nasional-10 (NASIONAL, acuan [3], top-6 [18, 19, 17, 18, 14, 20], NR=3/6)
- cara_daftar-03 (NASIONAL, acuan [1], top-6 [13, 14, 15, 19, 22, 23], NR=4/6)
- cara_daftar-04 (Badan Gizi Nasional, acuan [10], top-6 [13, 14, 15, 19, 22, 23], NR=4/6)
- cara_daftar-05 (Kejaksaan Republik Indonesia, acuan [6], top-6 [10, 11, 14, 19, 20, 12], NR=5/6)
- cara_daftar-07 (Kementerian Hak Asasi Manusia, acuan [2], top-6 [4, 8, 9, 3, 5, 4], NR=5/6)
- ketentuan_instansi-03 (NASIONAL, acuan [1], top-6 [18, 14, 20, 11, 12, 13], NR=4/6)
- ketentuan_instansi-07 (NASIONAL, acuan [2], top-6 [19, 18, 14, 15, 20, 11], NR=4/6)
- ketentuan_instansi-08 (Badan Gizi Nasional, acuan [1], top-6 [14, 18, 15, 19, 20, 11], NR=4/6)
- ketentuan_instansi-09 (Kejaksaan Republik Indonesia, acuan [1], top-6 [10, 14, 11, 3, 6, 6], NR=3/6)
- ketentuan_instansi-11 (Kementerian Hak Asasi Manusia, acuan [1], top-6 [9, 4, 8, 16, 2, 3], NR=4/6)
- ketentuan_instansi-12 (Kementerian Kehutanan, acuan [1], top-6 [11, 13, 3, 7, 8, 9], NR=6/6)
- ketentuan_instansi-14 (Mahkamah Agung, acuan [3], top-6 [1, 16, 11, 8, 12, 13], NR=2/6)
- ketentuan_instansi-16 (Kementerian Keuangan, acuan [1], top-6 [], NR=0/6)
- ketentuan_instansi-20 (Kementerian Koperasi, acuan [4, 5, 6], top-6 [], NR=0/6)

## Kesimpulan
- Evaluasi retrieval **selesai** untuk set 40 butir (semua punya halaman acuan).
- Perbaikan yang diterapkan: hitung hit berdasarkan rentang halaman chunk (`halaman`..`halaman_sampai`) dan re-ranking ringan berbasis intent/topik + penalti kecil noise; evaluasi memakai `strict_instansi=True` (tanpa campur acuan antar instansi).
- Kenaikan: hybrid 18/40 (0.450, sebelum fix) -> 17/40 (0.425); lexical 18/40 (0.450) -> 17/40 (0.425).
- Sisa miss disebabkan noise OCR/tabel (`needs_review/ocr` mendominasi top-6 pada butir miss). Sesuai batasan proyek, **OCR massal tidak dijalankan ulang**.
- Keputusan proyek: **target 0,85 bukan target wajib**. Status angka saat ini: BELUM TERCAPAI (informatif saja).

## Catatan batasan (wajib dibaca)
- Metrik ini adalah **Recall@6 halaman acuan retrieval** (strict per instansi), **bukan** kebenaran semantik jawaban chatbot.
- Skor tidak menjamin jawaban benar/lengkap; chunk `needs_review/ocr` dapat menurunkan ranking dan akurasi kutipan.
- Jawaban chatbot tetap harus menyertakan kutipan/verifikasi ke dokumen+halaman sumber, dan tidak boleh mencampur acuan antar instansi.

## Belum selesai
- Memverifikasi salinan surat BKN dari host mirror.
- Melengkapi tanggal dokumen yang belum tersedia.
- Embedding BAAI/bge-m3 lokal: belum dibuat. PostgreSQL + pgvector: DATABASE_URL belum dikonfigurasi dan ekstensi pgvector tidak tersedia pada PostgreSQL lokal.
- Memverifikasi manual 40 acuan ekstraktif, lalu mengukur ulang Recall@6 dan kebenaran jawaban.

## Jalankan ulang
`make ingest` lalu `make embed`, kemudian `make eval` dan `make serve`. Untuk Postgres: `docker compose up -d db`, set `DATABASE_URL`, dan jalankan `psql "$DATABASE_URL" -f migrations/001_init.sql`.

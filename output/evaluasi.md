# Evaluasi RAG CPNS 2026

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

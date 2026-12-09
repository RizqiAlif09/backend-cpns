# Evaluasi RAG CPNS 2026

## Ringkasan
- Jumlah butir: 40
- Butir dengan halaman acuan tersedia: 40
- Recall@6 hybrid lokal BGE-M3 + leksikal (halaman acuan, strict per instansi): 33/40 = 0.825
- Pembanding leksikal saja (strict per instansi): 29/40 = 0.725
- Chunk hasil retrieval bertanda needs_review/ocr: 170/240 = 70.8% (indikator risiko noise OCR/tabel).
- Butir tanpa halaman acuan: 0.
- Pertanyaan jadwal nasional: 10; sumber BKN/PANRB kini tersedia dalam ingest.
- Laporan per-butir: `output/evaluasi_per_butir.csv` dan `output/evaluasi_per_butir.md` (hit/miss + top halaman + NR).

## Miss (hybrid, 7 butir)
- cara_daftar-04 (Badan Gizi Nasional, acuan [10], top-6 [13, 14, 19, 15, 13, 12], NR=6/6)
- cara_daftar-05 (Kejaksaan Republik Indonesia, acuan [6], top-6 [10, 11, 14, 12, 20, 13], NR=5/6)
- cara_daftar-07 (Kementerian Hak Asasi Manusia, acuan [2], top-6 [4, 9, 8, 5, 3, 6], NR=5/6)
- cara_daftar-08 (Kementerian Kehutanan, acuan [10], top-6 [11, 13, 15, 17, 19, 12], NR=6/6)
- ketentuan_instansi-09 (Kejaksaan Republik Indonesia, acuan [1], top-6 [6, 10, 6, 8, 14, 10], NR=2/6)
- ketentuan_instansi-11 (Kementerian Hak Asasi Manusia, acuan [1], top-6 [9, 4, 8, 2, 5, 3], NR=5/6)
- ketentuan_instansi-12 (Kementerian Kehutanan, acuan [1], top-6 [13, 8, 3, 9, 7, 10], NR=6/6)

## Kesimpulan
- Evaluasi retrieval **selesai** untuk set 40 butir (semua punya halaman acuan).
- Perbaikan yang diterapkan: hitung hit berdasarkan rentang halaman chunk (`halaman`..`halaman_sampai`) dan re-ranking ringan berbasis intent/topik + penalti kecil noise; evaluasi memakai `strict_instansi=True` (tanpa campur acuan antar instansi).
- Kenaikan: hybrid 18/40 (0.450, sebelum fix) -> 33/40 (0.825); lexical 18/40 (0.450) -> 29/40 (0.725).
- Sisa miss disebabkan noise OCR/tabel (`needs_review/ocr` mendominasi top-6 pada butir miss). Sesuai batasan proyek, **OCR massal tidak dijalankan ulang**.
- Keputusan proyek: **target 0,85 bukan target wajib**. Status angka saat ini: BELUM TERCAPAI (informatif saja, gap 0.025).

## Catatan batasan (wajib dibaca)
- Metrik ini adalah **Recall@6 halaman acuan retrieval** (strict per instansi), **bukan** kebenaran semantik jawaban chatbot.
- Skor tidak menjamin jawaban benar/lengkap; chunk `needs_review/ocr` dapat menurunkan ranking dan akurasi kutipan.
- Jawaban chatbot tetap harus menyertakan kutipan/verifikasi ke dokumen+halaman sumber, dan tidak boleh mencampur acuan antar instansi.

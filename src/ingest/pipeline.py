from .inventory import run as inventory
from .extract import run as extract
from .chunk import run as chunk
from .common import OUT, read_catalog
import json
import csv
import os


def main():
    inv = inventory()
    pages = extract()
    chunks = chunk()
    ocr = sorted({p['file_name'] for p in pages if p['ocr']})
    review = sorted({p['file_name'] for p in pages if p['needs_review']})
    short_pages = sum(len(p['text'].strip()) <= 80 for p in pages)
    review_pages = sum(bool(p['needs_review']) for p in pages)
    table_pages = sum(bool(p['tables']) for p in pages)
    table_count = sum(len(p['tables']) for p in pages)
    table_candidates = sum(bool(p.get('table_candidate')) for p in pages)
    unparsed_tables = sum(bool(p.get('table_candidate')) and not p['tables'] for p in pages)
    unlisted = [r['file_name'] for r in inv if r.get('in_catalog') is False and r.get('bytes', 0)]
    no_pdf = [r['file_name'] for r in inv if r.get('error') == 'catalog_without_pdf']
    catalog = read_catalog()
    urls_known = sum(bool(r.get('url_sumber')) for r in catalog.values())
    missing_urls = [name for name, r in catalog.items() if not r.get('url_sumber')]
    download_dates = sorted({r.get('tanggal_unduh', '') for r in catalog.values() if r.get('tanggal_unduh')})
    embeddings_ready = (OUT / '04_embeddings.jsonl').exists()
    database_configured = bool(os.getenv('DATABASE_URL'))
    unmatched_path = OUT.parent / 'data' / 'source_links_unmatched.csv'
    unmatched = list(csv.DictReader(unmatched_path.open(encoding='utf-8-sig'))) if unmatched_path.exists() else []
    report = f'''# Laporan Pipeline RAG CPNS 2026

## Status ingest
- PDF ditemukan: {sum(bool(r.get('bytes')) for r in inv)}; baris katalog tanpa PDF: {len(no_pdf)}; PDF di luar katalog: {len(unlisted)}.
- URL sumber sudah dipasangkan pada {urls_known}/{len(catalog)} baris katalog; belum ada URL untuk: {', '.join(missing_urls) if missing_urls else 'Tidak ada.'}
- Halaman diekstrak: {len(pages)}; halaman OCR: {sum(bool(p['ocr']) for p in pages)}; potongan: {len(chunks)}; tabel terdeteksi: {table_count} di {table_pages} halaman (kandidat tabel {table_candidates}, belum terurai {unparsed_tables}).
- Dokumen dengan halaman OCR: {', '.join(ocr) if ocr else 'Tidak ada.'}
- Halaman yang masih kosong/sangat pendek setelah OCR: {short_pages}; total halaman bertanda perlu review: {review_pages} di {', '.join(review) if review else 'Tidak ada.'}. Penanda review juga mencakup tabel yang belum terurai dan sumber mirror; bukan klaim salah identitas.
- Pembaruan jadwal CPNS nasional memakai berita resmi BKN pada `https://www.bkn.go.id/prof-zudan-bkn-bersama-panselnas-perpanjang-pendaftaran-seleksi-cpns-hingga-27-desember-2026-tampung-animo-pelamar-dan-kebutuhan-instansi/`; tidak mengandalkan salinan PDF surat dari host mirror.
- PDF Kehutanan sudah ditambahkan dari folder sumber lokal; tautan berkas Drive dan portal CASN Kehutanan dicatat terpisah di metadata.
- PDF Badan Gizi Nasional sudah ditambahkan; URL BGN menjadi sumber utama dan URL Drive yang sebelumnya belum terpetakan dicatat sebagai tautan salinan.
- Tanggal unduh katalog: {', '.join(download_dates) if download_dates else 'belum diisi'}. Tautan sumber yang masih belum cocok: {len(unmatched)}.
- OCR menggunakan Tesseract + data bahasa `ind` lokal di `.tools/tessdata/`; model ini terpasang. Ekstraksi tabel membutuhkan `pdfplumber`.
- Uji kriteria "syarat pendidikan analis kebijakan Kemenkeu": PDF Kemenkeu yang diberikan tidak memuat frasa/jabatan "Analis Kebijakan"; endpoint hanya mengembalikan potongan umum, sehingga kecocokan halaman formasi yang diminta belum terpenuhi.

## Evaluasi
Belum dapat dinyatakan memenuhi spesifikasi 40 soal dan Recall@6: jadwal nasional sumbernya tidak tersedia, dan jawaban acuan harus ditinjau terhadap PDF asli. Evaluasi valid perlu diselesaikan setelah katalog diverifikasi dan sumber jadwal nasional ditambahkan.

## Belum selesai
- Memverifikasi salinan surat BKN dari host mirror.
- Melengkapi tanggal dokumen yang belum tersedia.
- Embedding BAAI/bge-m3 lokal: {'sudah dibuat di `output/04_embeddings.jsonl`' if embeddings_ready else 'belum dibuat'}. PostgreSQL + pgvector: {'DATABASE_URL tersedia; validasi migrasi/index masih perlu' if database_configured else 'DATABASE_URL belum dikonfigurasi dan ekstensi pgvector tidak tersedia pada PostgreSQL lokal'}.
- Memverifikasi manual 40 acuan ekstraktif, lalu mengukur ulang Recall@6 dan kebenaran jawaban.

## Jalankan ulang
`make ingest` lalu `make embed`, kemudian `make eval` dan `make serve`. Untuk Postgres: `docker compose up -d db`, set `DATABASE_URL`, dan jalankan `psql "$DATABASE_URL" -f migrations/001_init.sql`.
'''
    (OUT / 'laporan_rag.md').write_text(report, encoding='utf-8')
    print(f"PDF={sum(bool(r.get('bytes')) for r in inv)} pages={len(pages)} chunks={len(chunks)} OCR={len(ocr)} review={len(review)}")


if __name__ == '__main__': main()

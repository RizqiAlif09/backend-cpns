# CPNS 2026 RAG Backend

Backend FastAPI untuk pencarian informasi CPNS berbasis dokumen resmi. Pipeline lokal menginventarisasi PDF, mengekstrak teks per halaman, membentuk chunks, dan menyajikan pencarian melalui API.

## Project layout

- `api/` — entry point Vercel.
- `src/api/` — endpoint FastAPI.
- `src/ingest/` — inventory, extraction, and chunking pipeline.
- `src/search/` — lexical and optional vector retrieval.
- `data/raw_pdf/` — source PDFs (may be excluded from Git; provide them locally before ingest).
- `data/catalog.csv` — metadata keyed by exact PDF filename.
- `output/` — generated inventory, extracted pages, chunks, and reports.

The API deployment uses lexical search by default. Vector retrieval is optional and requires a separately provisioned model/database strategy.

## Setup

1. Buat virtual environment dan pasang `pip install -r requirements-ingest.txt` untuk pipeline lokal. `requirements.txt` hanya berisi dependensi runtime API agar function Vercel tidak membundel PyTorch/model dan dependensi OCR yang berat.
2. OCR opsional: pasang Tesseract OCR dengan bahasa Indonesia (`ind`). `pdfplumber` dipakai untuk ekstraksi tabel.
3. Jalankan `make ingest`. Hasil inventaris, halaman, potongan, dan laporan tersimpan di `output/`.
4. Pasang/cache model `BAAI/bge-m3` secara lokal dengan akses yang disetujui, lalu `make embed`. Pipeline embedding hanya membuka model lokal (`local_files_only=True`) sehingga tidak mengirim PDF/teks ke layanan embedding.
5. PostgreSQL + pgvector dapat dijalankan dengan Docker Compose. Atur `POSTGRES_PASSWORD` dan `DATABASE_URL` di environment terlebih dahulu; Compose memetakan host port `5433` ke port container `5432` agar tidak bentrok dengan PostgreSQL lokal. Jalankan `docker compose up -d db`, lalu migrasi SQL: `psql "$DATABASE_URL" -f migrations/001_init.sql`. Jika menggunakan PostgreSQL lokal, pastikan ekstensi server `vector` tersedia sebelum migrasi.

### OCR Windows

Tesseract executable harus tersedia di `PATH` (atau set `TESSERACT_CMD`). Model bahasa Indonesia `ind.traineddata` dapat diletakkan di `.tools/tessdata/ind.traineddata`; direktori lokal ini otomatis dipakai oleh ekstraktor dan diabaikan Git. Verifikasi dengan:

```powershell
tesseract --tessdata-dir .tools/tessdata --list-langs
```

Daftar bahasa harus menampilkan `ind`. Pipeline mencoba OCR pada halaman yang teks digitalnya sangat sedikit, lalu ingest perlu dijalankan ulang.

## Local setup and ingestion

The lightweight runtime dependencies in `requirements.txt` are for the Vercel API. Install `requirements-ingest.txt` to run local PDF processing and evaluation.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-ingest.txt
```

Install Tesseract OCR with Indonesian language data (`ind`) if source PDFs include scanned pages. On Windows, confirm it is available with `tesseract --list-langs`. The pipeline uses local OCR; it does not send documents to a remote OCR service.

Run the local RAG pipeline and API:

```powershell
make ingest
make eval
make serve
```

The API listens on `http://127.0.0.1:8000`. Generated inventory, extracted pages, chunks, and reports are written to `output/`. To generate local BGE-M3 embeddings, cache the model first and run `make embed`; this is optional and not part of the lightweight Vercel build.

## Deployment: Vercel API and Netlify frontend

Deploy this repository to Vercel with the backend repository root as the project root. `api/index.py` is the function entry point, and `vercel.json` includes `output/03_chunks.jsonl` in the deployment. Ensure that the generated chunks are present before deploying.

| Environment variable | Required | Purpose |
| --- | --- | --- |
| `RAG_ENABLE_VECTORS` | No | Defaults to `0` (lexical search). Enable only after configuring and validating a compatible vector strategy. |
| `DATABASE_URL` | No | PostgreSQL connection string used only when vector search is enabled. Store as a Vercel secret; never commit it. |
| `CORS_ORIGINS` | Only for direct browser/API calls | Comma-separated allowed origins. The Next.js frontend proxy calls the backend server-side, so its normal proxy path does not require browser CORS. |
| `OPENAI_API_KEY` | Yes, for generated answers | OpenAI API key. Set only in the backend deployment environment; never commit it or send it in chat. |
| `OPENAI_MODEL` | No | Defaults to `gpt-4o-mini`. |

Set `RAG_API_URL` in the Netlify frontend to the deployed backend URL, without a trailing slash, then redeploy the frontend. Verify the backend health endpoint and frontend proxy health endpoint after deployment.

## API endpoints

- `GET /api/health` — backend readiness and corpus availability.
- `GET /api/instansi` — available agencies.
- `GET /api/eval-questions` — evaluation question set.
- `POST /api/search` — retrieve relevant document chunks. Example body:

```json
{"query":"syarat pendidikan CPNS","instansi":"Kementerian Kesehatan","top_k":6}
```

Search results should be treated as source passages, not as independently verified answers. Cite the returned document and page, and do not assert details that the source does not support.

- `POST /api/answer` — retrieves passages and creates an Indonesian answer grounded only in those passages, using `prompts/answer_system.md` and OpenAI. Configure `OPENAI_API_KEY` in the backend environment before enabling this endpoint. Retrieved excerpts are sent to OpenAI for answer generation. The endpoint returns the answer together with source passages.

## Updating the corpus

1. Place each permitted source PDF in `data/raw_pdf/`.
2. Add one `data/catalog.csv` row per PDF, using the exact filename and verified source metadata. Leave unknown fields empty rather than guessing.
3. Run `make ingest`, then inspect `output/01_inventaris.csv` and `output/laporan_rag.md` for missing files, extraction issues, OCR, and tables requiring review.
4. Run `make eval` and review the retrieval misses before publishing updated chunks.

PDFs and generated output can be large. Confirm repository licensing and Git tracking rules before adding source documents or generated artifacts to a public repository.


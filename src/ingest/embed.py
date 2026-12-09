from __future__ import annotations

import json
import os
import csv
import hashlib
import re
import uuid
from pathlib import Path

from .common import OUT

MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3")
MAX_SEQ_LENGTH = int(os.getenv("EMBED_MAX_SEQ_LENGTH", "1024"))
BATCH_SIZE = int(os.getenv("EMBED_BATCH_SIZE", "8"))


def run() -> int:
    """Embed chunks locally, or load existing vectors into PostgreSQL."""
    chunks = [json.loads(x) for x in (OUT / "03_chunks.jsonl").read_text(encoding="utf-8").splitlines() if x]
    db_url = os.getenv("DATABASE_URL")
    embeddings_path = OUT / "04_embeddings.jsonl"
    if db_url and embeddings_path.exists():
        stored = [json.loads(x) for x in embeddings_path.read_text(encoding="utf-8").splitlines() if x]
        if len(stored) != len(chunks) or {row["chunk_id"] for row in stored} != {chunk["chunk_id"] for chunk in chunks}:
            raise ValueError("Existing embeddings do not match the current chunks; refusing database import")
        by_id = {row["chunk_id"]: row["embedding"] for row in stored}
        vectors = [by_id[chunk["chunk_id"]] for chunk in chunks]
        if any(len(vector) != 1024 for vector in vectors):
            raise ValueError("Existing embeddings must have 1024 dimensions for the pgvector schema")
        _store_postgres(chunks, vectors, db_url)
        return len(chunks)

    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(MODEL, local_files_only=True)
    # The documents are chunked for retrieval, so cap unusually long table-heavy
    # chunks rather than padding every CPU batch to BGE-M3's 8192-token maximum.
    model.max_seq_length = MAX_SEQ_LENGTH
    vectors = model.encode([c["text"] for c in chunks], batch_size=BATCH_SIZE,
                           normalize_embeddings=True, show_progress_bar=True)
    with embeddings_path.open("w", encoding="utf-8") as f:
        for chunk, vector in zip(chunks, vectors):
            f.write(json.dumps({"chunk_id": chunk["chunk_id"], "embedding": vector.tolist()}, ensure_ascii=False) + "\n")
    if db_url:
        _store_postgres(chunks, vectors, db_url)
    return len(chunks)


def _store_postgres(chunks: list[dict], vectors, db_url: str) -> None:
    import psycopg
    pages = [json.loads(x) for x in (OUT / "02_pages.jsonl").read_text(encoding="utf-8").splitlines() if x]
    inventory = {r["file_name"]: r for r in csv.DictReader((OUT / "01_inventaris.csv").open(encoding="utf-8-sig"))}
    catalog_rows = list(csv.DictReader((Path(__file__).resolve().parents[2] / "data/catalog.csv").open(encoding="utf-8-sig")))
    catalogs = {r["file_name"]: r for r in catalog_rows}
    docs = {p["doc_id"]: p for p in pages}
    file_by_id = {p["doc_id"]: p["file_name"] for p in pages}
    ns = uuid.NAMESPACE_URL
    with psycopg.connect(db_url) as conn, conn.cursor() as cur:
        doc_ids: dict[str, str] = {}
        for did, meta in docs.items():
            file_name = file_by_id[did]; cat = catalogs.get(file_name, {}); inst = meta["instansi"]
            slug = re.sub(r"[^a-z0-9]+", "-", inst.lower()).strip("-")
            iid = str(uuid.uuid5(ns, "cpns-instansi:" + slug)); dbid = str(uuid.uuid5(ns, "cpns-doc:" + did))
            cur.execute("INSERT INTO instansi(id,slug,nama,status_dokumen) VALUES (%s,%s,%s,'tersedia') ON CONFLICT(slug) DO NOTHING", (iid, slug, inst))
            inv = inventory.get(file_name, {})
            cur.execute("""INSERT INTO dokumen(id,instansi_id,judul,jenis,nomor_dokumen,tanggal_dokumen,versi,url_sumber,sha256,path_berkas,jumlah_halaman,status_ingest,tanggal_unduh)
                VALUES (%s,%s,%s,%s,%s,NULLIF(%s,'')::date,%s,%s,%s,%s,%s,'selesai',NULLIF(%s,'')::date)
                ON CONFLICT(sha256) DO UPDATE SET status_ingest='selesai'""",
                (dbid, iid, meta["title"], meta["jenis_dokumen"], meta["nomor_dokumen"], meta["tanggal_dokumen"], meta["versi"], meta["url_sumber"], inv.get("sha256", ""), str(Path("data/raw_pdf") / file_name), sum(p["doc_id"] == did for p in pages), meta["tanggal_unduh"]))
            doc_ids[did] = dbid
        page_ids: dict[tuple[str, int], str] = {}
        for page in pages:
            pid = str(uuid.uuid5(ns, f"cpns-page:{page['doc_id']}:{page['page']}")); page_ids[(page["doc_id"], page["page"])] = pid
            cur.execute("INSERT INTO halaman(id,dokumen_id,nomor,teks,ocr,tabel) VALUES (%s,%s,%s,%s,%s,%s::jsonb) ON CONFLICT(dokumen_id,nomor) DO UPDATE SET teks=EXCLUDED.teks,ocr=EXCLUDED.ocr,tabel=EXCLUDED.tabel",
                        (pid, doc_ids[page["doc_id"]], page["page"], page["text"], page["ocr"], json.dumps(page["tables"], ensure_ascii=False)))
        for chunk, vector in zip(chunks, vectors):
            pid = page_ids.get((chunk["doc_id"], chunk["halaman"]))
            cur.execute("""INSERT INTO potongan(chunk_id,dokumen_id,halaman_id,urutan,isi,jumlah_token,topik,embedding,needs_review)
                VALUES (%s,%s,%s,%s,%s,%s,%s,%s::vector,%s)
                ON CONFLICT(chunk_id) DO UPDATE SET isi=EXCLUDED.isi,embedding=EXCLUDED.embedding,topik=EXCLUDED.topik,needs_review=EXCLUDED.needs_review""",
                (chunk["chunk_id"], doc_ids[chunk["doc_id"]], pid, int(chunk["chunk_id"].rsplit("c", 1)[1]), chunk["text"], chunk["jumlah_token"], chunk["topik"], str(vector.tolist() if hasattr(vector, "tolist") else vector), chunk["needs_review"]))


if __name__ == "__main__": print(f"Embedded chunks: {run()}")

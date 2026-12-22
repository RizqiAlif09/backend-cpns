from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHUNKS = ROOT / "output" / "03_chunks.jsonl"
EMBEDDINGS = ROOT / "output" / "04_embeddings.jsonl"
BKN_SCHEDULE_SOURCE = {
    "chunk_id": "bkn-cpns-2026-schedule-update",
    "doc_id": "bkn-cpns-2026-schedule-update",
    "instansi": "NASIONAL",
    "judul_dokumen": "Perpanjangan Pendaftaran CPNS 2026 oleh BKN",
    "jenis_dokumen": "siaran_pers",
    "nomor_dokumen": "9002/B-KS.04.01/SD/K/2026",
    "tanggal_dokumen": "2026-12-21",
    "halaman": None,
    "halaman_sampai": None,
    "topik": ["jadwal"],
    "url_sumber": "https://www.bkn.go.id/prof-zudan-bkn-bersama-panselnas-perpanjang-pendaftaran-seleksi-cpns-hingga-27-desember-2026-tampung-animo-pelamar-dan-kebutuhan-instansi/",
    "url_portal": "",
    "url_salinan": "",
    "status_sumber": "situs_resmi",
    "tanggal_unduh": "2026-12-22",
    "versi": "",
    "ocr": False,
    "needs_review": False,
    "jumlah_token": 0,
    "text": "BKN mengumumkan pendaftaran CPNS 2026 diperpanjang hingga 27 Desember 2026. Berita menyebut kebijakan tertuang dalam Surat Kepala BKN Nomor 9002/B-KS.04.01/SD/K/2026 tanggal 21 Desember 2026. Sumber: situs resmi BKN.",
}
_LOCAL_INDEX = None
_QUERY_MODEL = None


def _lexical(query: str, rows: list[dict]) -> list[tuple[dict, float]]:
    terms = set(re.findall(r"[\w-]+", query.lower()))
    scored = []
    for row in rows:
        text_terms = re.findall(r"[\w-]+", row["text"].lower())
        hits = sum(t in text_terms for t in terms)
        if hits:
            scored.append((row, hits / max(len(terms), 1)))
    return sorted(scored, key=lambda x: (x[1], _query_intent_boost(query, x[0])), reverse=True)


def _query_intent_boost(query: str, row: dict) -> float:
    q = query.casefold()
    topics = set(row.get("topik") or [])
    boost = 0.0

    def has(*words: str) -> bool:
        return any(w in q for w in words)

    if has('jadwal', 'tanggal', 'kapan', 'waktu', 'tahapan', 'timeline', 'sampai kapan', 'batas akhir', 'batas waktu', 'pendaftaran'):
        if 'jadwal' in topics:
            boost += 0.03
        if 'tahapan_seleksi' in topics:
            boost += 0.015
    if has('daftar', 'pendaftaran', 'lamar', 'sscasn', 'cara', 'unggah', 'upload'):
        if 'cara_daftar' in topics:
            boost += 0.03
        if 'dokumen_persyaratan' in topics:
            boost += 0.01
    if has('syarat', 'pendidikan', 'kualifikasi', 'jurusan', 'ijazah', 'ipk', 'lulusan'):
        if topics & {'syarat_pendidikan', 'syarat_umum', 'syarat_khusus'}:
            boost += 0.03
        if 'formasi' in topics:
            boost += 0.01
    if has('formasi', 'jabatan', 'alokasi', 'kebutuhan', 'unit penempatan', 'penempatan'):
        if 'formasi' in topics:
            boost += 0.03
    if has('sanggah', 'masa sanggah'):
        if 'sanggah' in topics:
            boost += 0.03
    if has('skb', 'skd', 'tes', 'nilai ambang', 'passing grade'):
        if topics & {'skd', 'skb', 'nilai_ambang', 'tahapan_seleksi'}:
            boost += 0.02
    # tiebreaker kecil: prefer chunk bersih bila skor sama (jangan mendominasi)
    if not (row.get('needs_review') or row.get('ocr')):
        boost += 0.001
    return boost


def _normalize_instansi(instansi: str) -> str:
    key = instansi.casefold().strip()
    aliases = {
        'kemenkeu': 'kementerian keuangan', 'kemenag': 'kementerian agama',
        'kementan': 'kementerian pertanian', 'kemlu': 'kementerian luar negeri',
        'ma': 'mahkamah agung', 'bpk': 'badan pemeriksa keuangan',
        'kemenhub': 'kementerian perhubungan', 'kemenhut': 'kementerian kehutanan',
        'kemenkes': 'kementerian kesehatan', 'kemenimipas': 'kementerian imigrasi dan pemasyarakatan',
        'kpu': 'komisi pemilihan umum',
    }
    return aliases.get(key, key)


def search(query: str, instansi: str | None = None, top_k: int = 6, *, strict_instansi: bool = True) -> list[dict]:
    rows = [json.loads(x) for x in CHUNKS.read_text(encoding="utf-8").splitlines() if x]
    if instansi:
        key = _normalize_instansi(instansi)
        if strict_instansi:
            # Acuan per instansi: jangan campur regulasi instansi lain.
            rows = [r for r in rows if key in r["instansi"].casefold()]
        else:
            rows = [r for r in rows if key in r["instansi"].casefold() or r["instansi"].upper() == "NASIONAL"]
    is_schedule_query = bool(re.search(r"jadwal|sampai kapan|batas waktu|batas akhir|tanggal pendaftaran|perpanjang", query, re.I))
    if is_schedule_query and instansi and strict_instansi:
        rows = [r for r in rows if r["instansi"] != "NASIONAL"]
    if is_schedule_query and (not instansi or not strict_instansi):
        if not any(r["chunk_id"] == BKN_SCHEDULE_SOURCE["chunk_id"] for r in rows):
            rows.append(BKN_SCHEDULE_SOURCE)
    broad_requirement_query = bool(re.search(r"syarat|persyaratan|apa syarat", query, re.I))
    lexical = _lexical(query, rows)[:20]
    if broad_requirement_query:
        specific_rows = [r for r in rows if r.get("instansi") != "NASIONAL" and r.get("halaman") in range(10, 14) and r.get("jenis_dokumen") == "pengumuman"]
        for row in specific_rows:
            if not any(item[0]["chunk_id"] == row["chunk_id"] for item in lexical):
                lexical.append((row, 0.25))
    if is_schedule_query and (not instansi or not strict_instansi):
        lexical = [(BKN_SCHEDULE_SOURCE, 1.0)] + [item for item in lexical if item[0]["chunk_id"] != BKN_SCHEDULE_SOURCE["chunk_id"]]
    # When a local embedding model and PostgreSQL are configured, fuse vector and lexical ranks.
    db_url = os.getenv("DATABASE_URL")
    # Serverless deployment starts in lightweight lexical mode unless explicitly enabled.
    if db_url and os.getenv("RAG_ENABLE_VECTORS", "0") == "1" and os.getenv("RAG_DISABLE_LOCAL_VECTORS", "0") != "1":
        try:
            lexical = _postgres_vector_rank(query, rows, lexical, instansi, top_k, strict_instansi=strict_instansi)
        except Exception:
            if EMBEDDINGS.exists():
                try:
                    lexical = _local_vector_rank(query, rows, lexical, instansi, top_k)
                except Exception:
                    pass
    elif EMBEDDINGS.exists() and os.getenv("RAG_ENABLE_VECTORS", "0") == "1" and os.getenv("RAG_DISABLE_LOCAL_VECTORS", "0") != "1":
        try:
            lexical = _local_vector_rank(query, rows, lexical, instansi, top_k)
        except Exception:
            pass
    # intent-aware re-ranking (topik + penalti noise kecil) tanpa mengubah sumber acuan
    fused = {row["chunk_id"]: float(score) for row, score in lexical}
    broad_requirement_query = bool(re.search(r"syarat|persyaratan|apa syarat", query, re.I))
    for row in rows:
        cid = row["chunk_id"]
        if cid in fused:
            fused[cid] += _query_intent_boost(query, row)
            if broad_requirement_query and row.get("instansi") != "NASIONAL":
                if row.get("halaman") in range(10, 14) and row.get("jenis_dokumen") == "pengumuman":
                    fused[cid] += 0.2
                if row.get("halaman", 0) > 14 and "syarat" not in (row.get("topik") or []):
                    fused[cid] -= 0.2
    ranked = sorted(((row, fused[row["chunk_id"]]) for row in rows if row["chunk_id"] in fused),
                    key=lambda x: x[1], reverse=True)
    return [{**row, "score": score} for row, score in ranked[:top_k]]


def _local_vector_rank(query: str, rows: list[dict], lexical: list[tuple[dict, float]], instansi: str | None, top_k: int):
    """Use the local BGE-M3 embedding file when PostgreSQL/pgvector is unavailable."""
    global _LOCAL_INDEX, _QUERY_MODEL
    import numpy as np
    if _LOCAL_INDEX is None:
        data = [json.loads(x) for x in EMBEDDINGS.read_text(encoding="utf-8").splitlines() if x]
        _LOCAL_INDEX = (np.asarray([x["embedding"] for x in data], dtype=np.float32),
                        [x["chunk_id"] for x in data])
    if _QUERY_MODEL is None:
        from sentence_transformers import SentenceTransformer
        _QUERY_MODEL = SentenceTransformer(os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3"), local_files_only=True)
        _QUERY_MODEL.max_seq_length = int(os.getenv("EMBED_MAX_SEQ_LENGTH", "1024"))
    query_vector = _QUERY_MODEL.encode(query, normalize_embeddings=True, convert_to_numpy=True)
    matrix, ids = _LOCAL_INDEX
    scores = matrix @ query_vector.astype(np.float32)
    allowed = {r["chunk_id"] for r in rows}
    vector_ids = [ids[i] for i in np.argsort(scores)[::-1] if ids[i] in allowed][:20]
    keyword_ids = [r[0]["chunk_id"] for r in lexical[:20]]
    by_id = {r["chunk_id"]: r for r in rows}
    fused: dict[str, float] = {}
    vector_weight = float(os.getenv("RAG_LOCAL_VECTOR_WEIGHT", "0.25"))
    for ranking, weight in ((vector_ids, vector_weight), (keyword_ids, 1.0)):
        for rank, cid in enumerate(ranking, 1):
            fused[cid] = fused.get(cid, 0) + weight / (60 + rank)
    return sorted(((by_id[cid], score) for cid, score in fused.items() if cid in by_id),
                  key=lambda x: x[1], reverse=True)


def _postgres_vector_rank(query: str, rows: list[dict], lexical: list[tuple[dict, float]], instansi: str | None, top_k: int, *, strict_instansi: bool = True):
    from sentence_transformers import SentenceTransformer
    import psycopg
    db_url = os.environ["DATABASE_URL"]
    model = SentenceTransformer(os.getenv("EMBEDDING_MODEL", "BAAI/bge-m3"), local_files_only=True)
    vector = model.encode(query, normalize_embeddings=True).tolist()
    inst = _normalize_instansi(instansi) if instansi else None
    if instansi and strict_instansi:
        where = "(%s IS NULL OR lower(i.nama)=lower(%s))"
        params = (inst, inst)
    else:
        where = "(%s IS NULL OR lower(i.nama)=lower(%s) OR i.nama='NASIONAL')"
        params = (inst, inst)
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(f"""SELECT p.chunk_id FROM potongan p
                JOIN dokumen d ON d.id=p.dokumen_id JOIN instansi i ON i.id=d.instansi_id
                WHERE {where}
                ORDER BY p.embedding <=> %s::vector LIMIT 20""", (*params, str(vector)))
            vector_ids = [r[0] for r in cur.fetchall()]
            cur.execute(f"""SELECT p.chunk_id FROM potongan p
                JOIN dokumen d ON d.id=p.dokumen_id JOIN instansi i ON i.id=d.instansi_id
                WHERE p.tsv @@ plainto_tsquery('simple', %s)
                  AND {where}
                ORDER BY ts_rank(p.tsv, plainto_tsquery('simple', %s)) DESC LIMIT 20""",
                        (query, *params, query))
            keyword_ids = [r[0] for r in cur.fetchall()]
    lex_ids = [r[0]["chunk_id"] for r in lexical[:20]]
    by_id = {r["chunk_id"]: r for r in rows}
    scores: dict[str, float] = {}
    # combine lexical prefilter ids too to avoid dropping good lexical hits
    for ranking in (vector_ids, keyword_ids, lex_ids):
        for rank, cid in enumerate(ranking, 1):
            scores[cid] = scores.get(cid, 0) + 1 / (60 + rank)
    return sorted(((by_id[cid], score) for cid, score in scores.items() if cid in by_id), key=lambda x: x[1], reverse=True)

from __future__ import annotations

import json
import re
from collections import defaultdict

from .clean import clean_text
from .common import OUT, write_jsonl

TOPIC_RULES = {
    "syarat_umum": r"persyaratan umum|syarat umum|warga negara|usia",
    "syarat_pendidikan": r"pendidikan|kualifikasi pendidikan|ijazah|program studi",
    "syarat_khusus": r"persyaratan khusus|syarat khusus",
    "formasi": r"formasi|jabatan|alokasi",
    "jadwal": r"jadwal|tanggal pendaftaran|tahapan dan jadwal",
    "tahapan_seleksi": r"tahapan seleksi|seleksi administrasi|seleksi kompetensi",
    "cara_daftar": r"tata cara|cara mendaftar|pendaftaran melalui|sscasn",
    "dokumen_persyaratan": r"dokumen persyaratan|unggah|surat lamaran|dokumen",
    "skd": r"seleksi kompetensi dasar|\bskd\b", "skb": r"seleksi kompetensi bidang|\bskb\b",
    "sanggah": r"sanggah|masa sanggah", "pengisian_drh_nip": r"drh|nomor induk pegawai|nip",
    "kontak_helpdesk": r"helpdesk|narahubung|kontak", }


def topics(text: str) -> list[str]:
    headings = [line.strip() for line in text.splitlines() if line.strip()]
    heading = next((line for line in headings if re.match(r"^(?:[IVXLC]+\.|[A-Z]\.|BAB\s+\w+)", line, re.I)), headings[0] if headings else "")
    aliases = {
        "syarat_umum": r"persyaratan umum|syarat umum|persyaratan pelamar",
        "syarat_pendidikan": r"persyaratan pendidikan|syarat pendidikan|kualifikasi pendidikan",
        "syarat_khusus": r"persyaratan khusus|syarat khusus|disabilitas|putra/putri papua|cum laude",
        "formasi": r"formasi|jabatan|alokasi",
        "jadwal": r"jadwal|tanggal pendaftaran|tahapan dan jadwal",
        "tahapan_seleksi": r"tahapan seleksi|seleksi administrasi|seleksi kompetensi",
        "cara_daftar": r"tata cara pendaftaran|cara mendaftar|pelamaran|sscasn",
        "dokumen_persyaratan": r"dokumen persyaratan|unggah|surat lamaran|dokumen",
        "skd": r"seleksi kompetensi dasar|\bskd\b", "skb": r"seleksi kompetensi bidang|\bskb\b",
        "sanggah": r"sanggah|masa sanggah", "pengisian_drh_nip": r"drh|nomor induk pegawai|nip",
        "kontak_helpdesk": r"helpdesk|narahubung|kontak",
    }
    out = [topic for topic, pattern in aliases.items() if re.search(pattern, heading, re.I)]
    if out:
        return out
    if re.search(r"persyaratan pelamar", text[:600], re.I):
        return ["syarat_umum"]
    return ["lainnya"]


def run(target_chars: int = 2600, overlap_chars: int = 450) -> list[dict]:
    pages = [json.loads(x) for x in (OUT / "02_pages.jsonl").read_text(encoding="utf-8").splitlines() if x]
    groups: dict[str, list[dict]] = defaultdict(list)
    for p in pages:
        groups[p["doc_id"]].append(p)
    chunks = []
    for did, doc_pages in groups.items():
        buf = ""; page_start = 1; seq = 0; meta = doc_pages[0]
        buf_ocr = False; buf_review = False
        # Remove only identical lines repeated near page edges; preserve section/list labels.
        edge_counts: dict[str, int] = defaultdict(int)
        for p in doc_pages:
            lines = [line.strip() for line in p['text'].splitlines() if line.strip()]
            for line in set(lines[:2] + lines[-2:]):
                edge_counts[line] += 1
        threshold = max(3, int(len(doc_pages) * 0.25))
        repeated_edges = {line for line, count in edge_counts.items() if count >= threshold and len(line) < 120}
        for page in doc_pages:
            cleaned_page = clean_text(page["text"])
            text = "\n".join(line for line in cleaned_page.splitlines() if line not in repeated_edges)
            section_heading = re.search(r"(?m)^\s*([IVXLC]+\.)\s*(PERSYARATAN PELAMAR)\s*$", text, re.I)
            if section_heading:
                text = text[:section_heading.start()] + f"{section_heading.group(1)} {section_heading.group(2)}" + text[section_heading.end():]
            if text.strip():
                buf_ocr = buf_ocr or page['ocr']
                buf_review = buf_review or page['needs_review']
            if page["tables"]:
                # Keep each table row independent and retain its page source.
                for table in page["tables"]:
                    if table:
                        header = [str(c or "").strip() for c in table[0]]
                        for tr in table[1:]:
                            cells = [str(c or "").strip() for c in tr]
                            if any(cells):
                                text += "\n" + " | ".join(f"{header[j] if j < len(header) else 'Kolom'}: {v}" for j, v in enumerate(cells) if v)
            text = re.sub(r"(?m)^\s*([IVXLC]+\.)\s+(?=PERSYARATAN)", r"\1 ", text, flags=re.I)
            for para in re.split(r"\n(?=(?:\d+(?:\.\d+)*[.)]?\s|[IVXLC]+[.)]\s|[A-Z][.)]\s|BAB\s))", text):
                para = para.strip()
                if not para: continue
                if len(buf) + len(para) > target_chars and buf:
                    seq += 1
                    chunks.append(_make(meta, seq, page_start, page["page"], buf, buf_ocr, buf_review))
                    overlap = buf[-overlap_chars:]
                    boundary = overlap.find(" ")
                    buf = (overlap[boundary + 1:] if boundary >= 0 else "") + "\n" + para
                    page_start = page["page"]
                    buf_ocr = page['ocr']; buf_review = page['needs_review']
                else:
                    buf += ("\n" if buf else "") + para
            if buf and len(buf) > target_chars:
                seq += 1; chunks.append(_make(meta, seq, page_start, page["page"], buf, buf_ocr, buf_review)); buf = ""; page_start = page["page"] + 1
                buf_ocr = False; buf_review = False
        if buf.strip():
            seq += 1; chunks.append(_make(meta, seq, page_start, doc_pages[-1]["page"], buf, buf_ocr, buf_review))
    write_jsonl(OUT / "03_chunks.jsonl", chunks)
    return chunks


def _make(meta: dict, seq: int, pstart: int, pend: int, text: str, ocr: bool, needs_review: bool) -> dict:
    prefix = f"[{meta['instansi']}] [{meta['title']}] [Halaman {pstart}-{pend}]"
    return {"chunk_id": f"{meta['doc_id']}-c{seq:04d}", "doc_id": meta["doc_id"],
            "instansi": meta["instansi"], "judul_dokumen": meta["title"],
            "jenis_dokumen": meta["jenis_dokumen"], "nomor_dokumen": meta["nomor_dokumen"],
            "tanggal_dokumen": meta["tanggal_dokumen"], "halaman": pstart, "halaman_sampai": pend,
            "topik": topics(text), "url_sumber": meta["url_sumber"],
            "url_portal": meta.get("url_portal", ""),
            "url_salinan": meta.get("url_salinan", ""),
            "status_sumber": meta.get("status_sumber", ""),
            "tanggal_unduh": meta["tanggal_unduh"], "versi": meta["versi"],
            "ocr": ocr, "needs_review": needs_review,
            "jumlah_token": len(text.split()), "text": prefix + "\n" + text}


if __name__ == "__main__": print(f"Chunks: {len(run())}")

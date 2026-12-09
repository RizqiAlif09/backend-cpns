from __future__ import annotations

import re
import os
import shutil
from pathlib import Path

from .common import OUT, RAW, doc_id, read_catalog, write_jsonl


def run() -> list[dict]:
    import fitz
    catalog = read_catalog()
    rows: list[dict] = []
    for pdf in sorted(RAW.glob("*.pdf")):
        meta = catalog.get(pdf.name, {})
        with fitz.open(pdf) as doc:
            pdoc = None
            try:
                import pdfplumber
                pdoc = pdfplumber.open(pdf)
            except ImportError:
                pass
            try:
                for i, page in enumerate(doc, 1):
                    text = page.get_text("text", sort=True).strip()
                    ocr = False
                    if len(text) <= 80:
                        try:
                            import pytesseract
                            from PIL import Image
                            import io
                            tesseract_cmd = os.getenv("TESSERACT_CMD") or shutil.which("tesseract")
                            if not tesseract_cmd and Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe").exists():
                                tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
                            if tesseract_cmd:
                                pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
                            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                            local_tessdata = Path(__file__).resolve().parents[2] / ".tools" / "tessdata"
                            config = f'--tessdata-dir {local_tessdata}' if (local_tessdata / "ind.traineddata").exists() else ""
                            text = pytesseract.image_to_string(Image.open(io.BytesIO(pix.tobytes("png"))), lang="ind", config=config)
                            ocr = bool(text.strip())
                        except Exception:
                            pass
                    tables = []
                    lowered = text.casefold()
                    # Keep a permissive textual signal, but let pdfplumber detect the
                    # actual grid because Indonesian formasi tables use many headers.
                    header_lines = [line.strip().casefold() for line in text.splitlines()[:18] if line.strip()]
                    table_words = ("formasi", "kualifikasi", "jabatan", "penempatan", "unit kerja", "alokasi")
                    looks_like_table = len(text.splitlines()) >= 6 and sum(text.casefold().count(w) > 0 for w in table_words) >= 2
                    if pdoc and looks_like_table:
                        try:
                            tables = [table for table in (pdoc.pages[i - 1].extract_tables() or [])
                                      if table and any(any(cell for cell in row) for row in table if row)]
                        except Exception:
                            tables = []
                    looks_like_table = looks_like_table or bool(tables)
                    rows.append({"doc_id": doc_id(pdf.name), "file_name": pdf.name,
                                 "title": meta.get("judul") or Path(pdf.name).stem,
                                 "instansi": meta.get("instansi", "PERLU_VERIFIKASI"),
                                 "jenis_dokumen": meta.get("jenis_dokumen", "pengumuman"),
                                 "nomor_dokumen": meta.get("nomor_dokumen", ""),
                                 "tanggal_dokumen": meta.get("tanggal_dokumen", ""),
                                 "url_sumber": meta.get("url_sumber", ""),
                                 "url_portal": meta.get("url_portal", ""),
                                 "url_salinan": meta.get("url_salinan", ""),
                                 "status_sumber": meta.get("status_sumber", ""),
                                 "tanggal_unduh": meta.get("tanggal_unduh", ""),
                                 "versi": meta.get("versi", ""), "page": i,
                                 "text": re.sub(r"\u0000", "", text), "tables": tables,
                                 "table_candidate": looks_like_table, "ocr": ocr,
                                 "needs_review": len(text.strip()) <= 80 or meta.get("instansi") == "PERLU_VERIFIKASI" or
                                                 (looks_like_table and not tables) or
                                                 meta.get("status_sumber") == "mirror_nonresmi_perlu_verifikasi"})
            finally:
                if pdoc:
                    pdoc.close()
    write_jsonl(OUT / "02_pages.jsonl", rows)
    return rows


if __name__ == "__main__":
    print(f"Pages extracted: {len(run())}")

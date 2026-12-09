from __future__ import annotations

import csv
import hashlib
from pathlib import Path

from .common import OUT, RAW, read_catalog


def run() -> list[dict[str, object]]:
    catalog = read_catalog()
    rows = []
    found: set[str] = set()
    for pdf in sorted(RAW.glob("*.pdf")):
        found.add(pdf.name)
        sha = hashlib.sha256(pdf.read_bytes()).hexdigest()
        row: dict[str, object] = {"file_name": pdf.name, "bytes": pdf.stat().st_size,
                                  "sha256": sha, "in_catalog": pdf.name in catalog,
                                  "catalog_instansi": catalog.get(pdf.name, {}).get("instansi", "")}
        try:
            import fitz
            with fitz.open(pdf) as doc:
                row["pages"] = len(doc)
                text_pages = [len(page.get_text("text").strip()) for page in doc]
            row["text_pages"] = sum(n > 80 for n in text_pages)
            row["scan_pages"] = sum(n <= 80 for n in text_pages)
        except Exception as exc:
            row.update(pages=0, text_pages=0, scan_pages=0, error=str(exc))
        rows.append(row)
    for name in sorted(set(catalog) - found):
        rows.append({"file_name": name, "bytes": 0, "sha256": "", "in_catalog": False,
                     "catalog_instansi": catalog[name].get("instansi", ""), "error": "catalog_without_pdf"})
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "01_inventaris.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader(); w.writerows(rows)
    return rows


if __name__ == "__main__":
    print(f"Inventory rows: {len(run())}")

from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw_pdf"
OUT = ROOT / "output"
TODAY = "2026-12-09"


def read_catalog() -> dict[str, dict[str, str]]:
    with (ROOT / "data" / "catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        return {r["file_name"]: r for r in csv.DictReader(f)}


def doc_id(file_name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", Path(file_name).stem.lower()).strip("-")[:60]
    return slug or hashlib.sha1(file_name.encode()).hexdigest()[:12]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


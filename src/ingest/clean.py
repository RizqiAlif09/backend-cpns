from __future__ import annotations

import re


def clean_text(text: str) -> str:
    # Join line-wrap hyphenation while preserving numbered/bulleted structure.
    text = re.sub(r"(?<=\w)-\s*\n\s*(?=[a-z])", "", text)
    lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    # Conservatively drop duplicated page numbers / common signature boilerplate only.
    lines = [line for line in lines if line and not re.fullmatch(r"(?:Halaman\s+)?\d+", line, re.I)
             and "ditandatangani secara elektronik" not in line.lower()]
    return "\n".join(lines)

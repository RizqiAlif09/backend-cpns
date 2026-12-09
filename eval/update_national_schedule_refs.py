import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
QUESTIONS_PATH = ROOT / "eval" / "questions.jsonl"
PAGES_PATH = ROOT / "output" / "02_pages.jsonl"
DOC_ID = "bkn-surat-7758-jadwal-cpns-2026"


def main() -> None:
    pages = [
        json.loads(line)
        for line in PAGES_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    schedule_pages = [
        page
        for page in pages
        if page.get("doc_id") == DOC_ID and page.get("page") == 3
    ]
    if len(schedule_pages) != 1 or "Pengumuman Seleksi" not in schedule_pages[0].get("text", ""):
        raise ValueError("Expected exactly one extracted BKN schedule page 3")

    questions = [
        json.loads(line)
        for line in QUESTIONS_PATH.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    targets = [
        question
        for question in questions
        if question.get("kategori") == "jadwal_nasional"
        and question.get("doc_id") == DOC_ID
    ]
    if len(targets) != 10:
        raise ValueError(f"Expected 10 national schedule questions, found {len(targets)}")

    answer = schedule_pages[0]["text"].strip()
    for question in targets:
        question["jawaban_acuan"] = answer
        question["halaman_acuan"] = [3]
        question["status"] = "draf_acuan_perlu_review_manual_dan_verifikasi_sumber"

    QUESTIONS_PATH.write_text(
        "\n".join(json.dumps(question, ensure_ascii=False) for question in questions) + "\n",
        encoding="utf-8",
    )
    print(f"Updated {len(targets)} national schedule references to BKN page 3")


if __name__ == "__main__":
    main()
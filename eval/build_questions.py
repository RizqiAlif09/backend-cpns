from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.ingest.common import OUT


def main():
    chunks = [json.loads(s) for s in (OUT / '03_chunks.jsonl').read_text(encoding='utf-8').splitlines() if s]
    howto = [c for c in chunks if 'cara_daftar' in c['topik'] or 'dokumen_persyaratan' in c['topik']]
    if len(howto) < 10:
        howto += [c for c in chunks if c not in howto and c['instansi'] != 'PERLU_VERIFIKASI']
    conditions = [c for c in chunks if c not in howto and c['instansi'] != 'PERLU_VERIFIKASI']
    chosen_howto = _spread(howto, 10)
    chosen_conditions = _spread(conditions, 20)
    questions = []
    national = [c for c in chunks if c['instansi'] == 'NASIONAL' and 'jadwal' in c['topik']]
    if national:
        for n in range(10):
            questions.append(_national_item(national[n % len(national)], n + 1))
    else:
        for n in range(10):
            questions.append({'id': f'nasional-{n+1:02}', 'kategori': 'jadwal_nasional',
                              'pertanyaan': f'Apa jadwal nasional CPNS 2026 untuk tahap {n+1}?',
                              'instansi': 'NASIONAL', 'jawaban_acuan': '', 'halaman_acuan': [],
                              'status': 'tidak_dapat_dievaluasi_sumber_nasional_tidak_disediakan'})
    questions += [_item(c, i + 1, 'cara_daftar') for i, c in enumerate(chosen_howto)]
    questions += [_item(c, i + 1, 'ketentuan_instansi') for i, c in enumerate(chosen_conditions)]
    (ROOT / 'eval' / 'questions.jsonl').write_text(''.join(json.dumps(q, ensure_ascii=False) + '\n' for q in questions), encoding='utf-8')
    print(f"Wrote {len(questions)} items: national-sourced={10 if national else 0}, national-unavailable={0 if national else 10}, sourced-howto={len(chosen_howto)}, sourced-institution={len(chosen_conditions)}")


def _spread(rows: list[dict], n: int) -> list[dict]:
    seen: set[str] = set(); out = []
    for row in rows:
        if row['doc_id'] in seen: continue
        seen.add(row['doc_id']); out.append(row)
        if len(out) == n: return out
    for row in rows:
        if row not in out:
            out.append(row)
            if len(out) == n: break
    return out


def _item(c: dict, n: int, category: str) -> dict:
    excerpt = c['text'].split('\n', 1)[-1].strip()[:600]
    topic = ', '.join(c['topik'])
    question = (f"Bagaimana cara pendaftaran/pemenuhan dokumen menurut {c['instansi']}?" if category == 'cara_daftar'
                else f"Apa ketentuan {topic} pada dokumen {c['instansi']}?")
    return {'id': f"{category}-{n:02}", 'kategori': category, 'pertanyaan': question,
            'instansi': c['instansi'], 'jawaban_acuan': excerpt, 'halaman_acuan': [c['halaman']],
            'doc_id': c['doc_id'], 'status': 'draf_acuan_ekstraktif_perlu_review_manual'}


def _national_item(c: dict, n: int) -> dict:
    doc = c['judul_dokumen']
    question = (f"Apa jadwal seleksi CPNS 2026 menurut dokumen nasional {doc}? "
                f"(variasi evaluasi {n})")
    return {'id': f'nasional-{n:02}', 'kategori': 'jadwal_nasional', 'pertanyaan': question,
            'instansi': 'NASIONAL', 'jawaban_acuan': c['text'].split('\n', 1)[-1].strip()[:600],
            'halaman_acuan': [c['halaman']], 'doc_id': c['doc_id'],
            'status': 'draf_acuan_ekstraktif_perlu_review_manual'}


if __name__ == '__main__': main()

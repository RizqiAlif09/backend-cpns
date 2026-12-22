from __future__ import annotations

from pathlib import Path
import json
import os
import sys

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.search.hybrid import search

ROOT = Path(__file__).resolve().parents[2]
app = FastAPI(title="CPNS 2026 RAG Search", version="0.1.0")
allowed_origins = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "").split(",") if origin.strip()]
if allowed_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=allowed_origins,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )


class SearchRequest(BaseModel):
    query: str = Field(min_length=2, max_length=1000)
    instansi: str | None = None
    top_k: int = Field(default=6, ge=1, le=20)
    strict_instansi: bool = Field(default=True, description="Jika true, acuan dibatasi hanya dokumen instansi yang diminta (tidak dicampur instansi lain).")


@app.get("/api/health")
def health():
    return {"status": "ok", "index": (ROOT / "output" / "03_chunks.jsonl").exists()}


@app.get("/api/instansi")
def instansi_list():
    return {"instansi": INSTANSI_OPTIONS}


@app.get("/api/eval-questions")
def eval_questions():
    return {"questions": EVAL_QUESTIONS}


@app.post("/api/search")
def api_search(req: SearchRequest):
    results = search(req.query, req.instansi, req.top_k, strict_instansi=req.strict_instansi)
    return {
        "query": req.query,
        "instansi": req.instansi,
        "strict_instansi": req.strict_instansi,
        "catatan": "Hasil adalah retrieval halaman acuan (bukan jawaban final). Verifikasi ke dokumen/halaman sumber; chunk needs_review/ocr mungkin mengandung noise.",
        "results": results,
    }

# --- UI chat sederhana (tanpa dependensi tambahan) ---
INSTANSI_OPTIONS = sorted({r["instansi"] for r in
    (json.loads(x) for x in (ROOT / "output" / "03_chunks.jsonl").read_text(encoding="utf-8").splitlines() if x)})

def _load_eval_questions() -> list[dict]:
    path = ROOT / 'eval' / 'questions.jsonl'
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out

EVAL_QUESTIONS = _load_eval_questions()

def _ui_html() -> str:
    return """<!doctype html>
<html><head><meta charset="utf-8"><title>CPNS 2026 RAG Chat</title>
<style>
body{font-family:Segoe UI,Arial,sans-serif;margin:24px;background:#f5f6fa;color:#222}
h1{font-size:20px}
input,select,button{width:100%;padding:8px;margin:4px 0;border:1px solid #bbb;border-radius:6px}
button{background:#2563eb;color:#fff;border:none;padding:10px;border-radius:6px;cursor:pointer}
.result{border:1px solid #ddd;background:#fff;border-radius:8px;padding:10px;margin:8px 0}
.result .bad{color:#b91c1c;font-weight:600}
.result .ok{color:#15803d;font-weight:600}
.catatan{background:#fff7ed;border:1px solid #fdba74;padding:8px;border-radius:6px;margin:8px 0;font-size:13px}
details{margin:8px 0}
summary{cursor:pointer;font-weight:600}
pre{background:#f3f4f6;padding:8px;border-radius:6px;max-height:200px;overflow:auto;font-size:12px;white-space:pre-wrap}
.qbtn{background:#e5e7eb;color:#111;text-align:left;font-size:12px;margin:2px 0}
</style></head><body>
<h1>CPNS 2026 RAG Chat</h1>
<label>Instansi (wajib untuk grounding ketat):</label>
<select id="instansi"></select>
<label>Pertanyaan:</label>
<input id="query" placeholder="cth: syarat pendidikan CPNS">
<button onclick="fillQuestions()">Isi Pertanyaan Eval</button>
<button onclick="search()">Cari</button>
<details><summary>Daftar pertanyaan eval (klik untuk auto-fill)</summary><div id="qList"></div></details>
<div id="out"></div>
<script>
const instansi = document.getElementById('instansi');
const query = document.getElementById('query');
const out = document.getElementById('out');
const qList = document.getElementById('qList');
window.__evalQs = [];
fetch('/api/instansi').then(r=>r.json()).then(a=>{for(const x of a.instansi) instansi.innerHTML += '<option>'+x+'</option>';});
fetch('/api/eval-questions').then(r=>r.json()).then(a=>{
  window.__evalQs = a.questions || [];
  qList.innerHTML = '';
  for(const q of window.__evalQs){
    const b=document.createElement('button');
    b.className='qbtn';
    b.textContent = q.id+' ['+(q.instansi||'-')+'] - '+q.pertanyaan;
    b.onclick = ()=>{ query.value=q.pertanyaan; if(q.instansi){ instansi.value=q.instansi; } };
    qList.appendChild(b);
  }
});
function fillQuestions(){ if(window.__evalQs && window.__evalQs.length){ const q=window.__evalQs[0]; query.value=q.pertanyaan; if(q.instansi) instansi.value=q.instansi; } }
async function search(){
  const inst = instansi.value;
  if(!inst){out.innerHTML='<p>Pilih instansi dulu.</p>';return;}
  const res = await fetch('/api/search',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:query.value,instansi:inst,top_k:6})});
  const data = await res.json();
  out.innerHTML = '<div class="catatan">'+data.catatan+'</div>';
  for(const r of data.results){
    const bad = r.needs_review || r.ocr ? ' <span class="bad">needs_review/ocr</span>' : ' <span class="ok">OK</span>';
    const src = r.url_sumber ? '<p>Sumber: <a href="'+r.url_sumber+'" target="_blank">'+r.url_sumber+'</a></p>' : '';
    out.innerHTML += '<div class="result"><b>'+r.judul_dokumen+'</b> hal. '+r.halaman+'-'+(r.halaman_sampai||r.halaman)+bad
      +'<details><summary>Detail chunk '+r.chunk_id+'</summary><pre>'+(r.text||'').replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c])).slice(0,1200)+'</pre>'+src+'</details></div>';
  }
}
</script></body></html>"""

@app.get("/ui")
def ui():
    return HTMLResponse(content=_ui_html())

from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from src.rag.service import ask

app = FastAPI(title="FinSight AI", version="1.0.0")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ask")
def ask_question(request: AskRequest) -> dict:
    return ask(request.question)


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return r'''<!doctype html>
<html><head><meta charset="utf-8"><title>FinSight AI</title>
<style>
body{font-family:Arial,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;background:#f7f7f8;color:#202124}
.card{background:white;border:1px solid #ddd;border-radius:12px;padding:24px;margin-bottom:20px}
textarea{width:100%;min-height:90px;padding:12px;box-sizing:border-box}button{padding:10px 18px;margin-top:10px;cursor:pointer}
pre{white-space:pre-wrap;background:#f2f3f5;padding:14px;border-radius:8px}.muted{color:#666}
</style></head>
<body><div class="card"><h1>FinSight AI</h1>
<p>Ask grounded questions across structured forecast data and financial commentary.</p>
<textarea id="q">Why did Cloud revenue underperform in March 2026?</textarea><br><button onclick="go()">Ask</button></div>
<div class="card"><h3>Answer</h3><pre id="answer">Ready.</pre><p class="muted" id="meta"></p></div>
<script>
async function go(){const q=document.getElementById('q').value; document.getElementById('answer').textContent='Working...';
const r=await fetch('/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})});
const d=await r.json();document.getElementById('answer').textContent=d.answer;
document.getElementById('meta').textContent='Mode: '+d.mode+' | Sources: '+d.sources.map(x=>x.document_id).join(', ');}
</script></body></html>'''

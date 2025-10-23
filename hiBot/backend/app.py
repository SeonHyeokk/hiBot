# backend/app.py

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from typing import List, Dict, Any
from rapidfuzz import fuzz, process
import json, time, os
import markdown2

app = FastAPI(title="KHIS Chatbot (Local)")

# 경로 설정
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
FAQ_PATH = os.path.abspath(os.path.join(BASE_DIR, "../data/faq.json"))
FRONT_DIR = os.path.abspath(os.path.join(BASE_DIR, "../frontend"))

# FAQ 로드
with open(FAQ_PATH, "r", encoding="utf-8") as f:
    FAQ: List[Dict[str, Any]] = json.load(f)

class Query(BaseModel):
    text: str

def keyword_match(q: str, item: Dict[str, Any]) -> bool:
    qn = q.lower()
    return any(kw.lower() in qn for kw in item.get("keywords", []))

def fuzzy_best(q: str, candidates: List[str]):
    return process.extractOne(q, candidates, scorer=fuzz.partial_ratio, processor=lambda s: s.lower())

def to_html(md_text: str) -> str:
    return markdown2.markdown(md_text)

@app.get("/api/health")
def health():
    return {"status": "ok"}

@app.post("/api/ask")
def ask(query: Query):
    q = query.text.strip()
    if not q:
        raise HTTPException(status_code=400, detail="empty query")

    # # 1) 키워드 매칭
    # for faq in FAQ:
    #     if keyword_match(q, faq):
    #         return {"answer_html": to_html(faq["answer"]), "matched_type": "keyword"}

    # 2) Fuzzy 매칭
    candidates = [it["question"] for it in FAQ]

    best = fuzzy_best(q, candidates)
    print(best)
    if best and best[1] >= 75:
        idx = candidates.index(best[0])
        return {"answer_html": to_html(FAQ[idx]["answer"]), "matched_type": f"fuzzy:{best[1]}"}

    # 3) 미응답 처리
    # fallback = "죄송합니다. 이와 관련된 문의는 인재개발팀으로 부탁드립니다."
    # return {"answer_html": to_html(fallback), "matched_type": "fallback"}
    return {"answer_html": best[0], "matched_type": "fallback"}

# 루트 접근 시 /ui/로 리다이렉트
@app.get("/")
def root():
    return RedirectResponse(url="/ui/")

# 정적 파일(프론트) 서빙: http://127.0.0.1:8000/ui/
app.mount("/ui", StaticFiles(directory=FRONT_DIR, html=True), name="ui")

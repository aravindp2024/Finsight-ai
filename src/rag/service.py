from __future__ import annotations

from functools import lru_cache
from src.analytics.engine import analytical_context
from src.llm.provider import generate_answer
from src.rag.retriever import LocalRetriever


@lru_cache(maxsize=1)
def get_retriever() -> LocalRetriever:
    return LocalRetriever()


def ask(question: str) -> dict:
    structured = analytical_context(question)
    docs = get_retriever().search(question, top_k=3)
    answer, mode = generate_answer(question, structured, docs)
    return {
        "question": question,
        "answer": answer,
        "mode": mode,
        "sources": [
            {"document_id": d.document_id, "title": d.title, "score": round(d.score, 4)} for d in docs
        ],
        "structured_context": structured,
    }

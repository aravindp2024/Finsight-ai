from __future__ import annotations

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.rag.retriever import LocalRetriever


def evaluate() -> dict:
    cases = json.loads((ROOT / "evaluation" / "questions.json").read_text())
    retriever = LocalRetriever()
    correct_at_1 = 0
    correct_at_3 = 0
    details = []
    for case in cases:
        docs = retriever.search(case["question"], top_k=3)
        ids = [d.document_id for d in docs]
        top1 = ids[0] if ids else None
        if top1 == case["expected_source"]:
            correct_at_1 += 1
        if case["expected_source"] in ids:
            correct_at_3 += 1
        details.append({"question": case["question"], "expected": case["expected_source"], "retrieved": ids})
    n = len(cases)
    return {
        "cases": n,
        "retrieval_accuracy_at_1": round(correct_at_1 / n, 3),
        "retrieval_recall_at_3": round(correct_at_3 / n, 3),
        "details": details,
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))

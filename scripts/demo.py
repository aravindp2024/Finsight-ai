from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.rag.service import ask

QUESTIONS = [
    "Why did Cloud revenue underperform in March 2026?",
    "Which business unit had the largest forecast variance in Q1 2026?",
    "What are the risks for Data & AI?",
]

if __name__ == "__main__":
    for q in QUESTIONS:
        result = ask(q)
        print("\nQUESTION:", q)
        print("MODE:", result["mode"])
        print("ANSWER:\n", result["answer"])
        print("SOURCES:", [s["document_id"] for s in result["sources"]])

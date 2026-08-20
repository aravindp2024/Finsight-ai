from src.rag.retriever import LocalRetriever
from src.rag.service import ask


def test_retrieval_cloud_march():
    docs = LocalRetriever().search("Cloud revenue March 2026 delayed migrations capacity constraints", top_k=2)
    assert docs
    assert docs[0].document_id == "FIN-2026-03-CLOUD"


def test_grounded_answer_without_api_key(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    result = ask("Why did Cloud revenue underperform in March 2026?")
    assert result["mode"] == "local-grounded"
    assert "delayed enterprise migrations" in result["answer"].lower()
    assert "FIN-2026-03-CLOUD" in result["answer"]
    assert "forecast" in result["structured_context"].lower()

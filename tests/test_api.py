from src.api.main import health, ask_question, AskRequest, home


def test_health():
    assert health() == {"status": "ok"}


def test_ask_endpoint_function():
    result = ask_question(AskRequest(question="What are the risks for Data & AI?"))
    assert result["answer"]
    assert result["sources"]


def test_home_ui():
    html = home()
    assert "FinSight AI" in html
    assert "fetch('/ask'" in html

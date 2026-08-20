from __future__ import annotations

import os


def generate_answer(question: str, structured_context: str, retrieved_docs: list) -> tuple[str, str]:
    """Return (answer, mode). Uses OpenAI when configured; deterministic grounded fallback otherwise."""
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-5.6-luna")
    doc_context = "\n\n".join(
        f"[{d.document_id}] {d.title}: {d.content}" for d in retrieved_docs
    )
    context = "\n\n".join(x for x in [structured_context, "Retrieved commentary:\n" + doc_context if doc_context else ""] if x)

    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key)
            response = client.responses.create(
                model=model,
                instructions=(
                    "You are a financial analytics assistant. Answer only from the supplied context. "
                    "If context is insufficient, say so. Cite document IDs in square brackets when using commentary."
                ),
                input=f"Question: {question}\n\nContext:\n{context}",
            )
            return response.output_text, "openai"
        except Exception as exc:
            # A public demo should not crash when an optional provider is unavailable.
            provider_error = f"OpenAI provider unavailable ({type(exc).__name__}); using local grounded mode."
        else:
            provider_error = ""
    else:
        provider_error = ""

    parts = []
    if structured_context:
        parts.append(structured_context.replace("Structured financial metrics:\n", ""))
    if retrieved_docs:
        best = retrieved_docs[0]
        parts.append(f"Business commentary: {best.content} [{best.document_id}]")
    if not parts:
        parts.append("I do not have enough grounded data to answer that question.")
    answer = "\n\n".join(parts)
    if provider_error:
        answer += f"\n\nNote: {provider_error}"
    return answer, "local-grounded"

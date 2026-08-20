# API

The application exposes a small REST interface through FastAPI.

## Base URL

Local development:

```text
http://127.0.0.1:8000
```

FastAPI-generated interactive documentation is available at:

```text
http://127.0.0.1:8000/docs
```

## `GET /health`

Returns service health.

### Response

```json
{
  "status": "ok"
}
```

## `POST /ask`

Submits a natural-language financial question.

### Request

```json
{
  "question": "Why did Cloud revenue underperform in March 2026?"
}
```

Constraints:

- minimum question length: 3 characters
- maximum question length: 500 characters

### Response shape

```json
{
  "question": "Why did Cloud revenue underperform in March 2026?",
  "answer": "...",
  "mode": "local-grounded",
  "sources": [
    {
      "document_id": "FIN-2026-03-CLOUD",
      "title": "March 2026 Cloud Business Commentary",
      "score": 0.0
    }
  ],
  "structured_context": "..."
}
```

### Response fields

| Field | Description |
|---|---|
| `question` | Original submitted question |
| `answer` | Grounded response |
| `mode` | `local-grounded` or `openai` |
| `sources` | Retrieved commentary metadata and similarity scores |
| `structured_context` | Deterministic analytical context supplied to the response layer |

Similarity scores are retrieval-ranking signals and should not be interpreted as calibrated probabilities.

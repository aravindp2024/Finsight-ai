# FinSight AI

FinSight AI is a local-first reference application for analyzing financial actuals, forecasts, and business commentary through a single natural-language interface. It combines deterministic SQL analytics with retrieval over unstructured commentary and can optionally use the OpenAI Responses API to synthesize grounded answers.

The project is designed to be reproducible without cloud infrastructure or an API key. All sample financial data is synthetic and generated deterministically.

## Key capabilities

- Generates synthetic actual and forecast revenue across business units, products, regions, and months.
- Simulates watermark-based incremental ingestion into a Bronze layer.
- Builds a SQLite star schema with dimensions and a financial performance fact table.
- Computes actuals, forecasts, absolute variance, and percentage variance through SQL.
- Retrieves relevant financial commentary with TF-IDF and cosine similarity.
- Combines structured metrics and retrieved commentary into a grounded RAG context.
- Runs in deterministic local mode by default and supports optional OpenAI-generated answers.
- Exposes a FastAPI service and lightweight browser interface.
- Includes automated tests, retrieval evaluation, Docker packaging, and GitHub Actions CI.

## Architecture

```mermaid
flowchart LR
    A[Synthetic Financial Source] --> B[Incremental Ingestion]
    B --> C[Bronze Layer]
    C --> D[Star Schema]
    D --> E[Structured Analytics]

    F[Financial Commentary] --> G[TF-IDF Retrieval]
    G --> H[RAG Service]
    E --> H

    H --> I{LLM configured?}
    I -->|No| J[Local Grounded Response]
    I -->|Yes| K[OpenAI Responses API]

    J --> L[FastAPI]
    K --> L
    L --> M[Browser UI / REST Client]
```

See [docs/architecture.md](docs/architecture.md) for component responsibilities and the Azure deployment mapping.


## Demo

### Grounded financial analysis

FinSight AI combines structured financial metrics with retrieved business commentary to answer natural-language financial questions with grounded context and source references.

![FinSight AI grounded financial analysis](docs/Screenshots/FinSight_Ground_Analysis.png)

### Variance analysis

FinSight AI can compare financial performance across business units and identify significant forecast variances.

![FinSight AI variance analysis](docs/Screenshots/Variance_Analysis.png)

### Automated testing

The project includes automated tests covering the analytics engine, API, incremental ingestion, RAG pipeline, evaluation, and supporting components.

![FinSight AI automated test results](docs/Screenshots/Test_Results.png)

## Repository structure

```text
finsight-ai/
├── .github/workflows/       # Continuous integration
├── data/
│   ├── documents/           # Synthetic business commentary
│   └── raw/                 # Synthetic source datasets
├── docs/                    # Architecture and design documentation
├── evaluation/              # Retrieval evaluation dataset and runner
├── scripts/                 # Setup and demo entry points
├── sql/                     # Analytical SQL examples
├── src/
│   ├── analytics/           # Structured financial analytics
│   ├── api/                 # FastAPI application
│   ├── data/                # Synthetic data generation
│   ├── db/                  # Star-schema construction
│   ├── ingestion/           # Watermark-based ingestion
│   ├── llm/                 # Optional LLM provider
│   └── rag/                 # Retrieval and orchestration
├── tests/                   # Automated test suite
├── .env.example
├── Dockerfile
├── pyproject.toml
├── requirements.txt
└── requirements-llm.txt
```

Runtime artifacts such as the Bronze dataset, watermark state, and SQLite database are generated locally and are not committed to source control.

## Data model

The analytical layer uses a star schema:

- `dim_date`
- `dim_region`
- `dim_business_unit`
- `dim_product`
- `fact_financial_performance`

The fact table contains actual revenue, forecast revenue, absolute variance, and variance percentage at the month/region/business-unit/product grain.

See [docs/data-model.md](docs/data-model.md) for the grain, keys, and metric definitions.

## Getting started

### Prerequisites

- Python 3.10 or later
- Git
- Optional: Docker
- Optional: OpenAI API key for model-generated responses

### Local setup

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python scripts/setup_project.py
pytest -q
uvicorn src.api.main:app --reload
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/setup_project.py
pytest -q
uvicorn src.api.main:app --reload
```

Open `http://127.0.0.1:8000` after the server starts.

## Execution modes

### Local grounded mode

No additional configuration is required. The application uses the retrieved documents and structured financial context to produce a deterministic grounded response. This mode is useful for local development, testing, and CI because it has no external dependency.

### OpenAI mode

Install the optional dependency:

```bash
pip install -r requirements-llm.txt
```

Set the required environment variables using your shell or a local environment manager:

```text
OPENAI_API_KEY=<your-api-key>
OPENAI_MODEL=gpt-5.6-luna
```

The application automatically uses the OpenAI provider when `OPENAI_API_KEY` is present. API keys must never be committed to the repository.

## API

### Health check

```http
GET /health
```

Example response:

```json
{
  "status": "ok"
}
```

### Ask a question

```http
POST /ask
Content-Type: application/json

{
  "question": "Why did Cloud revenue underperform in March 2026?"
}
```

The response contains:

- the generated or deterministic answer
- execution mode
- retrieved source documents and similarity scores
- structured financial context used by the service

See [docs/api.md](docs/api.md) for the complete request/response contract.

## Example questions

- Why did Cloud revenue underperform in March 2026?
- Which business unit had the largest forecast variance in Q1 2026?
- What are the main risks for Data & AI?
- Summarize the Security business commentary.

## Testing

Run the complete test suite:

```bash
pytest -q
```

The tests cover data generation, incremental ingestion, schema creation, financial calculations, document retrieval, RAG orchestration, API behavior, and evaluation logic.

## Retrieval evaluation

Run the labeled retrieval evaluation:

```bash
python evaluation/evaluate.py
```

The evaluation reports `accuracy@1` and `recall@3` against the included synthetic question set. See [docs/evaluation.md](docs/evaluation.md) for metric definitions and limitations.

## Docker

Build and run the local-grounded application:

```bash
docker build -t finsight-ai .
docker run --rm -p 8000:8000 finsight-ai
```

To use an external LLM provider in a container, install the optional provider dependency in a derived image or adapt the Dockerfile for that deployment environment, then inject credentials at runtime rather than baking them into the image.

## Design notes

This implementation intentionally separates structured analytics from unstructured retrieval:

- SQL remains responsible for deterministic financial calculations.
- Retrieval supplies business commentary relevant to the user question.
- The RAG service combines both contexts before response synthesis.
- The LLM provider is optional so the core data and retrieval pipeline can be tested without network access.

See [docs/rag-design.md](docs/rag-design.md) for the retrieval and grounding flow.

## Azure deployment mapping

The local components map cleanly to managed Azure services:

| Local component | Azure equivalent |
|---|---|
| CSV/source generation | Operational source / Azure Data Factory ingestion |
| Local Bronze files | Azure Data Lake Storage Gen2 |
| Python transformations | Azure Databricks or Synapse Spark |
| SQLite analytical model | Azure SQL, Fabric Warehouse, or Synapse |
| TF-IDF retrieval | Azure AI Search vector/hybrid retrieval |
| OpenAI provider | Azure OpenAI model deployment |
| FastAPI | Azure Container Apps or App Service |
| GitHub Actions | GitHub Actions or Azure DevOps Pipelines |

The local implementation is not intended to emulate every production concern such as identity, private networking, secrets management, autoscaling, or centralized observability.

## Limitations

- All included financial data and commentary are synthetic.
- TF-IDF is a lightweight lexical retriever, not a dense embedding model.
- The local SQLite model is intended for development-scale workloads.
- Authentication and authorization are not implemented.
- The sample evaluation set is intentionally small and should not be treated as a production-quality benchmark.

## Future enhancements

- Replace lexical retrieval with dense embeddings and hybrid search.
- Add Bronze/Silver/Gold transformations using PySpark.
- Add CDC simulation alongside watermark ingestion.
- Add authentication, request tracing, and prompt/response observability.
- Add model and retrieval evaluation with a larger benchmark dataset.
- Add production deployment templates for Azure infrastructure.

## License

This project is licensed under the [MIT License](LICENSE).

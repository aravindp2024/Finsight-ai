# Architecture

## Overview

The application combines two independent evidence paths before producing a response:

1. **Structured analytics** for deterministic financial metrics.
2. **Unstructured retrieval** for business commentary and explanatory context.

Keeping these paths separate prevents the language model from being responsible for financial calculations that can be produced deterministically in SQL.

```mermaid
flowchart TD
    A[Synthetic source data] --> B[Watermark ingestion]
    B --> C[Bronze CSV]
    A --> D[Star-schema builder]
    D --> E[(SQLite analytical model)]
    E --> F[Analytics engine]

    G[Financial commentary] --> H[TF-IDF vectorizer]
    H --> I[Cosine-similarity retriever]

    F --> J[RAG service]
    I --> J
    J --> K[LLM provider abstraction]
    K --> L[Local grounded mode]
    K --> M[OpenAI Responses API]
    L --> N[FastAPI]
    M --> N
    N --> O[Browser UI / REST clients]
```

## Component responsibilities

### Data generation

`src/data/generate_data.py` creates deterministic synthetic monthly financial data and a small commentary corpus. A fixed random seed makes local runs reproducible.

### Incremental ingestion

`src/ingestion/incremental.py` simulates a source watermark using `record_id`. Each run loads only records with an identifier greater than the persisted watermark and advances the watermark after a successful append.

This is a simplified local representation of a common incremental-ingestion pattern. It does not implement distributed locking, transactional checkpoints, or late-arriving-event handling.

### Analytical model

`src/db/build_db.py` creates a SQLite star schema from the generated source dataset. Dimension surrogate keys are assigned locally and the fact table stores the measures required for variance analysis.

### Structured analytics

`src/analytics/engine.py` interprets supported question patterns and queries the analytical model for deterministic metrics. The returned text is treated as structured context by the RAG layer.

### Retrieval

`src/rag/retriever.py` vectorizes commentary with TF-IDF and ranks documents with cosine similarity. The retriever returns source metadata and similarity scores with each result.

### RAG orchestration

`src/rag/service.py` collects structured analytical context and the top retrieved documents, then sends both to the response provider.

### Response provider

`src/llm/provider.py` supports two modes:

- `local-grounded`: deterministic composition for offline development and CI.
- `openai`: model-generated synthesis when an API key is configured.

The provider instructs the model to answer only from supplied context and to cite commentary document identifiers.

### API

`src/api/main.py` exposes health and question-answering endpoints through FastAPI and serves a minimal browser interface at the root route.

## Data flow

1. `scripts/setup_project.py` generates synthetic source data.
2. The watermark process creates/updates the Bronze dataset.
3. The database builder creates the analytical star schema.
4. A user submits a question to `POST /ask`.
5. The analytics engine determines whether deterministic financial context is available.
6. The retriever ranks commentary documents relevant to the question.
7. The RAG service combines both evidence sources.
8. The configured provider returns the answer and execution mode.
9. The API returns the answer, structured context, and source metadata.

## Azure mapping

| Local implementation | Azure-oriented implementation |
|---|---|
| CSV/source generation | Operational sources + Azure Data Factory |
| Bronze CSV | ADLS Gen2 Bronze zone |
| pandas/local Python | Azure Databricks or Synapse Spark |
| SQLite | Azure SQL, Fabric Warehouse, or Synapse |
| TF-IDF/cosine retrieval | Azure AI Search vector + hybrid search |
| Environment-variable API key | Key Vault + managed identity / application configuration |
| OpenAI provider | Azure OpenAI deployment |
| FastAPI process | Azure Container Apps or App Service |
| Local logs | Application Insights / Azure Monitor |
| GitHub Actions | GitHub Actions or Azure DevOps Pipelines |

The mapping is architectural rather than deployment-equivalent. Production implementation would additionally require identity, network isolation, secrets management, monitoring, scaling, backup/recovery, and data-governance controls.

# RAG Design

## Objective

The retrieval-augmented generation layer answers questions using two evidence types:

- numerical metrics from the structured analytical model
- explanatory text from financial commentary

The model is not expected to invent or independently calculate financial values when deterministic SQL context is available.

## Retrieval flow

1. Commentary documents are loaded from `data/documents/financial_commentary.csv`.
2. Title and content are converted into TF-IDF vectors.
3. The user question is transformed with the same vectorizer.
4. Cosine similarity ranks the commentary documents.
5. The top results are returned with document IDs, titles, content, and scores.

TF-IDF was selected for the local implementation because it is deterministic, lightweight, transparent, and requires no external model or vector database.

## Grounding flow

For every question, the RAG service:

1. requests any available structured financial context from the analytics engine
2. retrieves the top commentary documents
3. constructs a context package containing both evidence types
4. invokes the response provider
5. returns the source metadata with the final response

When OpenAI mode is active, the provider instructs the model to use only the supplied context and to cite commentary document IDs in square brackets.

## Local grounded mode

The deterministic fallback is intentionally simple. It exposes the same structured and retrieved evidence without requiring a model call. This keeps automated tests and CI independent of network access and provider availability.

It should not be interpreted as a substitute for model-based synthesis in a production RAG system.

## Production-oriented extensions

A production implementation could add:

- dense embeddings
- vector and keyword hybrid retrieval
- semantic reranking
- metadata filters
- query rewriting
- chunk-level retrieval
- citation-span tracking
- retrieval and answer-quality evaluation
- prompt/version observability
- safety and policy checks

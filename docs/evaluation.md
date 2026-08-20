# Retrieval Evaluation

The repository includes a small labeled evaluation set in `evaluation/questions.json` and an evaluation runner in `evaluation/evaluate.py`.

Run it with:

```bash
python evaluation/evaluate.py
```

## Metrics

### Accuracy@1

The fraction of evaluation questions for which the expected commentary document is ranked first.

### Recall@3

The fraction of evaluation questions for which the expected commentary document appears anywhere in the top three retrieved results.

## Scope

The included benchmark is deliberately small and synthetic. Its purpose is regression testing of the retrieval implementation rather than estimating real-world RAG quality.

A production evaluation should contain a broader question distribution, hard negatives, ambiguous questions, expected structured facts, answer-level scoring, and human review.

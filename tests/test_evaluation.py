from evaluation.evaluate import evaluate


def test_retrieval_evaluation():
    result = evaluate()
    assert result["cases"] == 4
    assert result["retrieval_accuracy_at_1"] >= 0.75
    assert result["retrieval_recall_at_3"] == 1.0

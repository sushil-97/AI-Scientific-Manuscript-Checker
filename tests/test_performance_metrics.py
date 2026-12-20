import pytest

from evaluation.metrics import calculate_performance_metrics


def test_standard_performance_metrics():
    confusion_matrix = {
        "TP": 80,
        "TN": 90,
        "FP": 10,
        "FN": 20,
        "ABSTENTION": 0,
    }

    result = calculate_performance_metrics(confusion_matrix)

    assert result["precision"] == pytest.approx(80 / 90)
    assert result["recall"] == pytest.approx(0.8)
    assert result["f1_score"] == pytest.approx(160 / 190)
    assert result["accuracy"] == pytest.approx(0.85)


def test_perfect_performance_metrics():
    confusion_matrix = {
        "TP": 50,
        "TN": 50,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }

    result = calculate_performance_metrics(confusion_matrix)

    assert result == {
        "precision": 1.0,
        "recall": 1.0,
        "f1_score": 1.0,
        "accuracy": 1.0,
    }


def test_zero_denominator_performance_metrics():
    confusion_matrix = {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }

    result = calculate_performance_metrics(confusion_matrix)

    assert result == {
        "precision": 0.0,
        "recall": 0.0,
        "f1_score": 0.0,
        "accuracy": 0.0,
    }


def test_completely_incorrect_performance_metrics():
    confusion_matrix = {
        "TP": 0,
        "TN": 0,
        "FP": 50,
        "FN": 50,
        "ABSTENTION": 0,
    }

    result = calculate_performance_metrics(confusion_matrix)

    assert result == {
        "precision": 0.0,
        "recall": 0.0,
        "f1_score": 0.0,
        "accuracy": 0.0,
    }


def test_abstentions_excluded_from_performance_metrics():
    confusion_matrix = {
        "TP": 50,
        "TN": 50,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 20,
    }

    result = calculate_performance_metrics(confusion_matrix)

    assert result == {
        "precision": 1.0,
        "recall": 1.0,
        "f1_score": 1.0,
        "accuracy": 1.0,
    }

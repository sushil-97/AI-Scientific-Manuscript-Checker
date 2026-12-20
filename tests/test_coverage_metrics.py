import pytest

from evaluation.metrics import calculate_coverage_metrics


def test_standard_coverage_metrics():
    confusion_matrix = {
        "TP": 40,
        "TN": 30,
        "FP": 5,
        "FN": 5,
        "ABSTENTION": 20,
    }

    result = calculate_coverage_metrics(confusion_matrix)

    assert result["total_cases"] == 100
    assert result["evaluated_cases"] == 80
    assert result["abstained_cases"] == 20
    assert result["coverage"] == pytest.approx(0.8)
    assert result["abstention_rate"] == pytest.approx(0.2)


def test_full_evaluation_coverage():
    confusion_matrix = {
        "TP": 40,
        "TN": 40,
        "FP": 10,
        "FN": 10,
        "ABSTENTION": 0,
    }

    result = calculate_coverage_metrics(confusion_matrix)

    assert result["total_cases"] == 100
    assert result["evaluated_cases"] == 100
    assert result["abstained_cases"] == 0
    assert result["coverage"] == 1.0
    assert result["abstention_rate"] == 0.0


def test_complete_abstention():
    confusion_matrix = {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 100,
    }

    result = calculate_coverage_metrics(confusion_matrix)

    assert result["total_cases"] == 100
    assert result["evaluated_cases"] == 0
    assert result["abstained_cases"] == 100
    assert result["coverage"] == 0.0
    assert result["abstention_rate"] == 1.0


def test_empty_coverage_metrics():
    confusion_matrix = {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }

    result = calculate_coverage_metrics(confusion_matrix)

    assert result == {
        "total_cases": 0,
        "evaluated_cases": 0,
        "abstained_cases": 0,
        "coverage": 0.0,
        "abstention_rate": 0.0,
    }


def test_coverage_and_abstention_rate_sum():
    confusion_matrix = {
        "TP": 25,
        "TN": 30,
        "FP": 10,
        "FN": 5,
        "ABSTENTION": 30,
    }

    result = calculate_coverage_metrics(confusion_matrix)

    assert (
        result["coverage"] + result["abstention_rate"]
    ) == pytest.approx(1.0)

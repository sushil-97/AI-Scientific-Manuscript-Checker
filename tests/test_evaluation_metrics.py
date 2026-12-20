import pytest

from evaluation.metrics import calculate_evaluation_metrics


def test_unified_evaluation_metrics():
    expected = [
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "POTENTIAL_DISCREPANCY",
    ]

    predicted = [
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
    ]

    result = calculate_evaluation_metrics(
        expected, predicted
    )

    assert result["confusion_matrix"] == {
        "TP": 1,
        "TN": 1,
        "FP": 1,
        "FN": 1,
        "ABSTENTION": 1,
    }

    assert result["performance"] == {
        "precision": 0.5,
        "recall": 0.5,
        "f1_score": 0.5,
        "accuracy": 0.5,
    }

    assert result["coverage"] == {
        "total_cases": 5,
        "evaluated_cases": 4,
        "abstained_cases": 1,
        "coverage": 0.8,
        "abstention_rate": 0.2,
    }


def test_unified_evaluation_metrics_empty_inputs():
    result = calculate_evaluation_metrics([], [])

    assert result["confusion_matrix"] == {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }

    assert result["performance"] == {
        "precision": 0.0,
        "recall": 0.0,
        "f1_score": 0.0,
        "accuracy": 0.0,
    }

    assert result["coverage"] == {
        "total_cases": 0,
        "evaluated_cases": 0,
        "abstained_cases": 0,
        "coverage": 0.0,
        "abstention_rate": 0.0,
    }


def test_unified_evaluation_metrics_mismatched_lengths():
    with pytest.raises(ValueError):
        calculate_evaluation_metrics(
            ["CONSISTENT"],
            [],
        )


def test_unified_evaluation_metrics_output_structure():
    result = calculate_evaluation_metrics(
        ["CONSISTENT"],
        ["CONSISTENT"],
    )

    assert set(result.keys()) == {
        "confusion_matrix",
        "performance",
        "coverage",
        "abstention",
    }

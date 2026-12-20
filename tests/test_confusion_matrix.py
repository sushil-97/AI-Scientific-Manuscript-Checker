import pytest

from evaluation.metrics import calculate_confusion_matrix


@pytest.mark.parametrize(
    "expected,predicted,metric",
    [
        ("POTENTIAL_DISCREPANCY", "POTENTIAL_DISCREPANCY", "TP"),
        ("CONSISTENT", "CONSISTENT", "TN"),
        ("CONSISTENT", "POTENTIAL_DISCREPANCY", "FP"),
        ("POTENTIAL_DISCREPANCY", "CONSISTENT", "FN"),
        ("POTENTIAL_DISCREPANCY", "NOT_EVALUATED", "ABSTENTION"),
        ("NOT_EVALUATED", "CONSISTENT", "ABSTENTION"),
    ],
)
def test_individual_confusion_matrix_counts(
    expected, predicted, metric
):
    result = calculate_confusion_matrix(
        [expected], [predicted]
    )

    assert result[metric] == 1
    assert sum(result.values()) == 1


def test_empty_confusion_matrix():
    result = calculate_confusion_matrix([], [])

    assert result == {
        "TP": 0,
        "TN": 0,
        "FP": 0,
        "FN": 0,
        "ABSTENTION": 0,
    }


def test_mismatched_input_lengths():
    with pytest.raises(ValueError):
        calculate_confusion_matrix(
            ["POTENTIAL_DISCREPANCY", "CONSISTENT"],
            ["POTENTIAL_DISCREPANCY"],
        )

def test_mixed_classification_confusion_matrix():
    expected = [
        "POTENTIAL_DISCREPANCY",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
    ]

    predicted = [
        "POTENTIAL_DISCREPANCY",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "CONSISTENT",
    ]

    result = calculate_confusion_matrix(
        expected, predicted
    )

    assert result == {
        "TP": 2,
        "TN": 1,
        "FP": 1,
        "FN": 1,
        "ABSTENTION": 2,
    }

    assert sum(result.values()) == len(expected)


def calculate_performance_metrics(confusion_matrix):
    tp = confusion_matrix["TP"]
    tn = confusion_matrix["TN"]
    fp = confusion_matrix["FP"]
    fn = confusion_matrix["FN"]

    precision = (
        tp / (tp + fp)
        if (tp + fp) > 0
        else 0.0
    )

    recall = (
        tp / (tp + fn)
        if (tp + fn) > 0
        else 0.0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    accuracy = (
        (tp + tn) / (tp + tn + fp + fn)
        if (tp + tn + fp + fn) > 0
        else 0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "accuracy": accuracy,
    }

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

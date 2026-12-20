import pytest

from evaluation.metrics import calculate_confusion_matrix


@pytest.mark.parametrize(
    "expected,predicted,metric",
    [
        ("POSITIVE", "POSITIVE", "TP"),
        ("NEGATIVE", "NEGATIVE", "TN"),
        ("NEGATIVE", "POSITIVE", "FP"),
        ("POSITIVE", "NEGATIVE", "FN"),
        ("POSITIVE", "NOT_EVALUATED", "ABSTENTION"),
        ("NOT_EVALUATED", "NEGATIVE", "ABSTENTION"),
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
            ["POSITIVE", "NEGATIVE"],
            ["POSITIVE"],
        )

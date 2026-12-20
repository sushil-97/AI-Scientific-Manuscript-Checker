import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.metrics import calculate_abstention_metrics

def test_correct_abstention():
    result = calculate_abstention_metrics(
        ["NOT_EVALUATED"],
        ["NOT_EVALUATED"]
    )

    assert result["correct_abstentions"] == 1
    assert result["missed_positive_evaluations"] == 0
    assert result["missed_negative_evaluations"] == 0
    assert result["unexpected_evaluations"] == 0


def test_missed_positive_evaluation():
    result = calculate_abstention_metrics(
        ["POTENTIAL_DISCREPANCY"],
        ["NOT_EVALUATED"]
    )

    assert result["correct_abstentions"] == 0
    assert result["missed_positive_evaluations"] == 1
    assert result["missed_negative_evaluations"] == 0
    assert result["unexpected_evaluations"] == 0


def test_missed_negative_evaluation():
    result = calculate_abstention_metrics(
        ["CONSISTENT"],
        ["NOT_EVALUATED"]
    )

    assert result["correct_abstentions"] == 0
    assert result["missed_positive_evaluations"] == 0
    assert result["missed_negative_evaluations"] == 1
    assert result["unexpected_evaluations"] == 0


def test_unexpected_evaluation():
    result = calculate_abstention_metrics(
        ["NOT_EVALUATED"],
        ["POTENTIAL_DISCREPANCY"]
    )

    assert result["correct_abstentions"] == 0
    assert result["missed_positive_evaluations"] == 0
    assert result["missed_negative_evaluations"] == 0
    assert result["unexpected_evaluations"] == 1


def test_mixed_abstention_classifications():
    expected = [
        "NOT_EVALUATED",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY"
    ]

    predicted = [
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "CONSISTENT",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY"
    ]

    result = calculate_abstention_metrics(
        expected,
        predicted
    )

    assert result["correct_abstentions"] == 1
    assert result["missed_positive_evaluations"] == 1
    assert result["missed_negative_evaluations"] == 1
    assert result["unexpected_evaluations"] == 1


def test_no_abstentions():
    result = calculate_abstention_metrics(
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"],
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"]
    )

    assert result == {
        "correct_abstentions": 0,
        "missed_positive_evaluations": 0,
        "missed_negative_evaluations": 0,
        "unexpected_evaluations": 0
    }


def test_empty_abstention_inputs():
    result = calculate_abstention_metrics([], [])

    assert result == {
        "correct_abstentions": 0,
        "missed_positive_evaluations": 0,
        "missed_negative_evaluations": 0,
        "unexpected_evaluations": 0
    }


def test_abstention_mismatched_input_lengths():
    with pytest.raises(ValueError):
        calculate_abstention_metrics(
            ["CONSISTENT"],
            []
        )

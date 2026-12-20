import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from evaluation.metrics import calculate_applicability_metrics


def test_all_applicable_cases_evaluated():
    result = calculate_applicability_metrics(
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"],
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"]
    )

    assert result["applicable_cases"] == 2
    assert result["evaluated_applicable_cases"] == 2
    assert result["missed_applicable_cases"] == 0
    assert result["applicable_coverage"] == 1.0


def test_missed_applicable_cases():
    result = calculate_applicability_metrics(
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"],
        ["NOT_EVALUATED", "NOT_EVALUATED"]
    )

    assert result["applicable_cases"] == 2
    assert result["evaluated_applicable_cases"] == 0
    assert result["missed_applicable_cases"] == 2
    assert result["applicable_coverage"] == 0.0


def test_correctly_abstained_cases():
    result = calculate_applicability_metrics(
        ["NOT_EVALUATED", "NOT_EVALUATED"],
        ["NOT_EVALUATED", "NOT_EVALUATED"]
    )

    assert result["non_applicable_cases"] == 2
    assert result["correctly_abstained_cases"] == 2
    assert result["unexpected_evaluations"] == 0
    assert result["correct_abstention_rate"] == 1.0


def test_unexpected_applicable_evaluations():
    result = calculate_applicability_metrics(
        ["NOT_EVALUATED", "NOT_EVALUATED"],
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"]
    )

    assert result["non_applicable_cases"] == 2
    assert result["correctly_abstained_cases"] == 0
    assert result["unexpected_evaluations"] == 2
    assert result["correct_abstention_rate"] == 0.0


def test_mixed_applicability_metrics():
    expected = [
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    predicted = [
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "CONSISTENT"
    ]

    result = calculate_applicability_metrics(
        expected,
        predicted
    )

    assert result["applicable_cases"] == 3
    assert result["non_applicable_cases"] == 2
    assert result["evaluated_applicable_cases"] == 2
    assert result["missed_applicable_cases"] == 1
    assert result["correctly_abstained_cases"] == 1
    assert result["unexpected_evaluations"] == 1
    assert result["applicable_coverage"] == pytest.approx(2 / 3)
    assert result["correct_abstention_rate"] == 0.5


def test_applicability_empty_inputs():
    result = calculate_applicability_metrics([], [])

    assert result == {
        "applicable_cases": 0,
        "non_applicable_cases": 0,
        "evaluated_applicable_cases": 0,
        "missed_applicable_cases": 0,
        "correctly_abstained_cases": 0,
        "unexpected_evaluations": 0,
        "applicable_coverage": 0.0,
        "correct_abstention_rate": 0.0
    }


def test_applicability_mismatched_input_lengths():
    with pytest.raises(ValueError):
        calculate_applicability_metrics(
            ["CONSISTENT"],
            []
        )


def test_applicability_without_non_applicable_cases():
    result = calculate_applicability_metrics(
        ["CONSISTENT"],
        ["CONSISTENT"]
    )

    assert result["non_applicable_cases"] == 0
    assert result["correct_abstention_rate"] == 0.0
    assert result["applicable_coverage"] == 1.0


def test_applicability_without_applicable_cases():
    result = calculate_applicability_metrics(
        ["NOT_EVALUATED"],
        ["NOT_EVALUATED"]
    )

    assert result["applicable_cases"] == 0
    assert result["applicable_coverage"] == 0.0
    assert result["correct_abstention_rate"] == 1.0


def test_applicability_coverage_independent_of_accuracy():
    result = calculate_applicability_metrics(
        ["POTENTIAL_DISCREPANCY", "CONSISTENT"],
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"]
    )

    assert result["applicable_cases"] == 2
    assert result["evaluated_applicable_cases"] == 2
    assert result["missed_applicable_cases"] == 0
    assert result["applicable_coverage"] == 1.0

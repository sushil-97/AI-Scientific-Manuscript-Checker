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
        "applicability",
    }

def test_unified_evaluation_abstention_breakdown():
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

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    assert result["abstention"] == {
        "correct_abstentions": 1,
        "missed_positive_evaluations": 1,
        "missed_negative_evaluations": 1,
        "unexpected_evaluations": 1
    }


def test_unified_abstention_count_consistency():
    expected = [
        "NOT_EVALUATED",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "CONSISTENT"
    ]

    predicted = [
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT"
    ]

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    total_abstentions = sum(
        result["abstention"].values()
    )

    assert total_abstentions == 4
    assert total_abstentions == result["confusion_matrix"]["ABSTENTION"]
    assert total_abstentions == result["coverage"]["abstained_cases"]


def test_unified_evaluation_without_abstentions():
    result = calculate_evaluation_metrics(
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"],
        ["CONSISTENT", "POTENTIAL_DISCREPANCY"]
    )

    assert result["abstention"] == {
        "correct_abstentions": 0,
        "missed_positive_evaluations": 0,
        "missed_negative_evaluations": 0,
        "unexpected_evaluations": 0
    }

    assert result["confusion_matrix"]["ABSTENTION"] == 0
    assert result["coverage"]["abstained_cases"] == 0
    assert result["coverage"]["coverage"] == 1.0

def test_unified_applicability_metrics():
    expected = [
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    predicted = [
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "CONSISTENT"
    ]

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    applicability = result["applicability"]

    assert applicability["applicable_cases"] == 3
    assert applicability["non_applicable_cases"] == 2
    assert applicability["evaluated_applicable_cases"] == 2
    assert applicability["missed_applicable_cases"] == 1
    assert applicability["correctly_abstained_cases"] == 1
    assert applicability["unexpected_evaluations"] == 1
    assert applicability["applicable_coverage"] == 2 / 3
    assert applicability["correct_abstention_rate"] == 0.5


def test_unified_applicability_abstention_consistency():
    expected = [
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    predicted = [
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "NOT_EVALUATED",
        "CONSISTENT"
    ]

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    applicability = result["applicability"]
    abstention = result["abstention"]

    assert applicability["missed_applicable_cases"] == (
        abstention["missed_positive_evaluations"]
        + abstention["missed_negative_evaluations"]
    )

    assert applicability["correctly_abstained_cases"] == (
        abstention["correct_abstentions"]
    )

    assert applicability["unexpected_evaluations"] == (
        abstention["unexpected_evaluations"]
    )


def test_unified_applicability_coverage_consistency():
    expected = [
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "CONSISTENT",
        "NOT_EVALUATED"
    ]

    predicted = [
        "CONSISTENT",
        "CONSISTENT",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    applicability = result["applicability"]
    coverage = result["coverage"]
    confusion = result["confusion_matrix"]

    assert (
        applicability["applicable_cases"]
        + applicability["non_applicable_cases"]
    ) == coverage["total_cases"]

    assert applicability["evaluated_applicable_cases"] == (
        coverage["evaluated_cases"]
    )

    assert applicability["evaluated_applicable_cases"] == (
        confusion["TP"]
        + confusion["TN"]
        + confusion["FP"]
        + confusion["FN"]
    )


def test_unified_perfect_applicable_coverage():
    expected = [
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    predicted = [
        "CONSISTENT",
        "POTENTIAL_DISCREPANCY",
        "NOT_EVALUATED",
        "NOT_EVALUATED"
    ]

    result = calculate_evaluation_metrics(
        expected,
        predicted
    )

    assert result["coverage"]["coverage"] == 0.5
    assert result["applicability"]["applicable_coverage"] == 1.0
    assert result["applicability"]["correct_abstention_rate"] == 1.0
    assert result["applicability"]["missed_applicable_cases"] == 0
    assert result["performance"]["accuracy"] == 1.0

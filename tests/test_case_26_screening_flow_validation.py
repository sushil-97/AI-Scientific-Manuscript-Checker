import pytest

from evaluation.validators import (
    matches_screening_flow_evidence,
    validate_screening_flow_evidence,
    classify_screening_flow_mismatch
)


@pytest.mark.parametrize(
    "screening_flow, expected_match",
    [
        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17
            },
            True,
            id="correct_evidence"
        ),

        pytest.param(
            {
                "screened": 70,
                "randomized": 52,
                "difference": 17
            },
            False,
            id="incorrect_screened_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 53,
                "difference": 17
            },
            False,
            id="incorrect_randomized_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 20
            },
            False,
            id="incorrect_difference"
        ),

        pytest.param(
            None,
            False,
            id="missing_evidence"
        )
    ]
)
def test_matches_screening_flow_evidence(
    screening_flow,
    expected_match
):
    result = matches_screening_flow_evidence(
        screening_flow,
        expected_screened=69,
        expected_randomized=52,
        expected_difference=17
    )

    assert result is expected_match



@pytest.mark.parametrize(
    "screening_flow, expected_match",
    [
        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            True,
            id="correct_evidence_and_interpretation"
        ),

        pytest.param(
            {
                "screened": 70,
                "randomized": 52,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            False,
            id="incorrect_screened_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 53,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            False,
            id="incorrect_randomized_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 20,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            False,
            id="incorrect_difference"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17,
                "interpretation": "POTENTIAL_DISCREPANCY"
            },
            False,
            id="incorrect_interpretation"
        ),

        pytest.param(
            None,
            False,
            id="missing_evidence"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17
            },
            False,
            id="missing_interpretation"
        )
    ]
)
def test_validate_screening_flow_evidence(
    screening_flow,
    expected_match
):
    result = validate_screening_flow_evidence(
        screening_flow,
        expected_screened=69,
        expected_randomized=52,
        expected_difference=17,
        expected_result="INFORMATIONAL_ONLY"
    )

    assert result is expected_match


@pytest.mark.parametrize(
    "screening_flow, expected_mismatch",
    [
        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            None,
            id="no_mismatch"
        ),

        pytest.param(
            {
                "screened": 70,
                "randomized": 52,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            "EVIDENCE_MISMATCH",
            id="incorrect_screened_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 53,
                "difference": 17,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            "EVIDENCE_MISMATCH",
            id="incorrect_randomized_count"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 20,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            "EVIDENCE_MISMATCH",
            id="incorrect_difference"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17,
                "interpretation": "POTENTIAL_DISCREPANCY"
            },
            "CLASSIFICATION_MISMATCH",
            id="incorrect_interpretation"
        ),

        pytest.param(
            None,
            "EVIDENCE_MISMATCH",
            id="missing_evidence"
        ),

        pytest.param(
            {
                "screened": 69,
                "randomized": 52,
                "difference": 17
            },
            "CLASSIFICATION_MISMATCH",
            id="missing_interpretation"
        ),

        pytest.param(
            {
                "screened": 70,
                "randomized": 52,
                "difference": 17,
                "interpretation": "POTENTIAL_DISCREPANCY"
            },
            "EVIDENCE_MISMATCH",
            id="evidence_and_classification_mismatch"
        )
    ]
)
def test_classify_screening_flow_mismatch(
    screening_flow,
    expected_mismatch
):
    result = classify_screening_flow_mismatch(
        screening_flow,
        expected_screened=69,
        expected_randomized=52,
        expected_difference=17,
        expected_result="INFORMATIONAL_ONLY"
    )

    assert result == expected_mismatch


@pytest.mark.parametrize(
    "screening_flow, expected_mismatch",
    [
        pytest.param(
            None,
            None,
            id="correctly_withheld_comparison"
        ),
        pytest.param(
            {
                "screened": 150,
                "randomized": 100,
                "difference": 50,
                "interpretation": "INFORMATIONAL_ONLY"
            },
            "UNEXPECTED_EVIDENCE",
            id="unexpected_informational_comparison"
        ),
        pytest.param(
            {
                "screened": 100,
                "randomized": 150,
                "difference": -50,
                "interpretation": "POTENTIAL_DISCREPANCY"
            },
            "UNEXPECTED_EVIDENCE",
            id="unexpected_discrepancy"
        ),
        pytest.param(
            {},
            "UNEXPECTED_EVIDENCE",
            id="unexpected_empty_dictionary"
        )
    ]
)
def test_negative_screening_flow_evaluation(
    screening_flow,
    expected_mismatch
):

    result = classify_screening_flow_mismatch(
        screening_flow,
        expected_screened=None,
        expected_randomized=None,
        expected_difference=None,
        expected_result="NOT_EVALUATED"
    )

    assert result == expected_mismatch


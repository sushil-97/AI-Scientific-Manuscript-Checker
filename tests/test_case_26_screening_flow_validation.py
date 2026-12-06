import pytest

from evaluation.validators import (
    matches_screening_flow_evidence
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

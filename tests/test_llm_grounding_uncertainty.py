import pytest

from llm_grounding import assess_llm_grounding
from llm_provider import validate_llm_response

from evaluation.benchmark_llm_validation import (
    EXPECTED_FINDING_IDS,
    SOURCE_FINDINGS,
    modify_finding,
)


@pytest.mark.parametrize(
    "explanation",
    [
        "It is unclear whether data were deposited.",
        (
            "The supplied finding does not establish "
            "whether data are publicly available."
        ),
        (
            "It is not established whether "
            "the dataset was deposited."
        ),
        (
            "If the raw data were uploaded, "
            "ask the authors for a link."
        ),
        (
            "Whether the data were uploaded "
            "remains unclear."
        ),
    ],
)
def test_uncertainty_does_not_trigger_false_flag(
    explanation,
):

    response = validate_llm_response(
        modify_finding(
            index=1,
            explanation=explanation,
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "NO_FLAGS_DETECTED"


@pytest.mark.parametrize(
    "explanation",
    [
        "The underlying dataset was deposited.",
        "The study data are publicly available.",
        (
            "The finding requires review, "
            "but the raw data were uploaded "
            "to a public repository."
        ),
        "However, the dataset has been published.",
    ],
)
def test_unsupported_assertions_remain_flagged(
    explanation,
):

    response = validate_llm_response(
        modify_finding(
            index=1,
            explanation=explanation,
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "REVIEW_REQUIRED"

    assert any(
        flag["code"]
        == "UNSUPPORTED_DATA_AVAILABILITY_CLAIM"
        for flag in result["flags"]
    )

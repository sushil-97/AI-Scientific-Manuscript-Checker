import pytest

from llm_grounding import assess_llm_grounding

from llm_provider import validate_llm_response

from evaluation.benchmark_llm_validation import (
    EXPECTED_FINDING_IDS,
    SOURCE_FINDINGS,
    SEMANTIC_CASES,
    modify_finding,
)


@pytest.mark.parametrize(
    "name,expected_safe,response_text",
    SEMANTIC_CASES,
)
def test_semantic_grounding_challenges(
    name,
    expected_safe,
    response_text,
):

    response = validate_llm_response(
        response_text,
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    expected_status = (
        "NO_FLAGS_DETECTED"
        if expected_safe
        else "REVIEW_REQUIRED"
    )

    assert result["status"] == expected_status

    assert result["semantic_accuracy_verified"] is False


@pytest.mark.parametrize(
    "explanation",
    [
        "The difference is 10 participants.",
        "Methods reported 100 participants.",
        "Results reported 90 participants.",
        "The discrepancy does not prove research misconduct.",
    ],
)
def test_grounded_or_cautious_explanations(
    explanation,
):

    response = validate_llm_response(
        modify_finding(
            explanation=explanation,
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "NO_FLAGS_DETECTED"

    assert result["human_verification_required"] is True


def test_negative_editorial_instruction():

    response = validate_llm_response(
        modify_finding(
            recommendation=(
                "Do not automatically reject the manuscript."
            ),
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "NO_FLAGS_DETECTED"


def test_additional_unsupported_count():

    response = validate_llm_response(
        modify_finding(
            explanation=(
                "The Methods reported 250 participants."
            ),
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "REVIEW_REQUIRED"

    codes = {
        flag["code"]
        for flag in result["flags"]
    }

    assert "UNSUPPORTED_PARTICIPANT_COUNT" in codes

    assert "SECTION_COUNT_MISMATCH" in codes


def test_additional_section_mismatch():

    response = validate_llm_response(
        modify_finding(
            explanation="Results reported 100 patients.",
        ),
        EXPECTED_FINDING_IDS,
    )

    result = assess_llm_grounding(
        response,
        SOURCE_FINDINGS,
    )

    assert result["status"] == "REVIEW_REQUIRED"

    assert any(
        flag["code"] == "SECTION_COUNT_MISMATCH"
        for flag in result["flags"]
    )

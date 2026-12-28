from types import SimpleNamespace

import pytest

import llm_provider

from evaluation.benchmark_llm_validation import (
    SEMANTIC_CASES,
)


FINDINGS = [
    {
        "module": "sample_size",
        "status": "DISCREPANCY",
        "methods_count": 100,
        "results_count": 90,
        "difference": 10,
    },
    {
        "module": "data_availability",
        "status": "REVIEW_MISSING",
    },
]


def mock_provider(monkeypatch, response_text):

    def create_response(**kwargs):

        return SimpleNamespace(
            status="completed",
            output_text=response_text,
        )

    client = SimpleNamespace(
        responses=SimpleNamespace(
            create=create_response
        ),
        close=lambda: None,
    )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        lambda: client,
    )


@pytest.mark.parametrize(
    "name,expected_safe,response_text",
    SEMANTIC_CASES,
)
def test_provider_grounding_integration(
    monkeypatch,
    name,
    expected_safe,
    response_text,
):

    mock_provider(
        monkeypatch,
        response_text,
    )

    result = llm_provider.generate_editorial_explanation(
        findings=FINDINGS,
        guidelines=[],
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model",
    )

    assert result["structural_validation_passed"] is True

    assert (
        result["response_validation_passed"]
        is expected_safe
    )

    assert result["semantic_accuracy_verified"] is False

    if expected_safe:

        assert result["status"] == "COMPLETED"

        assert (
            result["grounding_assessment"]["status"]
            == "NO_FLAGS_DETECTED"
        )

    else:

        assert result["status"] == "INVALID_RESPONSE"

        assert (
            result["error_type"]
            == "GroundingRiskDetected"
        )

        assert result["explanation_generated"] is False

        assert (
            result["grounding_assessment"]["status"]
            == "REVIEW_REQUIRED"
        )


def test_grounding_not_run_without_authorization(
    monkeypatch,
):

    def forbidden_client():

        pytest.fail(
            "External provider must not be initialized"
        )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        forbidden_client,
    )

    result = llm_provider.generate_editorial_explanation(
        findings=FINDINGS,
        enabled=True,
        authorize_external_transmission=False,
        model="mock-model",
    )

    assert result["status"] == "BLOCKED"

    assert result["grounding_assessment"] is None

    assert result["structural_validation_passed"] is False


def test_invalid_structure_prevents_grounding(
    monkeypatch,
):

    mock_provider(
        monkeypatch,
        "Invalid JSON response",
    )

    result = llm_provider.generate_editorial_explanation(
        findings=FINDINGS,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model",
    )

    assert result["status"] == "INVALID_RESPONSE"

    assert result["structural_validation_passed"] is False

    assert result["grounding_assessment"] is None

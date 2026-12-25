import sys
import json

from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

import llm_provider
import llm_screening
import manuscript_checker

from llm_prompts import (
    build_editorial_prompt,
    prepare_editorial_finding,
    prepare_guideline_evidence
)

from guideline_knowledge_base import (
    get_all_guidelines
)


# ==================================================
# FIXTURES
# ==================================================

@pytest.fixture
def findings():

    return [{
        "module": "sample_size",
        "status": "POTENTIAL_DISCREPANCY",
        "methods_count": 250,
        "results_count": 230
    }]


@pytest.fixture
def valid_response():

    return {
        "summary": "Editorial clarification is required.",
        "findings": [{
            "finding_id": "F001",
            "explanation": (
                "A sample size discrepancy was flagged."
            ),
            "recommendation": (
                "Request clarification from the authors."
            )
        }],
        "limitations": [
            "The discrepancy requires verification."
        ]
    }


@pytest.fixture
def sample_manuscript():

    return """
A randomized controlled trial

Abstract
We conducted a randomized controlled trial.

Methods
A total of 100 patients were randomized.
Ethics approval was obtained.
Written informed consent was obtained.

Results
A total of 100 patients were analyzed.
"""


@pytest.fixture
def mock_provider(
    monkeypatch,
    valid_response
):

    calls = []

    def fake_create(**kwargs):

        calls.append(kwargs)

        return SimpleNamespace(
            status="completed",
            output_text=json.dumps(valid_response)
        )

    client = SimpleNamespace(
        responses=SimpleNamespace(
            create=fake_create
        ),
        close=lambda: None
    )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        lambda: client
    )

    return calls


# ==================================================
# PART A: PROMPT VALIDATION
# ==================================================

def test_prompt_construction(findings):

    prompt = build_editorial_prompt(findings)

    assert prompt["finding_count"] == 1


def test_prompt_finding_identifier(findings):

    prompt = build_editorial_prompt(findings)

    assert (
        prompt["context"]["findings"][0]["finding_id"]
        == "F001"
    )


def test_confidential_text_excluded(findings):

    findings[0]["manuscript_text"] = (
        "CONFIDENTIAL_MANUSCRIPT_CONTENT"
    )

    prompt = build_editorial_prompt(findings)

    assert (
        "CONFIDENTIAL_MANUSCRIPT_CONTENT"
        not in prompt["user_prompt"]
    )


def test_prompt_numeric_evidence_preserved(findings):

    prompt = build_editorial_prompt(findings)

    prepared = prompt["context"]["findings"][0]

    assert prepared["methods_count"] == 250

    assert prepared["results_count"] == 230


def test_invalid_editorial_module():

    with pytest.raises(ValueError):

        prepare_editorial_finding({
            "module": "unknown",
            "status": "PASS"
        })


def test_invalid_editorial_status():

    with pytest.raises(ValueError):

        prepare_editorial_finding({
            "module": "sample_size",
            "status": "ACCEPT_MANUSCRIPT"
        })


def test_invalid_numeric_evidence(findings):

    findings[0]["methods_count"] = float("nan")

    with pytest.raises(ValueError):

        build_editorial_prompt(findings)


def test_empty_findings_rejected():

    with pytest.raises(ValueError):

        build_editorial_prompt([])


def test_trusted_guideline_content():

    guideline = get_all_guidelines()[0]

    prepared = prepare_guideline_evidence([{
        "guideline_id": guideline["guideline_id"],
        "recommendation": "FABRICATED_RECOMMENDATION"
    }])

    assert (
        prepared[0]["recommendation"]
        == guideline["recommendation"]
    )


def test_duplicate_guidelines_removed():

    guideline = get_all_guidelines()[0]

    prepared = prepare_guideline_evidence([
        guideline,
        guideline
    ])

    assert len(prepared) == 1


# ==================================================
# PART B: RESPONSE VALIDATION
# ==================================================

def test_valid_llm_response(valid_response):

    result = llm_provider.validate_llm_response(
        json.dumps(valid_response),
        ["F001"]
    )

    assert result["summary"] == (
        valid_response["summary"]
    )


def test_invalid_json_response():

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            "Invalid JSON",
            ["F001"]
        )


def test_unknown_finding_identifier(valid_response):

    valid_response["findings"][0]["finding_id"] = (
        "F999"
    )

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            json.dumps(valid_response),
            ["F001"]
        )


def test_missing_finding_identifier(valid_response):

    valid_response["findings"] = []

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            json.dumps(valid_response),
            ["F001"]
        )


def test_duplicate_finding_identifier(valid_response):

    valid_response["findings"].append(
        valid_response["findings"][0].copy()
    )

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            json.dumps(valid_response),
            ["F001"]
        )


def test_unexpected_response_field(valid_response):

    valid_response["editorial_decision"] = "ACCEPT"

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            json.dumps(valid_response),
            ["F001"]
        )


def test_empty_response_explanation(valid_response):

    valid_response["findings"][0]["explanation"] = ""

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            json.dumps(valid_response),
            ["F001"]
        )


def test_duplicate_json_keys_rejected():

    with pytest.raises(ValueError):

        llm_provider.validate_llm_response(
            '{"summary":"A","summary":"B"}',
            ["F001"]
        )


def test_mandatory_human_verification(valid_response):

    result = llm_provider.validate_llm_response(
        json.dumps(valid_response),
        ["F001"]
    )

    assert (
        "AI-generated explanations require "
        "human editorial verification."
        in result["limitations"]
    )


# ==================================================
# PART C: PROVIDER VALIDATION
# ==================================================

def test_provider_disabled_by_default(
    findings,
    mock_provider
):

    result = llm_provider.generate_editorial_explanation(
        findings
    )

    assert result["status"] == "DISABLED"

    assert mock_provider == []


def test_provider_requires_authorization(
    findings,
    mock_provider
):

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True
    )

    assert result["status"] == "BLOCKED"

    assert mock_provider == []


def test_provider_missing_api_key(
    findings,
    monkeypatch
):

    monkeypatch.delenv(
        "OPENAI_API_KEY",
        raising=False
    )

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert result["status"] == (
        "CONFIGURATION_ERROR"
    )


def test_provider_success(
    findings,
    mock_provider
):

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert result["status"] == "COMPLETED"

    assert result["explanation_generated"] is True

    assert len(mock_provider) == 1


def test_provider_storage_disabled(
    findings,
    mock_provider
):

    llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert mock_provider[0]["store"] is False


def test_provider_semantic_accuracy_not_claimed(
    findings,
    mock_provider
):

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert (
        result["semantic_accuracy_verified"]
        is False
    )


def test_provider_api_error(
    findings,
    monkeypatch
):

    def fake_create(**kwargs):

        raise RuntimeError("Mock API failure")

    client = SimpleNamespace(
        responses=SimpleNamespace(
            create=fake_create
        ),
        close=lambda: None
    )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        lambda: client
    )

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert result["status"] == "API_ERROR"


def test_provider_invalid_response(
    findings,
    monkeypatch
):

    client = SimpleNamespace(
        responses=SimpleNamespace(
            create=lambda **kwargs: SimpleNamespace(
                status="completed",
                output_text="Invalid response"
            )
        ),
        close=lambda: None
    )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        lambda: client
    )

    result = llm_provider.generate_editorial_explanation(
        findings,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert result["status"] == "INVALID_RESPONSE"


# ==================================================
# PART D: LLM SCREENING BRIDGE
# ==================================================

def test_extract_editorial_findings():

    report = {
        "editorial_screening": {
            "trial_registration": {
                "status": "REVIEW"
            }
        }
    }

    findings = (
        llm_screening.extract_llm_editorial_findings(
            report
        )
    )

    assert findings == [{
        "module": "clinical_trial_registration",
        "status": "REVIEW"
    }]


def test_unsupported_report_fields_excluded():

    report = {
        "confidential_text": {
            "status": "REVIEW"
        }
    }

    assert (
        llm_screening.extract_llm_editorial_findings(
            report
        )
        == []
    )


def test_no_editorial_findings():

    result = llm_screening.build_llm_screening_report(
        {},
        enabled=True,
        authorize_external_transmission=True
    )

    assert result["status"] == "NO_FINDINGS"


def test_disabled_rag_guidelines_excluded():

    result = llm_screening.extract_llm_guidelines({
        "status": "DISABLED"
    })

    assert result == []


def test_completed_rag_guidelines_extracted():

    guideline = get_all_guidelines()[0]

    result = llm_screening.extract_llm_guidelines({
        "status": "COMPLETED",
        "retrieved_guidelines": [guideline]
    })

    assert result == [guideline]


def test_bridge_authorization_blocked(mock_provider):

    result = llm_screening.build_llm_screening_report(
        {},
        enabled=True
    )

    assert result["status"] == "BLOCKED"

    assert mock_provider == []


def test_bridge_success(mock_provider):

    report = {
        "editorial_screening": {
            "sample_size": {
                "status": "POTENTIAL_DISCREPANCY"
            }
        }
    }

    result = llm_screening.build_llm_screening_report(
        report,
        enabled=True,
        authorize_external_transmission=True,
        model="mock-model"
    )

    assert result["status"] == "COMPLETED"


# ==================================================
# PART E: MANUSCRIPT INTEGRATION
# ==================================================

def test_manuscript_llm_disabled_by_default(
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert result["llm_screening"]["status"] == (
        "DISABLED"
    )


def test_manuscript_llm_authorization_blocked(
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_llm=True
    )

    assert result["llm_screening"]["status"] == (
        "BLOCKED"
    )


def test_llm_master_report_integration(
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert (
        result["manuscript_report"]["llm_screening"]
        == result["llm_screening"]
    )


def test_llm_does_not_change_editorial_decision(
    sample_manuscript
):

    baseline = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    enhanced = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_llm=True
    )

    assert (
        baseline["overall_decision"]
        == enhanced["overall_decision"]
    )


def test_llm_does_not_change_ethics_screening(
    sample_manuscript
):

    baseline = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    enhanced = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_llm=True
    )

    assert (
        baseline["ethics_screening"]
        == enhanced["ethics_screening"]
    )


def test_file_based_llm_integration(
    sample_manuscript,
    tmp_path
):

    manuscript_path = tmp_path / "manuscript.txt"

    manuscript_path.write_text(
        sample_manuscript,
        encoding="utf-8"
    )

    result = manuscript_checker.analyze_manuscript(
        str(manuscript_path),
        enable_llm=True
    )

    assert result["llm_screening"]["status"] == (
        "BLOCKED"
    )


def test_manuscript_llm_successful_integration(
    sample_manuscript,
    monkeypatch
):

    def fake_screening(**kwargs):

        assert kwargs["enabled"] is True

        assert (
            kwargs["authorize_external_transmission"]
            is True
        )

        assert kwargs["model"] == "mock-model"

        return {
            "status": "COMPLETED",
            "explanation_generated": True,
            "editorial_decision_modified": False,
            "human_verification_required": True
        }

    monkeypatch.setattr(
        manuscript_checker,
        "build_llm_screening_report",
        fake_screening
    )

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_llm=True,
        authorize_external_transmission=True,
        llm_model="mock-model"
    )

    assert result["llm_screening"]["status"] == (
        "COMPLETED"
    )

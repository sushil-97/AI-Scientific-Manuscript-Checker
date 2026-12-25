from copy import deepcopy

import pytest

import llm_screening

from llm_screening import (
    extract_llm_editorial_findings,
    extract_llm_guidelines,
    build_llm_screening_report
)

from manuscript_checker import (
    analyze_manuscript_text
)


# ==========================================================
# SYNTHETIC MANUSCRIPT
# ==========================================================

SYNTHETIC_MANUSCRIPT = """
Title
A Randomized Controlled Trial of Treatment A

Abstract
This randomized controlled trial included
100 participants.

Methods
A total of 100 patients were randomized.
The institutional ethics committee approved
the study. Written informed consent was
obtained from all participants.
This trial was registered as NCT00000000.

Results
A total of 100 participants were analyzed.

Discussion
The study evaluated the effectiveness
of Treatment A.

Data Availability
Data are available from the corresponding
author upon reasonable request.
"""


# ==========================================================
# EDITORIAL REPORT FIXTURE
# ==========================================================

@pytest.fixture
def hybrid_report():

    return {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "PASS",
                "consent_status": "REVIEW_MISSING"
            },
            "data_availability": {
                "status": "PASS"
            },
            "trial_registration": {
                "status": "PASS_CANDIDATE"
            },
            "center_screening": {
                "status": "PASS"
            },
            "cam": {
                "status": "NOT_TRIGGERED"
            },
            "durc": {
                "status": "NOT_TRIGGERED"
            }
        },
        "discrepancy_checks": {
            "statistical_consistency": {
                "status": "CONSISTENT"
            },
            "sample_size_consistency": {
                "status": "POTENTIAL_DISCREPANCY"
            }
        },
        "reproducibility": {
            "status": "NOT_APPLICABLE"
        }
    }


# ==========================================================
# ETHICS AND CONSENT MAPPING
# 8 TESTS
# ==========================================================

def test_hybrid_extracts_ethics_status(
    hybrid_report
):

    findings = extract_llm_editorial_findings(
        hybrid_report
    )

    assert {
        "module": "ethics",
        "status": "PASS"
    } in findings


def test_hybrid_extracts_consent_status(
    hybrid_report
):

    findings = extract_llm_editorial_findings(
        hybrid_report
    )

    assert {
        "module": "informed_consent",
        "status": "REVIEW_MISSING"
    } in findings


def test_hybrid_extracts_all_ten_modules(
    hybrid_report
):

    findings = extract_llm_editorial_findings(
        hybrid_report
    )

    modules = {
        finding["module"]
        for finding in findings
    }

    assert modules == {
        "ethics",
        "informed_consent",
        "data_availability",
        "clinical_trial_registration",
        "center_screening",
        "cam",
        "durc",
        "statistical_consistency",
        "sample_size",
        "reproducibility"
    }


def test_hybrid_ethics_waiver_mapping():

    report = {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "PASS",
                "consent_status": "REVIEW_WAIVER"
            }
        }
    }

    findings = extract_llm_editorial_findings(
        report
    )

    assert {
        "module": "informed_consent",
        "status": "REVIEW_WAIVER"
    } in findings


def test_hybrid_ethics_exemption_mapping():

    report = {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "REVIEW_EXEMPTION"
            }
        }
    }

    findings = extract_llm_editorial_findings(
        report
    )

    assert {
        "module": "ethics",
        "status": "REVIEW_EXEMPTION"
    } in findings


def test_hybrid_missing_consent_not_invented():

    report = {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "PASS"
            }
        }
    }

    findings = extract_llm_editorial_findings(
        report
    )

    assert not any(
        finding["module"] == "informed_consent"
        for finding in findings
    )


def test_hybrid_unsupported_ethics_status_excluded():

    report = {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "UNKNOWN_STATUS"
            }
        }
    }

    assert extract_llm_editorial_findings(
        report
    ) == []


def test_hybrid_duplicate_ethics_findings_removed():

    report = {
        "ethics": {
            "status": "PASS"
        },
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "PASS"
            }
        }
    }

    findings = extract_llm_editorial_findings(
        report
    )

    assert findings.count({
        "module": "ethics",
        "status": "PASS"
    }) == 1


# ==========================================================
# CONFIDENTIALITY AND REPORT INTEGRITY
# 4 TESTS
# ==========================================================

def test_hybrid_excludes_manuscript_sentences(
    hybrid_report
):

    hybrid_report["editorial_screening"][
        "ethics_consent"
    ]["sentence"] = (
        "CONFIDENTIAL_MANUSCRIPT_SENTENCE"
    )

    findings = extract_llm_editorial_findings(
        hybrid_report
    )

    assert (
        "CONFIDENTIAL_MANUSCRIPT_SENTENCE"
        not in str(findings)
    )


def test_hybrid_findings_use_allowed_fields(
    hybrid_report
):

    findings = extract_llm_editorial_findings(
        hybrid_report
    )

    for finding in findings:

        assert set(finding.keys()) == {
            "module",
            "status"
        }


def test_hybrid_extraction_preserves_original_report(
    hybrid_report
):

    original = deepcopy(hybrid_report)

    extract_llm_editorial_findings(
        hybrid_report
    )

    assert hybrid_report == original


def test_hybrid_unsupported_module_excluded():

    report = {
        "unknown_scientific_module": {
            "status": "PASS"
        }
    }

    assert extract_llm_editorial_findings(
        report
    ) == []


# ==========================================================
# RAG AND LLM INTERACTION
# 4 TESTS
# ==========================================================

def test_hybrid_completed_rag_guidelines_extracted():

    guideline = {
        "guideline_id": "CONSORT-2",
        "framework": "CONSORT"
    }

    rag = {
        "status": "COMPLETED",
        "retrieved_guidelines": [guideline]
    }

    assert extract_llm_guidelines(
        rag
    ) == [guideline]


def test_hybrid_disabled_rag_guidelines_excluded():

    rag = {
        "status": "DISABLED",
        "retrieved_guidelines": [
            {"guideline_id": "CONSORT-2"}
        ]
    }

    assert extract_llm_guidelines(rag) == []


def test_hybrid_provider_receives_ethics_and_consent(
    hybrid_report,
    monkeypatch
):

    captured = {}

    def fake_provider(**kwargs):

        captured.update(kwargs)

        return {
            "status": "COMPLETED"
        }

    monkeypatch.setattr(
        llm_screening,
        "generate_editorial_explanation",
        fake_provider
    )

    report = build_llm_screening_report(
        manuscript_report=hybrid_report,
        enabled=True,
        authorize_external_transmission=True,
        model="test-model"
    )

    assert report["status"] == "COMPLETED"

    assert {
        "module": "ethics",
        "status": "PASS"
    } in captured["findings"]

    assert {
        "module": "informed_consent",
        "status": "REVIEW_MISSING"
    } in captured["findings"]


def test_hybrid_provider_receives_rag_guidelines(
    hybrid_report,
    monkeypatch
):

    captured = {}

    guideline = {
        "guideline_id": "CONSORT-2",
        "framework": "CONSORT"
    }

    rag = {
        "status": "COMPLETED",
        "retrieved_guidelines": [guideline]
    }

    def fake_provider(**kwargs):

        captured.update(kwargs)

        return {
            "status": "COMPLETED"
        }

    monkeypatch.setattr(
        llm_screening,
        "generate_editorial_explanation",
        fake_provider
    )

    build_llm_screening_report(
        manuscript_report=hybrid_report,
        rag_screening=rag,
        enabled=True,
        authorize_external_transmission=True,
        model="test-model"
    )

    assert captured["guidelines"] == [guideline]


# ==========================================================
# REAL MANUSCRIPT ENGINE INTEGRATION
# ==========================================================

@pytest.fixture(scope="module")
def baseline_analysis():

    return analyze_manuscript_text(
        SYNTHETIC_MANUSCRIPT
    )


@pytest.fixture(scope="module")
def blocked_llm_analysis():

    return analyze_manuscript_text(
        SYNTHETIC_MANUSCRIPT,
        enable_llm=True,
        authorize_external_transmission=False
    )


# ==========================================================
# ENGINE INTEGRATION
# 6 TESTS
# ==========================================================

def test_hybrid_engine_default_ai_disabled(
    baseline_analysis
):

    for module in [
        "semantic_screening",
        "rag_screening",
        "llm_screening"
    ]:

        assert baseline_analysis[
            module
        ]["status"] == "DISABLED"


def test_hybrid_engine_master_report_contains_ai(
    baseline_analysis
):

    master = baseline_analysis[
        "manuscript_report"
    ]

    for module in [
        "semantic_screening",
        "rag_screening",
        "llm_screening"
    ]:

        assert master[module] == (
            baseline_analysis[module]
        )


def test_hybrid_engine_extracts_real_ethics_findings(
    baseline_analysis
):

    findings = extract_llm_editorial_findings(
        baseline_analysis["manuscript_report"]
    )

    assert any(
        finding["module"] == "ethics"
        for finding in findings
    )


def test_hybrid_engine_extracts_real_consent_findings(
    baseline_analysis
):

    findings = extract_llm_editorial_findings(
        baseline_analysis["manuscript_report"]
    )

    assert any(
        finding["module"] == "informed_consent"
        for finding in findings
    )


def test_hybrid_engine_blocks_unauthorized_llm(
    blocked_llm_analysis
):

    llm = blocked_llm_analysis[
        "llm_screening"
    ]

    assert llm["status"] == "BLOCKED"

    assert llm[
        "external_transmission_attempted"
    ] is False


def test_hybrid_blocked_llm_preserves_decision(
    baseline_analysis,
    blocked_llm_analysis
):

    assert baseline_analysis[
        "overall_decision"
    ] == blocked_llm_analysis[
        "overall_decision"
    ]


# ==========================================================
# EXTERNAL TRANSMISSION SAFEGUARDS
# 2 TESTS
# ==========================================================

@pytest.mark.parametrize(
    "enabled,authorized,expected_status",
    [
        (False, False, "DISABLED"),
        (True, False, "BLOCKED")
    ]
)
def test_hybrid_no_client_creation_without_permission(
    hybrid_report,
    monkeypatch,
    enabled,
    authorized,
    expected_status
):

    def forbidden_client(*args, **kwargs):

        pytest.fail(
            "External AI client must not be created."
        )

    monkeypatch.setattr(
        "llm_provider.create_openai_client",
        forbidden_client
    )

    report = build_llm_screening_report(
        manuscript_report=hybrid_report,
        enabled=enabled,
        authorize_external_transmission=authorized
    )

    assert report["status"] == expected_status

    assert report[
        "external_transmission_attempted"
    ] is False

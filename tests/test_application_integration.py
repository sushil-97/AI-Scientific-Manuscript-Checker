import ast
import hashlib
import io
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pytest

from streamlit.testing.v1 import AppTest


# ==========================================================
# APPLICATION PATH
# ==========================================================

APP_PATH = (
    Path(__file__).resolve().parents[1]
    / "app.py"
)


# ==========================================================
# APPLICATION FIXTURES
# ==========================================================

@pytest.fixture(scope="module")
def app_namespace():

    source = APP_PATH.read_text(
        encoding="utf-8"
    )

    tree = ast.parse(source)

    functions = [
        node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    ]

    function_module = ast.Module(
        body=functions,
        type_ignores=[]
    )

    namespace = {
        "hashlib": hashlib,
        "json": json,
        "os": os,
        "datetime": datetime,
        "timezone": timezone,
        "APP_VERSION": "1.0"
    }

    exec(
        compile(
            function_module,
            str(APP_PATH),
            "exec"
        ),
        namespace
    )

    return namespace


@pytest.fixture(scope="module")
def streamlit_app():

    app = AppTest.from_file(
        str(APP_PATH),
        default_timeout=60
    )

    app.run()

    return app


class SyntheticUpload(io.BytesIO):

    def __init__(self, content, name):

        super().__init__(content)

        self.name = name

        self.size = len(content)


@pytest.fixture
def sample_report():

    return {
        "editorial_screening": {
            "ethics_consent": {
                "ethics_status": "PASS",
                "consent_status": "PASS",
                "ethics_statement_detected": True,
                "consent_statement_detected": True,
                "accordance_statement_detected": True
            },
            "data_availability": {
                "status": "PASS",
                "reason": "Statement detected."
            },
            "trial_registration": {
                "status": "PASS_CANDIDATE",
                "reason": "Candidate ID detected.",
                "registration_ids": [
                    "NCT00000000"
                ],
                "current_study_ids": [
                    "NCT00000000"
                ],
                "evidence": []
            },
            "center_screening": {
                "status": "PASS",
                "classification": "SINGLE_CENTER"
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
                "status": "CONSISTENT",
                "claim_consistency": "CONSISTENT",
                "numeric_traceability": "TRACEABLE",
                "reason": "No discrepancy detected."
            },
            "sample_size_consistency": {
                "status": "CONSISTENT",
                "applicability": "APPLICABLE"
            }
        },
        "reproducibility": {
            "status": "NOT_APPLICABLE",
            "reported": [],
            "explicitly_unavailable": [],
            "not_detected": []
        }
    }


@pytest.fixture
def sample_result(sample_report):

    return {
        "manuscript_report": sample_report,

        "overall_decision": {
            "overall_status": "PASS",
            "review_count": 0,
            "review_items": []
        },

        "ethics_screening": {},

        "trial_registration_screening": (
            sample_report[
                "editorial_screening"
            ]["trial_registration"]
        ),

        "statistical_report": {},

        "sample_size_screening": {},

        "reproducibility_report": {},

        "semantic_screening": {
            "status": "DISABLED"
        },

        "rag_screening": {
            "status": "DISABLED"
        },

        "llm_screening": {
            "status": "DISABLED"
        },

        "analysis_text": (
            "CONFIDENTIAL_FULL_MANUSCRIPT_MARKER"
        ),

        "sections": {
            "methods": (
                "CONFIDENTIAL_SECTION_MARKER"
            )
        }
    }


# ==========================================================
# APPLICATION STARTUP TESTS
# 5 TESTS
# ==========================================================

def test_application_starts_without_exception(
    streamlit_app
):

    assert len(streamlit_app.exception) == 0


def test_application_has_title(
    streamlit_app
):

    elements = (
        list(streamlit_app.title)
        + list(streamlit_app.header)
        + list(streamlit_app.markdown)
    )

    titles = [
        " ".join(
            str(element.value).lower().split()
        )
        for element in elements
    ]

    expected_title = (
        "ai scientific manuscript quality "
        "& discrepancy checker"
    )

    assert any(
        expected_title in title
        for title in titles
    ), f"Application title not found: {titles}"


def test_semantic_disabled_by_default(
    streamlit_app
):

    checkbox = next(
        element
        for element in streamlit_app.sidebar.checkbox
        if element.label
        == "Enable Semantic AI Screening"
    )

    assert checkbox.value is False


def test_rag_disabled_by_default(
    streamlit_app
):

    checkbox = next(
        element
        for element in streamlit_app.sidebar.checkbox
        if element.label
        == "Enable RAG Guideline Retrieval"
    )

    assert checkbox.value is False


def test_llm_disabled_by_default(
    streamlit_app
):

    checkbox = next(
        element
        for element in streamlit_app.sidebar.checkbox
        if element.label
        == "Enable LLM Editorial Explanations"
    )

    assert checkbox.value is False


# ==========================================================
# MANUSCRIPT FINGERPRINT TESTS
# 3 TESTS
# ==========================================================

def test_manuscript_fingerprint_sha256(
    app_namespace
):

    upload = SyntheticUpload(
        b"Scientific manuscript",
        "study.txt"
    )

    fingerprint = app_namespace[
        "calculate_manuscript_fingerprint"
    ](upload)

    assert fingerprint == hashlib.sha256(
        b"Scientific manuscript"
    ).hexdigest()


def test_identical_content_same_fingerprint(
    app_namespace
):

    first = SyntheticUpload(
        b"Identical manuscript",
        "first.txt"
    )

    second = SyntheticUpload(
        b"Identical manuscript",
        "second.txt"
    )

    calculate = app_namespace[
        "calculate_manuscript_fingerprint"
    ]

    assert calculate(first) == calculate(second)


def test_different_content_different_fingerprint(
    app_namespace
):

    first = SyntheticUpload(
        b"First manuscript",
        "study.txt"
    )

    second = SyntheticUpload(
        b"Second manuscript",
        "study.txt"
    )

    calculate = app_namespace[
        "calculate_manuscript_fingerprint"
    ]

    assert calculate(first) != calculate(second)


# ==========================================================
# STATUS CLASSIFICATION TESTS
# 6 TESTS
# ==========================================================

@pytest.mark.parametrize(
    "status,expected",
    [
        ("PASS", "✅"),
        ("CONSISTENT", "✅"),
        ("PASS_CANDIDATE", "ℹ️"),
        ("POTENTIAL_DISCREPANCY", "⚠️"),
        ("NOT_APPLICABLE", "○"),
        ("API_ERROR", "⚠️")
    ]
)
def test_application_status_icons(
    app_namespace,
    status,
    expected
):

    assert app_namespace[
        "status_icon"
    ](status) == expected


# ==========================================================
# SCREENING MODULE SUMMARY TESTS
# 4 TESTS
# ==========================================================

def test_dynamic_screening_module_count(
    app_namespace,
    sample_report
):

    modules = app_namespace[
        "get_screening_module_statuses"
    ](sample_report)

    assert len(modules) == 10


def test_trial_registration_in_module_summary(
    app_namespace,
    sample_report
):

    modules = app_namespace[
        "get_screening_module_statuses"
    ](sample_report)

    assert modules[
        "Clinical Trial Registration"
    ] == "PASS_CANDIDATE"


def test_ethics_and_consent_counted_separately(
    app_namespace,
    sample_report
):

    modules = app_namespace[
        "get_screening_module_statuses"
    ](sample_report)

    assert modules["Ethics Approval"] == "PASS"

    assert modules["Informed Consent"] == "PASS"


def test_empty_report_has_no_modules(
    app_namespace
):

    modules = app_namespace[
        "get_screening_module_statuses"
    ]({})

    assert modules == {}


# ==========================================================
# STRUCTURED JSON EXPORT TESTS
# 8 TESTS
# ==========================================================

def test_structured_report_valid_json(
    app_namespace,
    sample_result
):

    report = app_namespace[
        "build_structured_json_report"
    ](
        "study.txt",
        sample_result
    )

    parsed = json.loads(report)

    assert isinstance(parsed, dict)


def test_structured_report_schema_version(
    app_namespace,
    sample_result
):

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result
        )
    )

    assert report["metadata"][
        "report_schema_version"
    ] == "1.0"


def test_structured_report_contains_core_sections(
    app_namespace,
    sample_result
):

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result
        )
    )

    expected = {
        "metadata",
        "analysis_configuration",
        "overall_screening",
        "manuscript_report",
        "scientific_evidence",
        "hybrid_ai_screening",
        "limitations"
    }

    assert set(report.keys()) == expected


def test_structured_report_preserves_settings(
    app_namespace,
    sample_result
):

    settings = {
        "enable_semantic": True,
        "enable_rag": True,
        "enable_llm": False,
        "authorize_external_transmission": False,
        "llm_model": None
    }

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result,
            analysis_settings=settings
        )
    )

    assert report[
        "analysis_configuration"
    ] == settings


def test_structured_report_preserves_fingerprint(
    app_namespace,
    sample_result
):

    fingerprint = hashlib.sha256(
        b"Example manuscript"
    ).hexdigest()

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result,
            manuscript_fingerprint=fingerprint
        )
    )

    assert report["metadata"][
        "manuscript_sha256"
    ] == fingerprint


def test_structured_report_excludes_raw_manuscript(
    app_namespace,
    sample_result
):

    report = app_namespace[
        "build_structured_json_report"
    ](
        "study.txt",
        sample_result
    )

    assert (
        "CONFIDENTIAL_FULL_MANUSCRIPT_MARKER"
        not in report
    )

    assert (
        "CONFIDENTIAL_SECTION_MARKER"
        not in report
    )


def test_structured_report_preserves_ai_statuses(
    app_namespace,
    sample_result
):

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result
        )
    )

    hybrid = report["hybrid_ai_screening"]

    assert hybrid[
        "semantic_screening"
    ]["status"] == "DISABLED"

    assert hybrid[
        "rag_screening"
    ]["status"] == "DISABLED"

    assert hybrid[
        "llm_screening"
    ]["status"] == "DISABLED"


def test_structured_report_requires_human_verification(
    app_namespace,
    sample_result
):

    report = json.loads(
        app_namespace[
            "build_structured_json_report"
        ](
            "study.txt",
            sample_result
        )
    )

    assert report["metadata"][
        "human_verification_required"
    ] is True


# ==========================================================
# ENHANCED TXT EXPORT TESTS
# 4 TESTS
# ==========================================================

@pytest.fixture
def enhanced_report_builder(
    app_namespace,
    monkeypatch
):

    monkeypatch.setitem(
        app_namespace,
        "build_editorial_report",
        lambda filename, report, overall: (
            "ORIGINAL EDITORIAL REPORT"
        )
    )

    return app_namespace[
        "build_enhanced_editorial_report"
    ]


def test_enhanced_report_preserves_original(
    enhanced_report_builder,
    sample_result
):

    report = enhanced_report_builder(
        "study.txt",
        sample_result
    )

    assert "ORIGINAL EDITORIAL REPORT" in report


def test_enhanced_report_contains_registration(
    enhanced_report_builder,
    sample_result
):

    report = enhanced_report_builder(
        "study.txt",
        sample_result
    )

    assert "CLINICAL TRIAL REGISTRATION" in report

    assert "NCT00000000" in report


def test_enhanced_report_contains_hybrid_ai_sections(
    enhanced_report_builder,
    sample_result
):

    report = enhanced_report_builder(
        "study.txt",
        sample_result
    )

    assert "SEMANTIC AI SCREENING" in report

    assert "RAG GUIDELINE RETRIEVAL" in report

    assert "LLM EDITORIAL EXPLANATIONS" in report


def test_enhanced_report_contains_disclaimers(
    enhanced_report_builder,
    sample_result
):

    report = enhanced_report_builder(
        "study.txt",
        sample_result
    )

    assert "EDITORIAL DISCLAIMER" in report

    assert "CONFIDENTIAL" in report

    assert "human editorial verification" in (
        report.lower()
    )

import ast
import hashlib
import json
import os

from datetime import datetime, timezone
from pathlib import Path

import fitz
import pytest

from docx import Document

from manuscript_checker import (
    analyze_manuscript
)


# ==========================================================
# SYNTHETIC SCIENTIFIC MANUSCRIPT
# ==========================================================

SYNTHETIC_MANUSCRIPT = """
Title
A Randomized Controlled Trial of Treatment A

Abstract
This randomized controlled trial included 100 patients.

Introduction
The study investigated the effectiveness of Treatment A.

Methods
A total of 100 patients were randomized.
The institutional ethics committee approved the study.
Written informed consent was obtained from all participants.
This trial was registered as NCT00000000.

Results
A total of 100 patients were analyzed.

Discussion
The findings describe the outcomes of Treatment A.

Conclusion
Further research is required.

Data Availability
Data are available from the corresponding author upon reasonable request.
"""


# ==========================================================
# GENERATE ACTUAL MANUSCRIPT FILES
# ==========================================================

@pytest.fixture(
    scope="module",
    params=["txt", "docx", "pdf"]
)
def manuscript_file(
    request,
    tmp_path_factory
):

    directory = tmp_path_factory.mktemp(
        "end_to_end_manuscripts"
    )

    extension = request.param

    path = directory / (
        "synthetic_manuscript." + extension
    )

    if extension == "txt":

        path.write_text(
            SYNTHETIC_MANUSCRIPT,
            encoding="utf-8"
        )

    elif extension == "docx":

        document = Document()

        for line in (
            SYNTHETIC_MANUSCRIPT.splitlines()
        ):

            if line.strip():

                document.add_paragraph(
                    line.strip()
                )

        document.save(str(path))

    elif extension == "pdf":

        with fitz.open() as document:

            page = document.new_page()

            remaining_space = page.insert_textbox(
                fitz.Rect(
                    40,
                    40,
                    page.rect.width - 40,
                    page.rect.height - 40
                ),
                SYNTHETIC_MANUSCRIPT,
                fontsize=10
            )

            assert remaining_space >= 0

            document.save(str(path))

    assert path.exists()

    assert path.stat().st_size > 0

    return path


# ==========================================================
# EXECUTE ACTUAL MANUSCRIPT ENGINE
# ==========================================================

@pytest.fixture(scope="module")
def manuscript_analysis(manuscript_file):

    return analyze_manuscript(
        str(manuscript_file)
    )


# ==========================================================
# LOAD ACTUAL APPLICATION REPORT FUNCTIONS
# ==========================================================

@pytest.fixture(scope="module")
def report_functions():

    app_path = (
        Path(__file__).resolve().parents[1]
        / "app.py"
    )

    source = app_path.read_text(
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
            str(app_path),
            "exec"
        ),
        namespace
    )

    return namespace


# ==========================================================
# DOCUMENT PROCESSING
# 3 TEST FUNCTIONS x 3 FORMATS = 9 TESTS
# ==========================================================

def test_e2e_manuscript_analysis_returns_dictionary(
    manuscript_analysis
):

    assert isinstance(
        manuscript_analysis,
        dict
    )


def test_e2e_manuscript_text_extracted(
    manuscript_analysis
):

    text = manuscript_analysis[
        "analysis_text"
    ]

    assert isinstance(text, str)

    assert len(text.strip()) > 0

    assert "Treatment A".lower() in text.lower()


def test_e2e_manuscript_sections_detected(
    manuscript_analysis
):

    sections = manuscript_analysis[
        "sections"
    ]

    assert isinstance(sections, dict)

    assert sections.get("methods")

    assert sections.get("results")


# ==========================================================
# SCIENTIFIC SCREENING
# 4 TEST FUNCTIONS x 3 FORMATS = 12 TESTS
# ==========================================================

def test_e2e_master_manuscript_report(
    manuscript_analysis
):

    report = manuscript_analysis[
        "manuscript_report"
    ]

    assert isinstance(report, dict)

    assert "editorial_screening" in report

    assert "discrepancy_checks" in report

    assert "reproducibility" in report


def test_e2e_ethics_and_consent_screening(
    manuscript_analysis
):

    ethics = manuscript_analysis[
        "manuscript_report"
    ][
        "editorial_screening"
    ][
        "ethics_consent"
    ]

    assert "ethics_status" in ethics

    assert "consent_status" in ethics

    assert ethics[
        "ethics_statement_detected"
    ] is True

    assert ethics[
        "consent_statement_detected"
    ] is True


def test_e2e_trial_registration_detected(
    manuscript_analysis
):

    registration = manuscript_analysis[
        "manuscript_report"
    ][
        "editorial_screening"
    ][
        "trial_registration"
    ]

    assert "NCT00000000" in registration[
        "registration_ids"
    ]

    assert registration[
        "status"
    ] == "PASS_CANDIDATE"


def test_e2e_overall_editorial_decision(
    manuscript_analysis
):

    decision = manuscript_analysis[
        "overall_decision"
    ]

    assert isinstance(decision, dict)

    assert "overall_status" in decision

    assert isinstance(
        decision["review_count"],
        int
    )

    assert decision["review_count"] >= 0


# ==========================================================
# HYBRID AI DEFAULT SAFEGUARDS
# 2 TEST FUNCTIONS x 3 FORMATS = 6 TESTS
# ==========================================================

def test_e2e_optional_ai_disabled_by_default(
    manuscript_analysis
):

    for module in [
        "semantic_screening",
        "rag_screening",
        "llm_screening"
    ]:

        assert manuscript_analysis[
            module
        ]["status"] == "DISABLED"


def test_e2e_no_external_llm_transmission(
    manuscript_analysis
):

    llm = manuscript_analysis[
        "llm_screening"
    ]

    assert llm[
        "external_transmission_attempted"
    ] is False

    assert llm[
        "editorial_decision_modified"
    ] is False


# ==========================================================
# ACTUAL EDITORIAL REPORT EXPORTS
# 4 TEST FUNCTIONS x 3 FORMATS = 12 TESTS
# ==========================================================

def test_e2e_actual_txt_report_generation(
    manuscript_file,
    manuscript_analysis,
    report_functions
):

    report = report_functions[
        "build_enhanced_editorial_report"
    ](
        manuscript_file.name,
        manuscript_analysis
    )

    assert isinstance(report, str)

    assert len(report.strip()) > 0

    assert manuscript_file.name in report

    assert "NCT00000000" in report


def test_e2e_actual_txt_hybrid_sections(
    manuscript_file,
    manuscript_analysis,
    report_functions
):

    report = report_functions[
        "build_enhanced_editorial_report"
    ](
        manuscript_file.name,
        manuscript_analysis
    )

    assert "SEMANTIC AI SCREENING" in report

    assert "RAG GUIDELINE RETRIEVAL" in report

    assert "LLM EDITORIAL EXPLANATIONS" in report


def test_e2e_actual_json_report_generation(
    manuscript_file,
    manuscript_analysis,
    report_functions
):

    report = report_functions[
        "build_structured_json_report"
    ](
        manuscript_file.name,
        manuscript_analysis
    )

    parsed = json.loads(report)

    assert isinstance(parsed, dict)

    assert parsed[
        "metadata"
    ][
        "manuscript_filename"
    ] == manuscript_file.name

    assert parsed[
        "overall_screening"
    ] == manuscript_analysis[
        "overall_decision"
    ]


def test_e2e_actual_json_fingerprint(
    manuscript_file,
    manuscript_analysis,
    report_functions
):

    fingerprint = hashlib.sha256(
        manuscript_file.read_bytes()
    ).hexdigest()

    report = report_functions[
        "build_structured_json_report"
    ](
        manuscript_file.name,
        manuscript_analysis,
        manuscript_fingerprint=fingerprint
    )

    parsed = json.loads(report)

    assert parsed[
        "metadata"
    ][
        "manuscript_sha256"
    ] == fingerprint

    assert parsed[
        "metadata"
    ][
        "human_verification_required"
    ] is True


# ==========================================================
# INVALID MANUSCRIPT HANDLING
# 3 TESTS
# ==========================================================

def test_e2e_empty_manuscript_rejected(
    tmp_path
):

    path = tmp_path / "empty.txt"

    path.write_text(
        "",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):

        analyze_manuscript(str(path))


def test_e2e_whitespace_manuscript_rejected(
    tmp_path
):

    path = tmp_path / "whitespace.txt"

    path.write_text(
        "   \n   \n   ",
        encoding="utf-8"
    )

    with pytest.raises(ValueError):

        analyze_manuscript(str(path))


def test_e2e_unsupported_format_rejected(
    tmp_path
):

    path = tmp_path / "unsupported.xyz"

    path.write_text(
        SYNTHETIC_MANUSCRIPT,
        encoding="utf-8"
    )

    with pytest.raises(ValueError):

        analyze_manuscript(str(path))

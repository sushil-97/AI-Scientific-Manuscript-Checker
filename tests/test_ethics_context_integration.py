import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ethics_context import assess_ethics_evidence

from manuscript_checker import (
    ETHICS_INDICATORS,
    ethics_indicator_evidence,
    evaluate_ethics_screening,
    analyze_manuscript_text
)


# --------------------------------------------------
# TEST HELPERS
# --------------------------------------------------

def build_study_characteristics(
    human=True,
    clinical=False,
    animal=False,
    computational=False,
    systematic_review=False
):

    return {
        "human_study": {"detected": human},
        "clinical_trial": {"detected": clinical},
        "animal_study": {"detected": animal},
        "computational_study": {
            "detected": computational
        },
        "systematic_review": {
            "detected": systematic_review
        }
    }


def screen_ethics(text, **study_options):

    sections = {"methods": text}

    ethics_results = ethics_indicator_evidence(
        sections,
        ETHICS_INDICATORS
    )

    study_characteristics = (
        build_study_characteristics(
            **study_options
        )
    )

    return evaluate_ethics_screening(
        study_characteristics,
        ethics_results
    )


# --------------------------------------------------
# EVIDENCE ASSESSMENT TESTS
# --------------------------------------------------

def test_positive_ethics_evidence():

    result = assess_ethics_evidence([
        {
            "sentence": "Ethics approval was obtained."
        }
    ])

    assert result["positive_detected"] is True
    assert result["negative_detected"] is False


def test_negative_ethics_evidence():

    result = assess_ethics_evidence([
        {
            "sentence": "Ethics approval was not obtained."
        }
    ])

    assert result["negative_detected"] is True
    assert result["positive_detected"] is False


def test_multiple_evidence_classifications():

    result = assess_ethics_evidence([
        {
            "sentence": "Ethics approval was obtained."
        },
        {
            "sentence": "Informed consent was waived."
        }
    ])

    assert result["positive_detected"] is True
    assert result["waiver_detected"] is True


def test_empty_ethics_evidence():

    result = assess_ethics_evidence([])

    assert result["evidence"] == []

    assert all(
        value is False
        for key, value in result.items()
        if key != "evidence"
    )


def test_original_ethics_evidence_preserved():

    original = {
        "keyword": "ethics approval",
        "section": "methods",
        "sentence": "Ethics approval was obtained."
    }

    result = assess_ethics_evidence([original])

    classified = result["evidence"][0]

    for key, value in original.items():
        assert classified[key] == value

    assert (
        classified["context_classification"]
        == "POSITIVE"
    )


def test_original_evidence_not_modified():

    original = {
        "sentence": "Informed consent was obtained."
    }

    assess_ethics_evidence([original])

    assert "context_classification" not in original


# --------------------------------------------------
# ETHICS SCREENING INTEGRATION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "statement,expected_status",
    [
        (
            "Ethics approval was obtained.",
            "PASS"
        ),
        (
            "Ethics approval was not obtained.",
            "REVIEW_MISSING"
        ),
        (
            "Ethics approval is pending.",
            "REVIEW_MISSING"
        ),
        (
            "Ethics approval was not required.",
            "REVIEW_EXEMPTION"
        )
    ]
)
def test_ethics_status_integration(
    statement,
    expected_status
):

    result = screen_ethics(statement)

    assert (
        result["ethics_status"]
        == expected_status
    )


@pytest.mark.parametrize(
    "statement,expected_status",
    [
        (
            "Informed consent was obtained.",
            "PASS"
        ),
        (
            "Informed consent was not obtained.",
            "REVIEW_MISSING"
        ),
        (
            "Informed consent will be obtained.",
            "REVIEW_MISSING"
        ),
        (
            "Informed consent was waived.",
            "PASS"
        )
    ]
)
def test_consent_status_integration(
    statement,
    expected_status
):

    result = screen_ethics(statement)

    assert (
        result["consent_status"]
        == expected_status
    )


# --------------------------------------------------
# CONSENT WAIVER REGRESSION TESTS
# --------------------------------------------------

def test_retrospective_consent_waiver():

    text = (
        "This was a retrospective cohort study. "
        "Ethics approval was obtained. "
        "The requirement for informed consent "
        "was waived by the Ethics Committee."
    )

    result = screen_ethics(text)

    assert result["ethics_status"] == "PASS"
    assert result["consent_status"] == "PASS"
    assert result["consent_waiver_detected"] is True

    assert (
        result["consent_context"]["waiver_detected"]
        is True
    )

    assert (
        result["consent_context"]["positive_detected"]
        is False
    )


def test_consent_waiver_evidence_preserved():

    result = screen_ethics(
        "Informed consent was waived."
    )

    assert any(
        item["context_classification"] == "WAIVER"
        for item in result["consent_context"]["evidence"]
    )


# --------------------------------------------------
# APPLICABILITY TESTS
# --------------------------------------------------

def test_systematic_review_ethics_context():

    result = screen_ethics(
        "Ethics approval was not obtained.",
        systematic_review=True
    )

    assert (
        result["ethics_status"]
        == "NOT_APPLICABLE"
    )

    assert (
        result["consent_status"]
        == "NOT_APPLICABLE"
    )


def test_computational_ethics_context():

    result = screen_ethics(
        "Ethics approval was not obtained.",
        human=False,
        computational=True
    )

    assert (
        result["ethics_status"]
        == "NOT_TRIGGERED"
    )

    assert (
        result["consent_status"]
        == "NOT_TRIGGERED"
    )


def test_animal_ethics_context():

    result = screen_ethics(
        "Ethics approval was not obtained.",
        human=False,
        animal=True
    )

    assert (
        result["ethics_status"]
        == "REVIEW_ANIMAL_ETHICS"
    )

    assert (
        result["consent_status"]
        == "NOT_APPLICABLE"
    )


# --------------------------------------------------
# FULL MANUSCRIPT ENGINE INTEGRATION
# --------------------------------------------------

@pytest.fixture(scope="module")
def negative_ethics_analysis():

    manuscript = """
Abstract
This study evaluated patients receiving treatment.

Methods
Patients were recruited from a single hospital.
Ethics approval was not obtained.
Informed consent was not obtained.

Results
Treatment outcomes were evaluated.
"""

    return analyze_manuscript_text(manuscript)


def test_engine_ethics_context_output(
    negative_ethics_analysis
):

    screening = negative_ethics_analysis[
        "ethics_screening"
    ]

    assert "ethics_context" in screening
    assert "consent_context" in screening


def test_engine_negative_ethics_status(
    negative_ethics_analysis
):

    screening = negative_ethics_analysis[
        "ethics_screening"
    ]

    assert (
        screening["ethics_status"]
        == "REVIEW_MISSING"
    )


def test_engine_negative_consent_status(
    negative_ethics_analysis
):

    screening = negative_ethics_analysis[
        "ethics_screening"
    ]

    assert (
        screening["consent_status"]
        == "REVIEW_MISSING"
    )


def test_master_report_ethics_context(
    negative_ethics_analysis
):

    screening = negative_ethics_analysis[
        "ethics_screening"
    ]

    report = negative_ethics_analysis[
        "manuscript_report"
    ]["editorial_screening"]["ethics_consent"]

    assert report == screening


def test_ethics_editorial_review_flag(
    negative_ethics_analysis
):

    review_items = negative_ethics_analysis[
        "overall_decision"
    ]["review_items"]

    assert any(
        item["module"] == "Ethics & Consent"
        and item["status"] == "REVIEW"
        for item in review_items
    )


def test_ethics_overall_editorial_decision(
    negative_ethics_analysis
):

    assert (
        negative_ethics_analysis[
            "overall_decision"
        ]["overall_status"]
        == "REVIEW"
    )

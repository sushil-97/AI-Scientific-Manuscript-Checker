import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from trial_registration import (
    detect_trial_registration,
    evaluate_trial_registration
)
from manuscript_checker import analyze_manuscript_text

@pytest.mark.parametrize(
    "identifier,registry",
    [
        ("NCT01234567", "ClinicalTrials.gov"),
        ("ISRCTN12345678", "ISRCTN"),
        ("CTRI/2024/01/012345", "CTRI"),
        ("ACTRN12624000012345", "ANZCTR"),
        ("ChiCTR2400012345", "ChiCTR")
    ]
)
def test_supported_trial_registries(
    identifier,
    registry
):
    sections = {
        "methods": (
            f"The trial was registered as {identifier}."
        )
    }

    result = detect_trial_registration(sections)

    assert result["detected"] is True

    assert identifier.upper() in (
        result["registration_ids"]
    )

    assert result["evidence"][0]["registry"] == registry


def test_no_registration_identifier():
    sections = {
        "methods": "Participants were randomized."
    }

    result = detect_trial_registration(sections)

    assert result["detected"] is False
    assert result["registration_ids"] == []
    assert result["evidence"] == []


def test_registration_in_references_ignored():
    sections = {
        "references": "Previous trial NCT01234567."
    }

    result = detect_trial_registration(sections)

    assert result["detected"] is False


def test_invalid_registration_identifier():
    sections = {
        "methods": "Trial registration NCT1234."
    }

    result = detect_trial_registration(sections)

    assert result["detected"] is False


def test_case_insensitive_registration():
    sections = {
        "methods": "Registered as nct01234567."
    }

    result = detect_trial_registration(sections)

    assert result["registration_ids"] == [
        "NCT01234567"
    ]


def test_duplicate_registration_identifier():
    sections = {
        "methods": (
            "Registered as NCT01234567. "
            "Registration number NCT01234567."
        )
    }

    result = detect_trial_registration(sections)

    assert len(result["registration_ids"]) == 1
    assert len(result["evidence"]) == 1


def test_multiple_registration_identifiers():
    sections = {
        "methods": (
            "Registrations NCT01234567 "
            "and ISRCTN12345678."
        )
    }

    result = detect_trial_registration(sections)

    assert len(result["registration_ids"]) == 2


def test_registration_evidence_section():
    sections = {
        "abstract": "Trial registration NCT01234567."
    }

    result = detect_trial_registration(sections)

    assert result["evidence"][0]["section"] == (
        "abstract"
    )


def test_registration_evidence_context():
    sections = {
        "methods": (
            "The study was registered as NCT01234567."
        )
    }

    result = detect_trial_registration(sections)

    assert "The study was registered" in (
        result["evidence"][0]["context"]
    )


def test_empty_manuscript_sections():
    result = detect_trial_registration({})

    assert result["detected"] is False
    assert result["registration_ids"] == []
    assert result["evidence"] == []


def test_same_identifier_across_sections():
    sections = {
        "abstract": "Registration NCT01234567.",
        "methods": "Registered as NCT01234567."
    }

    result = detect_trial_registration(sections)

    assert len(result["registration_ids"]) == 1
    assert len(result["evidence"]) == 2


def test_registered_clinical_trial():

    study_characters = {
        "clinical_trial": {"detected": True}
    }

    findings = detect_trial_registration({
        "methods": "Registered as NCT01234567."
    })

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["applicability"] == "APPLICABLE"
    assert result["status"] == "PASS_CANDIDATE"
    assert result["registration_detected"] is True


def test_unregistered_clinical_trial():

    study_characters = {
        "clinical_trial": {"detected": True}
    }

    findings = detect_trial_registration({
        "methods": "Participants were randomized."
    })

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["applicability"] == "APPLICABLE"
    assert result["status"] == "REVIEW"
    assert result["registration_detected"] is False


def test_non_clinical_study():

    study_characters = {
        "clinical_trial": {"detected": False}
    }

    findings = detect_trial_registration({})

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["applicability"] == "NOT_APPLICABLE"
    assert result["status"] == "NOT_TRIGGERED"


def test_systematic_review_registration():

    study_characters = {
        "clinical_trial": {"detected": True},
        "systematic_review": {"detected": True}
    }

    findings = detect_trial_registration({
        "methods": "Included trial NCT01234567."
    })

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["applicability"] == "NOT_APPLICABLE"
    assert result["status"] == "NOT_TRIGGERED"


def test_computational_study_registration():

    study_characters = {
        "clinical_trial": {"detected": False},
        "computational_study": {"detected": True}
    }

    findings = detect_trial_registration({})

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["status"] == "NOT_TRIGGERED"


def test_animal_study_registration():

    study_characters = {
        "clinical_trial": {"detected": False},
        "animal_study": {"detected": True}
    }

    findings = detect_trial_registration({})

    result = evaluate_trial_registration(
        study_characters,
        findings
    )

    assert result["status"] == "NOT_TRIGGERED"


def test_registration_screening_preserves_identifiers():

    findings = detect_trial_registration({
        "methods": "Registered as NCT01234567."
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert result["registration_ids"] == [
        "NCT01234567"
    ]


def test_registration_screening_preserves_evidence():

    findings = detect_trial_registration({
        "methods": "Registered as NCT01234567."
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert len(result["evidence"]) == len(
        findings["evidence"]
    )

    for original, classified in zip(
        findings["evidence"],
        result["evidence"]
    ):
        for key, value in original.items():
            assert classified[key] == value

        assert "context_classification" in classified


def test_registration_screening_output_structure():

    findings = detect_trial_registration({})

    result = evaluate_trial_registration(
        {},
        findings
    )

    assert set(result.keys()) == {
        "applicability",
        "status",
        "reason",
        "registration_detected",
        "current_study_ids",
        "registration_ids",
        "evidence"
    }


def test_registration_screening_reason():

    findings = detect_trial_registration({})

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert isinstance(result["reason"], str)
    assert result["reason"].strip()


@pytest.fixture(scope="module")
def registered_trial_analysis():

    manuscript = """
Abstract
This randomized controlled trial evaluated treatment.

Methods
Participants were randomized into two groups.
The trial was registered as NCT01234567.

Results
Treatment outcomes were evaluated.
"""

    return analyze_manuscript_text(manuscript)


@pytest.fixture(scope="module")
def missing_registration_analysis():

    manuscript = """
Abstract
This randomized controlled trial evaluated treatment.

Methods
Participants were randomized into two groups.

Results
Treatment outcomes were evaluated.
"""

    return analyze_manuscript_text(manuscript)


def test_registration_engine_output(
    registered_trial_analysis
):

    assert "trial_registration_screening" in (
        registered_trial_analysis
    )


def test_registration_engine_status(
    registered_trial_analysis
):

    screening = registered_trial_analysis[
        "trial_registration_screening"
    ]

    assert screening["status"] == "PASS_CANDIDATE"


def test_registration_master_report(
    registered_trial_analysis
):

    editorial = registered_trial_analysis[
        "manuscript_report"
    ]["editorial_screening"]

    assert "trial_registration" in editorial

    assert editorial["trial_registration"] == (
        registered_trial_analysis[
            "trial_registration_screening"
        ]
    )


def test_missing_registration_engine_status(
    missing_registration_analysis
):

    screening = missing_registration_analysis[
        "trial_registration_screening"
    ]

    assert screening["status"] == "REVIEW"


def test_missing_registration_editorial_flag(
    missing_registration_analysis
):

    decision = missing_registration_analysis[
        "overall_decision"
    ]

    assert any(
        item["module"] == "Clinical Trial Registration"
        and item["status"] == "REVIEW"
        for item in decision["review_items"]
    )


def test_missing_registration_overall_decision(
    missing_registration_analysis
):

    decision = missing_registration_analysis[
        "overall_decision"
    ]

    assert decision["overall_status"] == "REVIEW"


def test_registered_trial_pass_candidate(
    registered_trial_analysis
):

    decision = registered_trial_analysis[
        "overall_decision"
    ]

    assert any(
        item["module"] == "Clinical Trial Registration"
        and item["status"] == "PASS_CANDIDATE"
        for item in decision["pass_items"]
    )

@pytest.mark.parametrize(
    "text,expected_context,expected_status",
    [
        (
            "This trial was registered as NCT01234567.",
            "CURRENT_STUDY_CANDIDATE",
            "PASS_CANDIDATE"
        ),
        (
            "A previous trial was registered as NCT01234567.",
            "PREVIOUS_STUDY",
            "REVIEW"
        ),
        (
            "A prior study was registered as NCT01234567.",
            "PREVIOUS_STUDY",
            "REVIEW"
        ),
        (
            "An earlier trial was registered as NCT01234567.",
            "PREVIOUS_STUDY",
            "REVIEW"
        ),
        (
            "Our study was registered as NCT01234567.",
            "CURRENT_STUDY_CANDIDATE",
            "PASS_CANDIDATE"
        ),
        (
            "Trial registration: NCT01234567.",
            "CURRENT_STUDY_CANDIDATE",
            "PASS_CANDIDATE"
        ),
        (
            "NCT01234567 was mentioned.",
            "UNCERTAIN",
            "REVIEW"
        ),
        (
            "Registration number: NCT01234567.",
            "CURRENT_STUDY_CANDIDATE",
            "PASS_CANDIDATE"
        )
    ]
)
def test_registration_context_classification(
    text,
    expected_context,
    expected_status
):
    findings = detect_trial_registration({
        "methods": text
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert result["evidence"][0][
        "context_classification"
    ] == expected_context

    assert result["status"] == expected_status


def test_previous_study_identifier_not_current():

    findings = detect_trial_registration({
        "methods": (
            "A previous trial was registered "
            "as NCT01234567."
        )
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert result["registration_detected"] is True

    assert result["registration_ids"] == [
        "NCT01234567"
    ]

    assert result["current_study_ids"] == []
    assert result["status"] == "REVIEW"


def test_current_and_previous_registration_ids():

    findings = detect_trial_registration({
        "introduction": (
            "A previous trial was registered "
            "as NCT01234567."
        ),
        "methods": (
            "This trial was registered "
            "as NCT87654321."
        )
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert len(result["registration_ids"]) == 2

    assert result["current_study_ids"] == [
        "NCT87654321"
    ]

    assert result["status"] == "PASS_CANDIDATE"


def test_discussion_registration_uncertain():

    findings = detect_trial_registration({
        "discussion": (
            "The trial was registered as NCT01234567."
        )
    })

    result = evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert result["evidence"][0][
        "context_classification"
    ] == "UNCERTAIN"

    assert result["status"] == "REVIEW"


def test_context_classification_preserves_raw_evidence():

    findings = detect_trial_registration({
        "methods": "Registered as NCT01234567."
    })

    evaluate_trial_registration(
        {"clinical_trial": {"detected": True}},
        findings
    )

    assert "context_classification" not in (
        findings["evidence"][0]
    )

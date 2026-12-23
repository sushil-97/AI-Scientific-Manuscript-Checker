import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from trial_registration import detect_trial_registration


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

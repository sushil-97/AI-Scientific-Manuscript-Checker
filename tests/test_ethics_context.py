import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from ethics_context import classify_ethics_context


@pytest.mark.parametrize(
    "sentence,expected",
    [
        (
            "Ethics approval was obtained.",
            "POSITIVE"
        ),
        (
            "Ethical approval was granted.",
            "POSITIVE"
        ),
        (
            "Informed consent was obtained.",
            "POSITIVE"
        ),
        (
            "Written informed consent was obtained.",
            "POSITIVE"
        ),
        (
            "Participants provided informed consent.",
            "POSITIVE"
        ),
        (
            "The study was approved by the IRB.",
            "POSITIVE"
        ),
        (
            "Ethics approval was not obtained.",
            "NEGATIVE"
        ),
        (
            "Ethical approval was not granted.",
            "NEGATIVE"
        ),
        (
            "Informed consent was not obtained.",
            "NEGATIVE"
        ),
        (
            "No informed consent was obtained.",
            "NEGATIVE"
        ),
        (
            "The study was not approved by the IRB.",
            "NEGATIVE"
        ),
        (
            "Ethics approval was not required.",
            "EXEMPTION"
        ),
        (
            "The study was exempt from ethical review.",
            "EXEMPTION"
        ),
        (
            "Informed consent was waived.",
            "WAIVER"
        ),
        (
            "A waiver of informed consent was granted.",
            "WAIVER"
        ),
        (
            "Ethics approval is pending.",
            "PENDING"
        ),
        (
            "Ethics approval has not yet been obtained.",
            "PENDING"
        ),
        (
            "Informed consent will be obtained.",
            "PENDING"
        ),
        (
            "Ethics approval was discussed.",
            "UNCERTAIN"
        ),
        (
            "The manuscript describes a treatment.",
            "UNCERTAIN"
        )
    ]
)
def test_ethics_context_classification(
    sentence,
    expected
):
    assert classify_ethics_context(sentence) == expected


def test_ethics_context_case_insensitive():

    assert classify_ethics_context(
        "ETHICS APPROVAL WAS OBTAINED."
    ) == "POSITIVE"


def test_ethics_context_whitespace_normalization():

    assert classify_ethics_context(
        "Ethics approval\nwas   obtained."
    ) == "POSITIVE"


def test_empty_ethics_context():

    assert classify_ethics_context("") == "UNCERTAIN"


def test_negative_context_priority():

    assert classify_ethics_context(
        "The study was not approved by the ethics committee."
    ) == "NEGATIVE"


def test_conflicting_ethics_context():

    sentence = (
        "Ethics approval was obtained, "
        "but informed consent was waived."
    )

    assert classify_ethics_context(sentence) == "UNCERTAIN"

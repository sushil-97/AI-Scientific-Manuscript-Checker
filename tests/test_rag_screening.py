import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

import rag_engine
import rag_screening
import manuscript_checker

from guideline_knowledge_base import (
    get_all_guidelines,
    get_guidelines_by_framework,
    get_guideline_by_id,
    get_knowledge_base_metadata
)

from guideline_selection import (
    select_reporting_guidelines
)


# ==================================================
# TEST FIXTURES
# ==================================================

@pytest.fixture
def trial_characters():

    return {
        "clinical_trial": {"detected": True},
        "human_study": {"detected": True},
        "animal_study": {"detected": False},
        "systematic_review": {"detected": False}
    }


@pytest.fixture
def trial_sections():

    return {
        "title": "A randomized controlled trial",
        "methods": (
            "We conducted a randomized controlled trial."
        )
    }


@pytest.fixture
def mock_embeddings(monkeypatch):

    def fake_embeddings(texts):

        return np.array([
            [1.0, 0.0, 0.0]
            for text in texts
        ])

    monkeypatch.setattr(
        rag_engine,
        "generate_embeddings",
        fake_embeddings
    )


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


# ==================================================
# PART A: KNOWLEDGE BASE VALIDATION
# ==================================================

def test_knowledge_base_total_guidelines():

    assert len(get_all_guidelines()) == 24


def test_knowledge_base_framework_count():

    metadata = get_knowledge_base_metadata()

    assert metadata["framework_count"] == 4


@pytest.mark.parametrize(
    "framework",
    ["CONSORT", "STROBE", "PRISMA", "ARRIVE"]
)
def test_guidelines_per_framework(framework):

    assert len(
        get_guidelines_by_framework(framework)
    ) == 6


def test_guideline_ids_are_unique():

    guidelines = get_all_guidelines()

    ids = [
        item["guideline_id"]
        for item in guidelines
    ]

    assert len(ids) == len(set(ids))


def test_guideline_required_fields():

    required_fields = {
        "guideline_id",
        "framework",
        "guideline_version",
        "topic",
        "recommendation",
        "source_url",
        "source_item"
    }

    for guideline in get_all_guidelines():

        assert required_fields.issubset(
            guideline.keys()
        )


def test_guideline_source_urls():

    for guideline in get_all_guidelines():

        assert guideline["source_url"].startswith(
            "https://"
        )


def test_guideline_lookup():

    guideline = get_all_guidelines()[0]

    result = get_guideline_by_id(
        guideline["guideline_id"]
    )

    assert result == guideline


def test_unknown_guideline_id():

    with pytest.raises(ValueError):

        get_guideline_by_id("UNKNOWN-999")


def test_knowledge_base_independence():

    guidelines = get_all_guidelines()

    guidelines[0]["recommendation"] = "Modified"

    assert (
        get_all_guidelines()[0]["recommendation"]
        != "Modified"
    )


def test_partial_knowledge_base_coverage():

    metadata = get_knowledge_base_metadata()

    assert metadata["coverage"] == "PARTIAL"


def test_knowledge_base_editorial_verification():

    metadata = get_knowledge_base_metadata()

    assert (
        metadata["editorial_verification_required"]
        is True
    )


# ==================================================
# PART B: FRAMEWORK SELECTION
# ==================================================

def test_consort_selection(
    trial_characters,
    trial_sections
):

    result = select_reporting_guidelines(
        trial_characters,
        trial_sections
    )

    assert result["selected_frameworks"] == [
        "CONSORT"
    ]


def test_strobe_selection():

    result = select_reporting_guidelines(
        {"human_study": {"detected": True}},
        {"methods": "This was a cohort study."}
    )

    assert result["selected_frameworks"] == [
        "STROBE"
    ]


def test_prisma_selection():

    result = select_reporting_guidelines(
        {
            "systematic_review": {
                "detected": True
            }
        },
        {"abstract": "A systematic review."}
    )

    assert result["selected_frameworks"] == [
        "PRISMA"
    ]


def test_arrive_selection():

    result = select_reporting_guidelines(
        {"animal_study": {"detected": True}},
        {"methods": "We used animal models."}
    )

    assert result["selected_frameworks"] == [
        "ARRIVE"
    ]


def test_unknown_framework_selection():

    result = select_reporting_guidelines(
        {},
        {"abstract": "A general research article."}
    )

    assert result["status"] == "UNDETERMINED"

    assert result["selected_frameworks"] == []


def test_systematic_review_priority():

    result = select_reporting_guidelines(
        {
            "systematic_review": {
                "detected": True
            },
            "clinical_trial": {
                "detected": True
            }
        },
        {
            "abstract": (
                "A systematic review of "
                "randomized controlled trials."
            )
        }
    )

    assert result["selected_frameworks"] == [
        "PRISMA"
    ]


def test_nonrandomized_trial_not_consort():

    result = select_reporting_guidelines(
        {"clinical_trial": {"detected": True}},
        {"methods": "A clinical trial was conducted."}
    )

    assert "CONSORT" not in (
        result["selected_frameworks"]
    )


def test_reference_section_excluded():

    result = select_reporting_guidelines(
        {"clinical_trial": {"detected": True}},
        {
            "references": (
                "A randomized controlled trial."
            )
        }
    )

    assert result["selected_frameworks"] == []


def test_multiple_framework_candidates():

    result = select_reporting_guidelines(
        {
            "clinical_trial": {"detected": True},
            "human_study": {"detected": True}
        },
        {
            "methods": (
                "A randomized controlled trial. "
                "A cohort study was also conducted."
            )
        }
    )

    assert result["status"] == "MULTIPLE_CANDIDATES"

    assert set(
        result["selected_frameworks"]
    ) == {"CONSORT", "STROBE"}


def test_selection_evidence_preserved(
    trial_characters,
    trial_sections
):

    result = select_reporting_guidelines(
        trial_characters,
        trial_sections
    )

    assert result["selection_evidence"]["CONSORT"]


# ==================================================
# PART C: SEMANTIC RETRIEVAL
# ==================================================

def test_retrieval_completed(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Trial registration",
        frameworks=["CONSORT"]
    )

    assert result["status"] == "COMPLETED"


def test_retrieval_top_k(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Study design",
        frameworks=["CONSORT"],
        top_k=2
    )

    assert result["retrieved_count"] == 2


def test_retrieval_framework_filter(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Study design",
        frameworks=["ARRIVE"]
    )

    assert all(
        item["framework"] == "ARRIVE"
        for item in result["results"]
    )


def test_retrieval_similarity_range(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Study design"
    )

    assert all(
        0 <= item["similarity"] <= 1
        for item in result["results"]
    )


def test_retrieval_candidate_status(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Study design"
    )

    assert all(
        item["retrieval_status"]
        == "CANDIDATE_GUIDANCE"
        for item in result["results"]
    )


def test_retrieval_count_consistency(mock_embeddings):

    result = rag_engine.retrieve_guidelines(
        "Study design"
    )

    assert result["retrieved_count"] == len(
        result["results"]
    )


def test_empty_framework_filter():

    result = rag_engine.retrieve_guidelines(
        "Study design",
        frameworks=[]
    )

    assert result["status"] == (
        "NO_ELIGIBLE_GUIDELINES"
    )

    assert result["retrieved_count"] == 0


def test_retrieval_below_threshold(monkeypatch):

    def fake_embeddings(texts):

        return np.array(
            [[1.0, 0.0]]
            + [[0.0, 1.0]] * (len(texts) - 1)
        )

    monkeypatch.setattr(
        rag_engine,
        "generate_embeddings",
        fake_embeddings
    )

    result = rag_engine.retrieve_guidelines(
        "Study design",
        frameworks=["CONSORT"],
        threshold=0.5
    )

    assert result["status"] == "NO_MATCHES"

    assert result["retrieved_count"] == 0


def test_retrieval_deterministic_order(
    mock_embeddings
):

    result = rag_engine.retrieve_guidelines(
        "Study design",
        frameworks=["CONSORT"],
        top_k=6
    )

    ids = [
        item["guideline_id"]
        for item in result["results"]
    ]

    assert ids == sorted(ids)


def test_retrieval_editorial_verification(
    mock_embeddings
):

    result = rag_engine.retrieve_guidelines(
        "Study design"
    )

    assert (
        result["editorial_verification_required"]
        is True
    )


# ==================================================
# PART D: RAG SCREENING PIPELINE
# ==================================================

def test_rag_screening_completed(
    mock_embeddings,
    trial_characters,
    trial_sections
):

    result = rag_screening.build_rag_screening_report(
        trial_characters,
        trial_sections
    )

    assert result["status"] == "COMPLETED"


def test_rag_screening_selected_framework(
    mock_embeddings,
    trial_characters,
    trial_sections
):

    result = rag_screening.build_rag_screening_report(
        trial_characters,
        trial_sections
    )

    assert result["selected_frameworks"] == [
        "CONSORT"
    ]


def test_rag_screening_query_count(
    mock_embeddings,
    trial_characters,
    trial_sections
):

    result = rag_screening.build_rag_screening_report(
        trial_characters,
        trial_sections
    )

    assert result["queries_executed"] == 3


def test_rag_screening_no_duplicate_guidelines(
    mock_embeddings,
    trial_characters,
    trial_sections
):

    result = rag_screening.build_rag_screening_report(
        trial_characters,
        trial_sections
    )

    ids = [
        item["guideline_id"]
        for item in result["retrieved_guidelines"]
    ]

    assert len(ids) == len(set(ids))


def test_rag_screening_undetermined():

    result = rag_screening.build_rag_screening_report(
        {},
        {}
    )

    assert result["status"] == "UNDETERMINED"

    assert result["queries_executed"] == 0


def test_rag_screening_compliance_not_assessed(
    mock_embeddings,
    trial_characters,
    trial_sections
):

    result = rag_screening.build_rag_screening_report(
        trial_characters,
        trial_sections
    )

    assert result["compliance_assessed"] is False


# ==================================================
# PART E: MANUSCRIPT INTEGRATION
# ==================================================

def test_manuscript_rag_disabled_by_default(
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert result["rag_screening"]["status"] == (
        "DISABLED"
    )


def test_manuscript_rag_enabled(
    mock_embeddings,
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_rag=True
    )

    assert result["rag_screening"]["status"] == (
        "COMPLETED"
    )


def test_rag_master_report_integration(
    mock_embeddings,
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_rag=True
    )

    assert (
        result["manuscript_report"]["rag_screening"]
        == result["rag_screening"]
    )


def test_rag_does_not_change_editorial_decision(
    mock_embeddings,
    sample_manuscript
):

    baseline = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript
        )
    )

    enhanced = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript,
            enable_rag=True
        )
    )

    assert (
        baseline["overall_decision"]
        == enhanced["overall_decision"]
    )


def test_rag_does_not_change_ethics_screening(
    mock_embeddings,
    sample_manuscript
):

    baseline = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript
        )
    )

    enhanced = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript,
            enable_rag=True
        )
    )

    assert (
        baseline["ethics_screening"]
        == enhanced["ethics_screening"]
    )


def test_disabled_rag_does_not_execute(
    monkeypatch,
    sample_manuscript
):

    def unexpected_call(*args, **kwargs):

        pytest.fail(
            "RAG should not execute when disabled."
        )

    monkeypatch.setattr(
        manuscript_checker,
        "build_rag_screening_report",
        unexpected_call
    )

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert result["rag_screening"]["status"] == (
        "DISABLED"
    )


def test_file_based_rag_integration(
    mock_embeddings,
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
        enable_rag=True
    )

    assert result["rag_screening"]["status"] == (
        "COMPLETED"
    )

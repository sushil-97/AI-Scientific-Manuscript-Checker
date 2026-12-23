import sys
from pathlib import Path

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import semantic_screening
import manuscript_checker

from semantic_screening import (
    extract_semantic_sentences,
    screen_semantic_evidence
)

from semantic_references import (
    get_semantic_categories
)


# --------------------------------------------------
# MOCK SEMANTIC EMBEDDINGS
# --------------------------------------------------

@pytest.fixture
def mock_embeddings(monkeypatch):

    def mock_generate_embeddings(texts):

        embeddings = []

        for text in texts:

            normalized = text.lower()

            if (
                "ethics" in normalized
                or "ethical" in normalized
                or "institutional review board" in normalized
            ):

                vector = [1.0, 0.0, 0.0, 0.0]

            elif "consent" in normalized:

                vector = [0.0, 1.0, 0.0, 0.0]

            elif (
                "data" in normalized
                or "repository" in normalized
            ):

                vector = [0.0, 0.0, 1.0, 0.0]

            else:

                vector = [0.0, 0.0, 0.0, 1.0]

            embeddings.append(vector)

        return np.array(embeddings)

    monkeypatch.setattr(
        semantic_screening,
        "generate_embeddings",
        mock_generate_embeddings
    )


# --------------------------------------------------
# SENTENCE EXTRACTION TESTS
# --------------------------------------------------

def test_extract_single_sentence():

    sections = {
        "methods": "Ethics approval was obtained."
    }

    result = extract_semantic_sentences(sections)

    assert len(result) == 1


def test_extract_multiple_sentences():

    sections = {
        "methods": (
            "Ethics approval was obtained. "
            "Informed consent was obtained."
        )
    }

    result = extract_semantic_sentences(sections)

    assert len(result) == 2


def test_sentence_section_preserved():

    result = extract_semantic_sentences({
        "methods": "Ethics approval was obtained."
    })

    assert result[0]["section"] == "methods"


def test_sentence_text_preserved():

    result = extract_semantic_sentences({
        "methods": "Ethics approval was obtained."
    })

    assert result[0]["sentence"] == (
        "Ethics approval was obtained."
    )


def test_references_excluded():

    sections = {
        "methods": "Participants were recruited.",
        "references": "Ethics approval was obtained."
    }

    result = extract_semantic_sentences(sections)

    assert len(result) == 1

    assert result[0]["section"] == "methods"


def test_duplicate_sentences_removed():

    sections = {
        "methods": (
            "Ethics approval was obtained. "
            "Ethics approval was obtained."
        )
    }

    result = extract_semantic_sentences(sections)

    assert len(result) == 1


def test_empty_sections():

    assert extract_semantic_sentences({}) == []


def test_blank_section():

    assert extract_semantic_sentences({
        "methods": "   "
    }) == []


def test_non_string_section_ignored():

    assert extract_semantic_sentences({
        "methods": None
    }) == []


def test_whitespace_normalization():

    result = extract_semantic_sentences({
        "methods": (
            "Ethics   approval\nwas obtained."
        )
    })

    assert result[0]["sentence"] == (
        "Ethics approval was obtained."
    )


# --------------------------------------------------
# SEMANTIC SCREENING TESTS
# --------------------------------------------------

def test_semantic_screening_completed(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert result["status"] == "COMPLETED"


def test_semantic_category_structure(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert set(result["findings"]) == set(
        get_semantic_categories()
    )


def test_ethics_evidence_retrieval(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert result["findings"]["ethics_approval"]


def test_consent_evidence_retrieval(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Informed consent was obtained."
    })

    assert result["findings"]["informed_consent"]


def test_data_evidence_retrieval(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "data_availability": (
            "The datasets are publicly available."
        )
    })

    assert result["findings"]["data_availability"]


def test_low_similarity_evidence_excluded(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert result["findings"]["data_availability"] == []


def test_candidate_status(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    candidate = result["findings"][
        "ethics_approval"
    ][0]

    assert candidate["status"] == (
        "CANDIDATE_EVIDENCE"
    )


def test_candidate_similarity_range(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    candidate = result["findings"][
        "ethics_approval"
    ][0]

    assert 0.75 <= candidate["similarity"] <= 1.0


def test_candidate_count_consistency(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    expected_count = sum(
        len(matches)
        for matches in result["findings"].values()
    )

    assert result["candidate_count"] == expected_count


def test_top_k_limit(
    mock_embeddings
):

    result = screen_semantic_evidence(
        {
            "methods": (
                "Ethics approval was obtained. "
                "Ethical clearance was granted. "
                "The ethics committee approved the study."
            )
        },
        top_k=1
    )

    assert len(
        result["findings"]["ethics_approval"]
    ) == 1

    assert all(
        len(matches) <= 1
        for matches in result["findings"].values()
    )


def test_editorial_verification_required(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert result[
        "editorial_verification_required"
    ] is True


def test_empty_screening_without_model(
    monkeypatch
):

    def unexpected_model_call(texts):

        pytest.fail(
            "Model should not load for empty sections."
        )

    monkeypatch.setattr(
        semantic_screening,
        "generate_embeddings",
        unexpected_model_call
    )

    result = screen_semantic_evidence({})

    assert result["candidate_count"] == 0

    assert result["sentences_analyzed"] == 0


def test_reference_version(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    assert result["reference_version"] == "1.0"


def test_evidence_ranking(monkeypatch):

    def ranked_embeddings(texts):

        vectors = []

        for text in texts:

            if text == "Strong ethics candidate.":

                vector = [1.0, 0.0]

            elif text == "Moderate ethics candidate.":

                vector = [0.8, 0.6]

            else:

                vector = [1.0, 0.0]

            vectors.append(vector)

        return np.array(vectors)

    monkeypatch.setattr(
        semantic_screening,
        "generate_embeddings",
        ranked_embeddings
    )

    result = screen_semantic_evidence({
        "methods": (
            "Moderate ethics candidate. "
            "Strong ethics candidate."
        )
    })

    candidates = result["findings"][
        "ethics_approval"
    ]

    assert candidates[0]["sentence"] == (
        "Strong ethics candidate."
    )

    assert candidates[0]["similarity"] > (
        candidates[1]["similarity"]
    )


# --------------------------------------------------
# CONTEXTUAL SAFEGUARD TESTS
# --------------------------------------------------

def test_positive_ethics_context(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was obtained."
    })

    candidate = result["findings"][
        "ethics_approval"
    ][0]

    assert candidate["context_classification"] == (
        "POSITIVE"
    )


def test_negative_ethics_context(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": (
            "Ethics approval was not obtained."
        )
    })

    candidate = result["findings"][
        "ethics_approval"
    ][0]

    assert candidate["context_classification"] == (
        "NEGATIVE"
    )


def test_negative_consent_context(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": (
            "Informed consent was not obtained."
        )
    })

    candidate = result["findings"][
        "informed_consent"
    ][0]

    assert candidate["context_classification"] == (
        "NEGATIVE"
    )


def test_consent_waiver_context(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Informed consent was waived."
    })

    candidate = result["findings"][
        "consent_waiver"
    ][0]

    assert candidate["context_classification"] == (
        "WAIVER"
    )


def test_ethics_exemption_context(
    mock_embeddings
):

    result = screen_semantic_evidence({
        "methods": "Ethics approval was not required."
    })

    candidate = result["findings"][
        "ethics_exemption"
    ][0]

    assert candidate["context_classification"] == (
        "EXEMPTION"
    )


# --------------------------------------------------
# INPUT VALIDATION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "threshold",
    [-0.1, 1.1, None, "invalid", True, float("nan")]
)
def test_invalid_threshold(threshold):

    with pytest.raises(ValueError):

        screen_semantic_evidence(
            {},
            threshold=threshold
        )


@pytest.mark.parametrize(
    "top_k",
    [0, -1, 1.5, None, True]
)
def test_invalid_top_k(top_k):

    with pytest.raises(ValueError):

        screen_semantic_evidence(
            {},
            top_k=top_k
        )


def test_invalid_sections():

    with pytest.raises(TypeError):

        screen_semantic_evidence(
            "Invalid sections"
        )


# --------------------------------------------------
# HYBRID MANUSCRIPT INTEGRATION
# --------------------------------------------------

@pytest.fixture
def sample_manuscript():

    return (
        "Abstract\n"
        "This clinical study evaluated patient outcomes.\n\n"
        "Methods\n"
        "The study included 100 patients. "
        "Ethics approval was obtained. "
        "Informed consent was obtained.\n\n"
        "Results\n"
        "The outcomes of 100 patients were evaluated."
    )


def test_semantic_disabled_by_default(
    sample_manuscript
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert result["semantic_screening"][
        "status"
    ] == "DISABLED"


def test_semantic_enabled(
    sample_manuscript,
    mock_embeddings
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_semantic=True
    )

    assert result["semantic_screening"][
        "status"
    ] == "COMPLETED"


def test_semantic_master_report_integration(
    sample_manuscript,
    mock_embeddings
):

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript,
        enable_semantic=True
    )

    assert result["semantic_screening"] == (
        result["manuscript_report"][
            "semantic_screening"
        ]
    )


def test_semantic_preserves_editorial_decision(
    sample_manuscript,
    mock_embeddings
):

    rule_based = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript
        )
    )

    hybrid = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript,
            enable_semantic=True
        )
    )

    assert rule_based["overall_decision"] == (
        hybrid["overall_decision"]
    )


def test_semantic_preserves_ethics_screening(
    sample_manuscript,
    mock_embeddings
):

    rule_based = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript
        )
    )

    hybrid = (
        manuscript_checker.analyze_manuscript_text(
            sample_manuscript,
            enable_semantic=True
        )
    )

    assert rule_based["ethics_screening"] == (
        hybrid["ethics_screening"]
    )


def test_disabled_semantic_does_not_load_model(
    sample_manuscript,
    monkeypatch
):

    def unexpected_screening(*args, **kwargs):

        pytest.fail(
            "Semantic screening should be disabled."
        )

    monkeypatch.setattr(
        manuscript_checker,
        "screen_semantic_evidence",
        unexpected_screening
    )

    result = manuscript_checker.analyze_manuscript_text(
        sample_manuscript
    )

    assert result["semantic_screening"][
        "status"
    ] == "DISABLED"


def test_file_based_semantic_integration(
    tmp_path,
    sample_manuscript,
    mock_embeddings
):

    manuscript_path = tmp_path / "manuscript.txt"

    manuscript_path.write_text(
        sample_manuscript,
        encoding="utf-8"
    )

    result = manuscript_checker.analyze_manuscript(
        str(manuscript_path),
        enable_semantic=True
    )

    assert result["semantic_screening"][
        "status"
    ] == "COMPLETED"

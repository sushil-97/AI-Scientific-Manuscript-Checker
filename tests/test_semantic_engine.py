import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from semantic_engine import (
    normalize_semantic_text,
    validate_semantic_input,
    get_semantic_configuration,
    SEMANTIC_MODEL_NAME,
    SEMANTIC_EMBEDDING_DIMENSION
)


# --------------------------------------------------
# TEXT NORMALIZATION TESTS
# --------------------------------------------------

def test_normal_text_preserved():

    text = "Informed consent was obtained."

    assert normalize_semantic_text(text) == text


def test_multiple_spaces_normalized():

    assert normalize_semantic_text(
        "Ethics   approval   was obtained."
    ) == "Ethics approval was obtained."


def test_newlines_normalized():

    assert normalize_semantic_text(
        "Ethics approval\nwas obtained."
    ) == "Ethics approval was obtained."


def test_tabs_normalized():

    assert normalize_semantic_text(
        "Ethics\tapproval\twas obtained."
    ) == "Ethics approval was obtained."


def test_surrounding_whitespace_removed():

    assert normalize_semantic_text(
        "   Informed consent.   "
    ) == "Informed consent."


@pytest.mark.parametrize(
    "original,expected",
    [
        ("ﬁndings", "findings"),
        ("ﬂow", "flow"),
        ("eﬀect", "effect"),
        ("eﬃcacy", "efficacy"),
        ("aﬄiction", "affliction")
    ]
)
def test_pdf_ligature_normalization(
    original,
    expected
):

    assert (
        normalize_semantic_text(original)
        == expected
    )


def test_capitalization_preserved():

    text = "The FDA approved the study."

    assert normalize_semantic_text(text) == text


def test_scientific_numbers_preserved():

    text = "The study included 250 patients."

    assert normalize_semantic_text(text) == text


def test_statistical_symbols_preserved():

    text = "The result was significant at p < 0.05."

    assert normalize_semantic_text(text) == text


def test_negation_preserved():

    text = "Informed consent was not obtained."

    assert normalize_semantic_text(text) == text


def test_empty_text_normalization():

    assert normalize_semantic_text("") == ""


def test_normalization_idempotence():

    text = "  Ethics   approval\nwas obtained.  "

    normalized = normalize_semantic_text(text)

    assert (
        normalize_semantic_text(normalized)
        == normalized
    )


# --------------------------------------------------
# INPUT VALIDATION TESTS
# --------------------------------------------------

def test_valid_semantic_input():

    assert validate_semantic_input(
        "Ethics approval was obtained."
    ) == "Ethics approval was obtained."


def test_valid_input_normalized():

    assert validate_semantic_input(
        "  Informed   consent.  "
    ) == "Informed consent."


@pytest.mark.parametrize(
    "invalid_text",
    [
        "",
        " ",
        "\n",
        "\t"
    ]
)
def test_empty_semantic_input_rejected(
    invalid_text
):

    with pytest.raises(ValueError):

        validate_semantic_input(invalid_text)


@pytest.mark.parametrize(
    "invalid_input",
    [
        None,
        123,
        3.14,
        [],
        {}
    ]
)
def test_invalid_input_type_rejected(
    invalid_input
):

    with pytest.raises(TypeError):

        validate_semantic_input(invalid_input)


# --------------------------------------------------
# SEMANTIC CONFIGURATION TESTS
# --------------------------------------------------

def test_semantic_configuration_structure():

    configuration = get_semantic_configuration()

    assert set(configuration.keys()) == {
        "model_name",
        "embedding_dimension",
        "similarity_metric",
        "framework",
        "architecture"
    }


def test_semantic_model_name():

    assert SEMANTIC_MODEL_NAME == (
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    assert (
        get_semantic_configuration()["model_name"]
        == SEMANTIC_MODEL_NAME
    )


def test_embedding_dimension():

    assert SEMANTIC_EMBEDDING_DIMENSION == 384

    assert (
        get_semantic_configuration()[
            "embedding_dimension"
        ] == 384
    )


def test_similarity_metric():

    assert (
        get_semantic_configuration()[
            "similarity_metric"
        ] == "cosine"
    )


def test_semantic_framework():

    assert (
        get_semantic_configuration()["framework"]
        == "sentence-transformers"
    )


def test_semantic_architecture():

    assert (
        get_semantic_configuration()["architecture"]
        == "transformer"
    )


def test_configuration_independence():

    first = get_semantic_configuration()

    first["embedding_dimension"] = 100

    second = get_semantic_configuration()

    assert second["embedding_dimension"] == 384

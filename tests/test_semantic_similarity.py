import sys
from pathlib import Path

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import semantic_engine

from semantic_engine import (
    calculate_cosine_similarity,
    calculate_text_similarity
)


# --------------------------------------------------
# COSINE SIMILARITY TESTS
# --------------------------------------------------

def test_identical_vectors():

    vector = [1, 2, 3]

    result = calculate_cosine_similarity(
        vector,
        vector
    )

    assert result == pytest.approx(1.0)


def test_opposite_vectors():

    result = calculate_cosine_similarity(
        [1, 0],
        [-1, 0]
    )

    assert result == pytest.approx(-1.0)


def test_orthogonal_vectors():

    result = calculate_cosine_similarity(
        [1, 0],
        [0, 1]
    )

    assert result == pytest.approx(0.0)


def test_scaled_vectors():

    result = calculate_cosine_similarity(
        [1, 2, 3],
        [2, 4, 6]
    )

    assert result == pytest.approx(1.0)


def test_known_cosine_similarity():

    result = calculate_cosine_similarity(
        [1, 0],
        [1, 1]
    )

    assert result == pytest.approx(
        1 / np.sqrt(2)
    )


def test_similarity_symmetry():

    vector_a = [1, 2, 3]

    vector_b = [3, 2, 1]

    first = calculate_cosine_similarity(
        vector_a,
        vector_b
    )

    second = calculate_cosine_similarity(
        vector_b,
        vector_a
    )

    assert first == pytest.approx(second)


def test_similarity_output_type():

    result = calculate_cosine_similarity(
        [1, 2],
        [2, 1]
    )

    assert isinstance(result, float)


def test_similarity_score_range():

    result = calculate_cosine_similarity(
        [1, -2, 3],
        [-3, 2, 1]
    )

    assert -1.0 <= result <= 1.0


def test_numpy_array_input():

    result = calculate_cosine_similarity(
        np.array([1, 0]),
        np.array([1, 0])
    )

    assert result == pytest.approx(1.0)


def test_full_embedding_dimension():

    vector = np.ones(384)

    result = calculate_cosine_similarity(
        vector,
        vector
    )

    assert result == pytest.approx(1.0)


# --------------------------------------------------
# INVALID EMBEDDING TESTS
# --------------------------------------------------

def test_mismatched_dimensions():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [1, 2],
            [1, 2, 3]
        )


def test_empty_vectors():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [],
            []
        )


def test_zero_first_vector():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [0, 0],
            [1, 2]
        )


def test_zero_second_vector():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [1, 2],
            [0, 0]
        )


def test_multidimensional_vectors():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [[1, 2]],
            [[1, 2]]
        )


def test_nan_embedding_values():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [1, np.nan],
            [1, 2]
        )


def test_infinite_embedding_values():

    with pytest.raises(ValueError):

        calculate_cosine_similarity(
            [1, np.inf],
            [1, 2]
        )


# --------------------------------------------------
# TEXT SIMILARITY INTEGRATION TESTS
# --------------------------------------------------

def test_identical_text_similarity(
    monkeypatch
):

    monkeypatch.setattr(
        semantic_engine,
        "generate_embeddings",
        lambda texts: np.array([
            [1.0, 0.0],
            [1.0, 0.0]
        ])
    )

    result = calculate_text_similarity(
        "Ethics approval was obtained.",
        "Ethics approval was obtained."
    )

    assert result == pytest.approx(1.0)


def test_text_similarity_calculation(
    monkeypatch
):

    monkeypatch.setattr(
        semantic_engine,
        "generate_embeddings",
        lambda texts: np.array([
            [1.0, 0.0],
            [1.0, 1.0]
        ])
    )

    result = calculate_text_similarity(
        "Informed consent was obtained.",
        "Participants provided consent."
    )

    assert result == pytest.approx(
        1 / np.sqrt(2)
    )


def test_text_similarity_batch_input(
    monkeypatch
):

    captured_texts = []

    def mock_generate_embeddings(texts):

        captured_texts.extend(texts)

        return np.array([
            [1.0, 0.0],
            [1.0, 0.0]
        ])

    monkeypatch.setattr(
        semantic_engine,
        "generate_embeddings",
        mock_generate_embeddings
    )

    calculate_text_similarity(
        "First scientific statement.",
        "Second scientific statement."
    )

    assert captured_texts == [
        "First scientific statement.",
        "Second scientific statement."
    ]


def test_empty_text_similarity_input():

    with pytest.raises(ValueError):

        calculate_text_similarity(
            "",
            "Valid scientific statement."
        )


def test_invalid_text_similarity_input():

    with pytest.raises(TypeError):

        calculate_text_similarity(
            None,
            "Valid scientific statement."
        )

import sys
from pathlib import Path

import numpy as np
import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import semantic_engine


# --------------------------------------------------
# MOCK TRANSFORMER MODEL
# --------------------------------------------------

class MockSemanticModel:

    def encode(self, texts, **kwargs):

        if isinstance(texts, str):

            return np.full(
                384,
                1 / np.sqrt(384)
            )

        return np.full(
            (len(texts), 384),
            1 / np.sqrt(384)
        )


@pytest.fixture
def mock_model(monkeypatch):

    model = MockSemanticModel()

    monkeypatch.setattr(
        semantic_engine,
        "load_semantic_model",
        lambda: model
    )

    return model


# --------------------------------------------------
# SINGLE EMBEDDING TESTS
# --------------------------------------------------

def test_single_embedding_shape(mock_model):

    embedding = semantic_engine.generate_embedding(
        "Ethics approval was obtained."
    )

    assert embedding.shape == (384,)


def test_single_embedding_type(mock_model):

    embedding = semantic_engine.generate_embedding(
        "Informed consent was obtained."
    )

    assert isinstance(embedding, np.ndarray)


def test_single_embedding_normalization(mock_model):

    embedding = semantic_engine.generate_embedding(
        "The study included 250 patients."
    )

    assert np.isclose(
        np.linalg.norm(embedding),
        1.0
    )


def test_single_embedding_empty_input(mock_model):

    with pytest.raises(ValueError):

        semantic_engine.generate_embedding("")


def test_single_embedding_invalid_input(mock_model):

    with pytest.raises(TypeError):

        semantic_engine.generate_embedding(None)


# --------------------------------------------------
# BATCH EMBEDDING TESTS
# --------------------------------------------------

def test_batch_embedding_shape(mock_model):

    embeddings = semantic_engine.generate_embeddings([
        "Ethics approval was obtained.",
        "Informed consent was obtained.",
        "Data are publicly available."
    ])

    assert embeddings.shape == (3, 384)


def test_batch_embedding_type(mock_model):

    embeddings = semantic_engine.generate_embeddings([
        "Ethics approval was obtained."
    ])

    assert isinstance(embeddings, np.ndarray)


def test_batch_embedding_normalization(mock_model):

    embeddings = semantic_engine.generate_embeddings([
        "Ethics approval was obtained.",
        "Informed consent was obtained."
    ])

    norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    assert np.allclose(norms, 1.0)


def test_batch_embedding_empty_input(mock_model):

    with pytest.raises(ValueError):

        semantic_engine.generate_embeddings([])


def test_batch_embedding_invalid_type(mock_model):

    with pytest.raises(TypeError):

        semantic_engine.generate_embeddings(
            "Invalid batch input."
        )


def test_batch_embedding_invalid_element(mock_model):

    with pytest.raises(TypeError):

        semantic_engine.generate_embeddings([
            "Valid sentence.",
            None
        ])


def test_batch_embedding_blank_element(mock_model):

    with pytest.raises(ValueError):

        semantic_engine.generate_embeddings([
            "Valid sentence.",
            " "
        ])


def test_batch_embedding_tuple_input(mock_model):

    embeddings = semantic_engine.generate_embeddings((
        "Ethics approval was obtained.",
        "Informed consent was obtained."
    ))

    assert embeddings.shape == (2, 384)


# --------------------------------------------------
# EMBEDDING DIMENSION SAFEGUARDS
# --------------------------------------------------

class InvalidDimensionModel:

    def encode(self, texts, **kwargs):

        if isinstance(texts, str):

            return np.zeros(128)

        return np.zeros(
            (len(texts), 128)
        )


def test_invalid_single_embedding_dimension(
    monkeypatch
):

    monkeypatch.setattr(
        semantic_engine,
        "load_semantic_model",
        lambda: InvalidDimensionModel()
    )

    with pytest.raises(RuntimeError):

        semantic_engine.generate_embedding(
            "Ethics approval was obtained."
        )


def test_invalid_batch_embedding_dimension(
    monkeypatch
):

    monkeypatch.setattr(
        semantic_engine,
        "load_semantic_model",
        lambda: InvalidDimensionModel()
    )

    with pytest.raises(RuntimeError):

        semantic_engine.generate_embeddings([
            "Ethics approval was obtained."
        ])

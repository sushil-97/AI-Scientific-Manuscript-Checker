import re
from functools import lru_cache

import numpy as np


# --------------------------------------------------
# SEMANTIC ENGINE CONFIGURATION
# --------------------------------------------------

SEMANTIC_MODEL_NAME = (
    "sentence-transformers/all-MiniLM-L6-v2"
)

SEMANTIC_EMBEDDING_DIMENSION = 384


# --------------------------------------------------
# TEXT NORMALIZATION
# --------------------------------------------------

def normalize_semantic_text(text):

    if not isinstance(text, str):

        raise TypeError(
            "Semantic input must be a string."
        )

    # Normalize common PDF ligatures
    text = (
        text
        .replace("ﬁ", "fi")
        .replace("ﬂ", "fl")
        .replace("ﬀ", "ff")
        .replace("ﬃ", "ffi")
        .replace("ﬄ", "ffl")
    )

    # Normalize whitespace
    text = re.sub(
        r"\s+",
        " ",
        text
    ).strip()

    return text


# --------------------------------------------------
# SEMANTIC INPUT VALIDATION
# --------------------------------------------------

def validate_semantic_input(text):

    normalized_text = normalize_semantic_text(
        text
    )

    if not normalized_text:

        raise ValueError(
            "Semantic input cannot be empty."
        )

    return normalized_text


# --------------------------------------------------
# SEMANTIC ENGINE CONFIGURATION REPORT
# --------------------------------------------------

def get_semantic_configuration():

    return {
        "model_name": SEMANTIC_MODEL_NAME,

        "embedding_dimension": (
            SEMANTIC_EMBEDDING_DIMENSION
        ),

        "similarity_metric": "cosine",

        "framework": "sentence-transformers",

        "architecture": "transformer"
    }

# --------------------------------------------------
# TRANSFORMER MODEL LOADING
# --------------------------------------------------

@lru_cache(maxsize=1)
def load_semantic_model():

    try:

        from sentence_transformers import (
            SentenceTransformer
        )

    except ImportError as exc:

        raise RuntimeError(
            "Sentence Transformers is not installed. "
            "Install the project dependencies."
        ) from exc

    try:

        model = SentenceTransformer(
            SEMANTIC_MODEL_NAME,
            device="cpu",
            trust_remote_code=False
        )

    except Exception as exc:

        raise RuntimeError(
            "Unable to load the semantic model."
        ) from exc

    actual_dimension = (
        model.get_sentence_embedding_dimension()
    )

    if actual_dimension != SEMANTIC_EMBEDDING_DIMENSION:

        raise RuntimeError(
            "Unexpected semantic embedding dimension. "
            f"Expected {SEMANTIC_EMBEDDING_DIMENSION}, "
            f"received {actual_dimension}."
        )

    return model

# --------------------------------------------------
# SEMANTIC EMBEDDING GENERATION
# --------------------------------------------------

def generate_embedding(text):

    normalized_text = validate_semantic_input(
        text
    )

    model = load_semantic_model()

    embedding = model.encode(
        normalized_text,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    if embedding.shape != (
        SEMANTIC_EMBEDDING_DIMENSION,
    ):

        raise RuntimeError(
            "Unexpected semantic embedding shape."
        )

    return embedding


# --------------------------------------------------
# BATCH EMBEDDING GENERATION
# --------------------------------------------------

def generate_embeddings(texts):

    if not isinstance(texts, (list, tuple)):

        raise TypeError(
            "Semantic batch input must be a list or tuple."
        )

    if not texts:

        raise ValueError(
            "Semantic batch input cannot be empty."
        )

    normalized_texts = [
        validate_semantic_input(text)
        for text in texts
    ]

    model = load_semantic_model()

    embeddings = model.encode(
        normalized_texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    expected_shape = (
        len(normalized_texts),
        SEMANTIC_EMBEDDING_DIMENSION
    )

    if embeddings.shape != expected_shape:

        raise RuntimeError(
            "Unexpected batch embedding shape."
        )

    return embeddings

# --------------------------------------------------
# COSINE SIMILARITY CALCULATION
# --------------------------------------------------

def calculate_cosine_similarity(
    embedding_a,
    embedding_b
):

    vector_a = np.asarray(
        embedding_a,
        dtype=float
    )

    vector_b = np.asarray(
        embedding_b,
        dtype=float
    )

    if vector_a.ndim != 1 or vector_b.ndim != 1:

        raise ValueError(
            "Embeddings must be one-dimensional."
        )

    if vector_a.shape != vector_b.shape:

        raise ValueError(
            "Embedding dimensions must match."
        )

    if vector_a.size == 0:

        raise ValueError(
            "Embeddings cannot be empty."
        )

    if (
        not np.all(np.isfinite(vector_a))
        or not np.all(np.isfinite(vector_b))
    ):

        raise ValueError(
            "Embeddings must contain finite values."
        )

    norm_a = np.linalg.norm(vector_a)

    norm_b = np.linalg.norm(vector_b)

    if norm_a == 0 or norm_b == 0:

        raise ValueError(
            "Cosine similarity is undefined "
            "for zero vectors."
        )

    similarity = np.dot(
        vector_a / norm_a,
        vector_b / norm_b
    )

    return float(
        np.clip(similarity, -1.0, 1.0)
    )


# --------------------------------------------------
# TEXT-BASED SEMANTIC SIMILARITY
# --------------------------------------------------

def calculate_text_similarity(
    text_a,
    text_b
):

    embeddings = generate_embeddings([
        text_a,
        text_b
    ])

    return calculate_cosine_similarity(
        embeddings[0],
        embeddings[1]
    )

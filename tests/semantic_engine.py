import re
from functools import lru_cache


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

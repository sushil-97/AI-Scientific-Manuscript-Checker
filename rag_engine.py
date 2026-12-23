import math

from semantic_engine import (
    SEMANTIC_MODEL_NAME,
    SEMANTIC_EMBEDDING_DIMENSION,
    validate_semantic_input
)


# --------------------------------------------------
# RAG ENGINE CONFIGURATION
# --------------------------------------------------

RAG_ENGINE_VERSION = "1.0"

RAG_KNOWLEDGE_BASE_VERSION = "1.0"

DEFAULT_RAG_TOP_K = 5

DEFAULT_RAG_SIMILARITY_THRESHOLD = 0.50


# --------------------------------------------------
# SUPPORTED SCIENTIFIC FRAMEWORKS
# --------------------------------------------------

SUPPORTED_FRAMEWORKS = {

    "CONSORT": {
        "name": (
            "Consolidated Standards of "
            "Reporting Trials"
        ),
        "study_type": (
            "Randomized controlled trials"
        ),
        "source_url": (
            "https://www.consort-statement.org/"
        )
    },

    "STROBE": {
        "name": (
            "Strengthening the Reporting of "
            "Observational Studies in Epidemiology"
        ),
        "study_type": (
            "Observational studies"
        ),
        "source_url": (
            "https://www.strobe-statement.org/"
        )
    },

    "PRISMA": {
        "name": (
            "Preferred Reporting Items for "
            "Systematic Reviews and Meta-Analyses"
        ),
        "study_type": (
            "Systematic reviews and meta-analyses"
        ),
        "source_url": (
            "https://www.prisma-statement.org/"
        )
    },

    "ARRIVE": {
        "name": (
            "Animal Research: Reporting "
            "of In Vivo Experiments"
        ),
        "study_type": (
            "Animal research"
        ),
        "source_url": (
            "https://arriveguidelines.org/"
        )
    }
}


# --------------------------------------------------
# RAG CONFIGURATION REPORT
# --------------------------------------------------

def get_rag_configuration():

    return {
        "engine_version": RAG_ENGINE_VERSION,

        "knowledge_base_version": (
            RAG_KNOWLEDGE_BASE_VERSION
        ),

        "embedding_model": SEMANTIC_MODEL_NAME,

        "embedding_dimension": (
            SEMANTIC_EMBEDDING_DIMENSION
        ),

        "similarity_metric": "cosine",

        "default_top_k": DEFAULT_RAG_TOP_K,

        "default_similarity_threshold": (
            DEFAULT_RAG_SIMILARITY_THRESHOLD
        ),

        "retrieval_method": "semantic_search",

        "editorial_verification_required": True
    }


# --------------------------------------------------
# FRAMEWORK RETRIEVAL
# --------------------------------------------------

def get_supported_frameworks():

    return {
        framework: metadata.copy()
        for framework, metadata
        in SUPPORTED_FRAMEWORKS.items()
    }


# --------------------------------------------------
# FRAMEWORK VALIDATION
# --------------------------------------------------

def validate_framework(framework):

    if not isinstance(framework, str):

        raise TypeError(
            "Framework must be a string."
        )

    normalized_framework = (
        framework.strip().upper()
    )

    if normalized_framework not in SUPPORTED_FRAMEWORKS:

        raise ValueError(
            f"Unsupported framework: {framework}"
        )

    return normalized_framework


# --------------------------------------------------
# RAG QUERY VALIDATION
# --------------------------------------------------

def validate_rag_query(query):

    return validate_semantic_input(query)


# --------------------------------------------------
# RETRIEVAL PARAMETER VALIDATION
# --------------------------------------------------

def validate_retrieval_parameters(
    top_k=DEFAULT_RAG_TOP_K,
    threshold=DEFAULT_RAG_SIMILARITY_THRESHOLD
):

    if (
        isinstance(top_k, bool)
        or not isinstance(top_k, int)
        or top_k < 1
    ):

        raise ValueError(
            "Top K must be a positive integer."
        )

    if (
        isinstance(threshold, bool)
        or not isinstance(threshold, (int, float))
        or not math.isfinite(threshold)
        or not 0 <= threshold <= 1
    ):

        raise ValueError(
            "Similarity threshold must be "
            "between 0 and 1."
        )

    return {
        "top_k": top_k,
        "threshold": float(threshold)
    }

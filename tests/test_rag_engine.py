import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from rag_engine import (
    RAG_ENGINE_VERSION,
    RAG_KNOWLEDGE_BASE_VERSION,
    DEFAULT_RAG_TOP_K,
    DEFAULT_RAG_SIMILARITY_THRESHOLD,
    get_rag_configuration,
    get_supported_frameworks,
    validate_framework,
    validate_rag_query,
    validate_retrieval_parameters
)

from semantic_engine import (
    SEMANTIC_MODEL_NAME,
    SEMANTIC_EMBEDDING_DIMENSION
)


# --------------------------------------------------
# RAG CONFIGURATION TESTS
# --------------------------------------------------

def test_rag_configuration_structure():

    configuration = get_rag_configuration()

    assert set(configuration.keys()) == {
        "engine_version",
        "knowledge_base_version",
        "embedding_model",
        "embedding_dimension",
        "similarity_metric",
        "default_top_k",
        "default_similarity_threshold",
        "retrieval_method",
        "editorial_verification_required"
    }


def test_rag_engine_version():

    assert RAG_ENGINE_VERSION == "1.0"

    assert get_rag_configuration()[
        "engine_version"
    ] == RAG_ENGINE_VERSION


def test_knowledge_base_version():

    assert RAG_KNOWLEDGE_BASE_VERSION == "1.0"

    assert get_rag_configuration()[
        "knowledge_base_version"
    ] == RAG_KNOWLEDGE_BASE_VERSION


def test_embedding_model_consistency():

    assert get_rag_configuration()[
        "embedding_model"
    ] == SEMANTIC_MODEL_NAME


def test_embedding_dimension_consistency():

    assert get_rag_configuration()[
        "embedding_dimension"
    ] == SEMANTIC_EMBEDDING_DIMENSION


def test_similarity_metric():

    assert get_rag_configuration()[
        "similarity_metric"
    ] == "cosine"


def test_default_top_k():

    assert DEFAULT_RAG_TOP_K == 5

    assert get_rag_configuration()[
        "default_top_k"
    ] == DEFAULT_RAG_TOP_K


def test_default_similarity_threshold():

    assert DEFAULT_RAG_SIMILARITY_THRESHOLD == 0.50

    assert get_rag_configuration()[
        "default_similarity_threshold"
    ] == DEFAULT_RAG_SIMILARITY_THRESHOLD


def test_retrieval_method():

    assert get_rag_configuration()[
        "retrieval_method"
    ] == "semantic_search"


def test_editorial_verification_required():

    assert get_rag_configuration()[
        "editorial_verification_required"
    ] is True


def test_configuration_independence():

    configuration = get_rag_configuration()

    configuration["default_top_k"] = 100

    assert get_rag_configuration()[
        "default_top_k"
    ] == 5


# --------------------------------------------------
# SCIENTIFIC FRAMEWORK REGISTRY TESTS
# --------------------------------------------------

def test_supported_framework_count():

    frameworks = get_supported_frameworks()

    assert len(frameworks) == 4


def test_supported_framework_names():

    frameworks = get_supported_frameworks()

    assert set(frameworks.keys()) == {
        "CONSORT",
        "STROBE",
        "PRISMA",
        "ARRIVE"
    }


@pytest.mark.parametrize(
    "framework",
    ["CONSORT", "STROBE", "PRISMA", "ARRIVE"]
)
def test_framework_metadata_structure(framework):

    metadata = get_supported_frameworks()[
        framework
    ]

    assert set(metadata.keys()) == {
        "name",
        "study_type",
        "source_url"
    }

    assert all(
        isinstance(value, str)
        and value.strip()
        for value in metadata.values()
    )


@pytest.mark.parametrize(
    "framework, expected_url",
    [
        (
            "CONSORT",
            "https://www.consort-statement.org/"
        ),
        (
            "STROBE",
            "https://www.strobe-statement.org/"
        ),
        (
            "PRISMA",
            "https://www.prisma-statement.org/"
        ),
        (
            "ARRIVE",
            "https://arriveguidelines.org/"
        )
    ]
)
def test_framework_source_url(
    framework,
    expected_url
):

    assert get_supported_frameworks()[
        framework
    ]["source_url"] == expected_url


def test_framework_registry_independence():

    frameworks = get_supported_frameworks()

    frameworks["CONSORT"]["name"] = (
        "Modified framework"
    )

    assert get_supported_frameworks()[
        "CONSORT"
    ]["name"] != "Modified framework"


# --------------------------------------------------
# FRAMEWORK VALIDATION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "framework",
    ["CONSORT", "STROBE", "PRISMA", "ARRIVE"]
)
def test_valid_framework(framework):

    assert validate_framework(
        framework
    ) == framework


def test_lowercase_framework():

    assert validate_framework(
        "consort"
    ) == "CONSORT"


def test_mixed_case_framework():

    assert validate_framework(
        "PrIsMa"
    ) == "PRISMA"


def test_framework_whitespace():

    assert validate_framework(
        "  STROBE  "
    ) == "STROBE"


def test_unknown_framework():

    with pytest.raises(ValueError):

        validate_framework("UNKNOWN")


def test_empty_framework():

    with pytest.raises(ValueError):

        validate_framework("")


@pytest.mark.parametrize(
    "framework",
    [None, 123, [], {}, True]
)
def test_invalid_framework_type(framework):

    with pytest.raises(TypeError):

        validate_framework(framework)


# --------------------------------------------------
# RAG QUERY VALIDATION TESTS
# --------------------------------------------------

def test_valid_rag_query():

    query = "Clinical trial registration requirements."

    assert validate_rag_query(query) == query


def test_rag_query_whitespace_normalization():

    query = (
        "  Clinical   trial\n"
        "registration requirements.  "
    )

    assert validate_rag_query(query) == (
        "Clinical trial registration requirements."
    )


def test_rag_query_ligature_normalization():

    assert validate_rag_query(
        "Scientiﬁc reporting guidelines."
    ) == "Scientific reporting guidelines."


@pytest.mark.parametrize(
    "query",
    ["", " ", "\n", "\t"]
)
def test_empty_rag_query(query):

    with pytest.raises(ValueError):

        validate_rag_query(query)


@pytest.mark.parametrize(
    "query",
    [None, 123, [], {}, True]
)
def test_invalid_rag_query_type(query):

    with pytest.raises(TypeError):

        validate_rag_query(query)


# --------------------------------------------------
# RETRIEVAL PARAMETER VALIDATION TESTS
# --------------------------------------------------

def test_default_retrieval_parameters():

    result = validate_retrieval_parameters()

    assert result == {
        "top_k": 5,
        "threshold": 0.50
    }


def test_custom_retrieval_parameters():

    result = validate_retrieval_parameters(
        top_k=10,
        threshold=0.75
    )

    assert result == {
        "top_k": 10,
        "threshold": 0.75
    }


def test_minimum_top_k():

    result = validate_retrieval_parameters(
        top_k=1
    )

    assert result["top_k"] == 1


@pytest.mark.parametrize(
    "threshold",
    [0.0, 1.0]
)
def test_threshold_boundaries(threshold):

    result = validate_retrieval_parameters(
        threshold=threshold
    )

    assert result["threshold"] == threshold


def test_threshold_float_conversion():

    result = validate_retrieval_parameters(
        threshold=1
    )

    assert isinstance(
        result["threshold"],
        float
    )


@pytest.mark.parametrize(
    "top_k",
    [0, -1, 1.5, None, "5", True]
)
def test_invalid_top_k(top_k):

    with pytest.raises(ValueError):

        validate_retrieval_parameters(
            top_k=top_k
        )


@pytest.mark.parametrize(
    "threshold",
    [
        -0.1,
        1.1,
        None,
        "invalid",
        True,
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_invalid_similarity_threshold(
    threshold
):

    with pytest.raises(ValueError):

        validate_retrieval_parameters(
            threshold=threshold
        )

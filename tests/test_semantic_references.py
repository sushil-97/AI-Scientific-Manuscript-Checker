import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from semantic_references import (
    SEMANTIC_REFERENCES,
    SEMANTIC_REFERENCE_VERSION,
    get_semantic_categories,
    get_reference_statements,
    get_all_semantic_references,
    get_semantic_reference_metadata
)


# --------------------------------------------------
# REFERENCE LIBRARY STRUCTURE TESTS
# --------------------------------------------------

def test_reference_library_type():

    assert isinstance(
        SEMANTIC_REFERENCES,
        dict
    )


def test_reference_category_count():

    assert len(SEMANTIC_REFERENCES) == 8


def test_reference_statement_count():

    total = sum(
        len(statements)
        for statements
        in SEMANTIC_REFERENCES.values()
    )

    assert total == 40


def test_expected_reference_categories():

    assert set(SEMANTIC_REFERENCES.keys()) == {

        "ethics_approval",
        "informed_consent",
        "consent_waiver",
        "ethics_exemption",
        "data_availability",
        "clinical_trial_registration",
        "competing_interests",
        "funding_disclosure"
    }


def test_reference_categories_sorted():

    categories = get_semantic_categories()

    assert categories == sorted(categories)


@pytest.mark.parametrize(
    "category",
    sorted(SEMANTIC_REFERENCES.keys())
)
def test_category_reference_statements(category):

    statements = get_reference_statements(
        category
    )

    assert isinstance(statements, list)

    assert len(statements) == 5

    assert all(
        isinstance(statement, str)
        and statement.strip()
        for statement in statements
    )


def test_no_duplicate_reference_statements():

    statements = [
        statement.strip().lower()
        for category_statements
        in SEMANTIC_REFERENCES.values()
        for statement
        in category_statements
    ]

    assert len(statements) == len(
        set(statements)
    )


# --------------------------------------------------
# REFERENCE RETRIEVAL TESTS
# --------------------------------------------------

def test_category_case_normalization():

    assert get_reference_statements(
        "ETHICS_APPROVAL"
    ) == get_reference_statements(
        "ethics_approval"
    )


def test_category_whitespace_normalization():

    assert get_reference_statements(
        "  informed_consent  "
    ) == get_reference_statements(
        "informed_consent"
    )


def test_unknown_reference_category():

    with pytest.raises(ValueError):

        get_reference_statements(
            "unknown_category"
        )


def test_empty_reference_category():

    with pytest.raises(ValueError):

        get_reference_statements("")


@pytest.mark.parametrize(
    "invalid_category",
    [None, 123, [], {}]
)
def test_invalid_reference_category_type(
    invalid_category
):

    with pytest.raises(TypeError):

        get_reference_statements(
            invalid_category
        )


def test_reference_statement_independence():

    statements = get_reference_statements(
        "ethics_approval"
    )

    statements.append(
        "Temporary test statement."
    )

    assert len(
        get_reference_statements(
            "ethics_approval"
        )
    ) == 5


def test_complete_reference_library():

    references = get_all_semantic_references()

    assert references == SEMANTIC_REFERENCES


def test_complete_library_independence():

    references = get_all_semantic_references()

    references["ethics_approval"].clear()

    assert len(
        get_reference_statements(
            "ethics_approval"
        )
    ) == 5


# --------------------------------------------------
# REFERENCE METADATA TESTS
# --------------------------------------------------

def test_reference_metadata_structure():

    metadata = get_semantic_reference_metadata()

    assert set(metadata.keys()) == {

        "reference_version",
        "category_count",
        "statement_count",
        "categories"
    }


def test_reference_library_version():

    assert SEMANTIC_REFERENCE_VERSION == "1.0"

    assert get_semantic_reference_metadata()[
        "reference_version"
    ] == "1.0"


def test_metadata_category_count():

    assert get_semantic_reference_metadata()[
        "category_count"
    ] == 8


def test_metadata_statement_count():

    assert get_semantic_reference_metadata()[
        "statement_count"
    ] == 40


def test_metadata_category_consistency():

    assert get_semantic_reference_metadata()[
        "categories"
    ] == get_semantic_categories()

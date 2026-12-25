import json

import pytest

import llm_provider

from llm_prompts import prepare_editorial_finding

from manuscript_checker import analyze_manuscript_text


@pytest.mark.parametrize(
    "field,value",
    [
        ("methods_count", -1),
        ("results_count", 2.5),
        ("difference", 1.5),
        ("p_value", 1.1),
        ("similarity", -0.1),
        ("evidence_count", True),
        ("p_value", float("nan")),
    ]
)
def test_invalid_editorial_numeric_values(
    field,
    value
):

    finding = {
        "module": "sample_size",
        "status": "DISCREPANCY",
        field: value
    }

    with pytest.raises(ValueError):

        prepare_editorial_finding(finding)


def test_signed_integer_difference_allowed():

    finding = {
        "module": "sample_size",
        "status": "DISCREPANCY",
        "difference": -2
    }

    result = prepare_editorial_finding(finding)

    assert result["difference"] == -2


def test_api_key_rejected_as_model(monkeypatch):

    secret = "example-private-api-key"

    monkeypatch.setenv(
        "OPENAI_API_KEY",
        secret
    )

    def unexpected_client():

        pytest.fail(
            "External client must not be created."
        )

    monkeypatch.setattr(
        llm_provider,
        "create_openai_client",
        unexpected_client
    )

    report = (
        llm_provider.generate_editorial_explanation(
            findings=[
                {
                    "module": "sample_size",
                    "status": "DISCREPANCY"
                }
            ],
            enabled=True,
            authorize_external_transmission=True,
            model=secret
        )
    )

    assert report["status"] == "CONFIGURATION_ERROR"

    assert report["external_transmission_attempted"] is False

    assert secret not in json.dumps(report)


def test_manuscript_content_not_printed(capsys):

    confidential_marker = "CONFIDENTIAL_TEST_MARKER"

    manuscript = (
        "Abstract\n"
        "A descriptive scientific study.\n"
        "Methods\n"
        "We evaluated 100 participants.\n"
        "Results\n"
        f"{confidential_marker}. "
        "A total of 100 participants were evaluated.\n"
    )

    result = analyze_manuscript_text(manuscript)

    captured = capsys.readouterr()

    assert confidential_marker in result["sections"]["results"]

    assert confidential_marker not in captured.out

    assert confidential_marker not in captured.err

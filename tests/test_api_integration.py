import pytest

from fastapi.testclient import TestClient

import api


client = TestClient(api.app)


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json()["status"] == "ok"


def test_openapi_schema():

    response = client.get("/openapi.json")

    assert response.status_code == 200

    assert "/v1/analyze" in response.json()["paths"]


def test_manuscript_analysis():

    manuscript = """
    Abstract
    This study investigated clinical outcomes.

    Methods
    A total of 100 participants were included.

    Results
    All 100 participants completed the study.

    Discussion
    The findings were evaluated.

    Data Availability
    Data are available upon reasonable request.
    """

    response = client.post(
        "/v1/analyze",
        json={"text": manuscript},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "completed"
    assert isinstance(result["overall_decision"], dict)
    assert isinstance(result["manuscript_report"], dict)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"text": ""},
        {"text": "   "},
        {"text": 123},
        {"text": None},
        {"text": "A" * 200001},
        {"text": "Sample", "enable_llm": True},
    ],
)
def test_invalid_manuscript_requests(payload):

    response = client.post(
        "/v1/analyze",
        json=payload,
    )

    assert response.status_code == 422


def test_api_disables_external_processing(
    monkeypatch,
):

    def mock_analyze(text, **kwargs):

        assert kwargs["enable_semantic"] is False
        assert kwargs["enable_rag"] is False
        assert kwargs["enable_llm"] is False

        assert (
            kwargs["authorize_external_transmission"]
            is False
        )

        return {
            "overall_decision": {},
            "manuscript_report": {},
        }

    monkeypatch.setattr(
        api,
        "analyze_manuscript_text",
        mock_analyze,
    )

    response = client.post(
        "/v1/analyze",
        json={"text": "Synthetic manuscript"},
    )

    assert response.status_code == 200


def test_internal_error_does_not_expose_details(
    monkeypatch,
):

    def mock_analyze(*args, **kwargs):

        raise RuntimeError(
            "Sensitive internal information"
        )

    monkeypatch.setattr(
        api,
        "analyze_manuscript_text",
        mock_analyze,
    )

    response = client.post(
        "/v1/analyze",
        json={"text": "Synthetic manuscript"},
    )

    assert response.status_code == 500

    assert response.json() == {
        "detail": "Manuscript analysis failed."
    }

from io import BytesIO
from pathlib import Path

import pymupdf
import pytest

from docx import Document
from fastapi.testclient import TestClient

import api


client = TestClient(api.app)


MANUSCRIPT = """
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


def generate_manuscript(extension):

    if extension == ".txt":

        return MANUSCRIPT.encode("utf-8")

    if extension == ".docx":

        document = Document()

        for line in MANUSCRIPT.splitlines():

            document.add_paragraph(line)

        buffer = BytesIO()

        document.save(buffer)

        return buffer.getvalue()

    if extension == ".pdf":

        with pymupdf.open() as document:

            page = document.new_page()

            page.insert_text(
                (72, 72),
                MANUSCRIPT,
                fontsize=11,
            )

            return document.tobytes()

    raise ValueError("Unsupported test format")


@pytest.mark.parametrize(
    "extension",
    [".txt", ".docx", ".pdf"],
)
def test_supported_file_upload(extension):

    response = client.post(
        "/v1/analyze/file",
        files={
            "file": (
                f"test{extension}",
                generate_manuscript(extension),
            )
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["status"] == "completed"

    assert isinstance(
        result["manuscript_report"],
        dict,
    )


def test_unsupported_file_format():

    response = client.post(
        "/v1/analyze/file",
        files={"file": ("test.exe", b"test")},
    )

    assert response.status_code == 415


def test_empty_file():

    response = client.post(
        "/v1/analyze/file",
        files={"file": ("test.txt", b"")},
    )

    assert response.status_code == 422


def test_oversized_file(monkeypatch):

    monkeypatch.setattr(
        api,
        "MAX_UPLOAD_BYTES",
        64,
    )

    response = client.post(
        "/v1/analyze/file",
        files={"file": ("test.txt", b"A" * 65)},
    )

    assert response.status_code == 413


@pytest.mark.parametrize(
    "extension",
    [".pdf", ".docx"],
)
def test_invalid_document(extension):

    response = client.post(
        "/v1/analyze/file",
        files={
            "file": (
                f"invalid{extension}",
                b"Invalid document content",
            )
        },
    )

    assert response.status_code == 422


def test_missing_file():

    response = client.post("/v1/analyze/file")

    assert response.status_code == 422


def test_temporary_file_cleanup(monkeypatch):

    temporary_paths = []

    def mock_analyze(file_path, **kwargs):

        path = Path(file_path)

        assert path.exists()

        assert path.name == "manuscript.txt"

        assert kwargs["enable_llm"] is False

        assert (
            kwargs["authorize_external_transmission"]
            is False
        )

        temporary_paths.append(path)

        return {
            "overall_decision": {},
            "manuscript_report": {},
        }

    monkeypatch.setattr(
        api,
        "analyze_manuscript",
        mock_analyze,
    )

    response = client.post(
        "/v1/analyze/file",
        files={
            "file": (
                "../../test.txt",
                b"Synthetic manuscript",
            )
        },
    )

    assert response.status_code == 200

    assert len(temporary_paths) == 1

    assert not temporary_paths[0].exists()

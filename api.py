from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)

from manuscript_checker import analyze_manuscript_text
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

import pymupdf

from docx.opc.exceptions import PackageNotFoundError

from fastapi import File, UploadFile

from manuscript_checker import analyze_manuscript

MAX_MANUSCRIPT_CHARACTERS = 200000
MAX_UPLOAD_BYTES = 10 * 1024 * 1024

SUPPORTED_FILE_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".txt",
}

app = FastAPI(
    title="AI Scientific Manuscript Checker API",
    description=(
        "REST API for automated scientific manuscript "
        "quality and discrepancy screening."
    ),
    version="1.0.0",
)


class ManuscriptRequest(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        strict=True,
    )

    text: str = Field(
        min_length=1,
        max_length=MAX_MANUSCRIPT_CHARACTERS,
    )

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):

        if not value.strip():
            raise ValueError(
                "Manuscript text cannot be empty"
            )

        return value


class ManuscriptResponse(BaseModel):

    status: Literal["completed"]

    overall_decision: dict[str, Any]

    manuscript_report: dict[str, Any]


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
):
    return JSONResponse(
        status_code=422,
        content={
            "detail": (
                "Invalid manuscript request. "
                "Provide valid manuscript text or a supported "
                "manuscript file within the permitted limits."
            )
        },
    )


@app.get("/health")
def health_check():

    return {
        "status": "ok",
        "service": "manuscript-checker",
    }


@app.post(
    "/v1/analyze",
    response_model=ManuscriptResponse,
)
def analyze(request: ManuscriptRequest):

    try:

        result = analyze_manuscript_text(
            request.text,
            enable_semantic=False,
            enable_rag=False,
            enable_llm=False,
            authorize_external_transmission=False,
        )

        return ManuscriptResponse(
            status="completed",
            overall_decision=result["overall_decision"],
            manuscript_report=result["manuscript_report"],
        )

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Manuscript analysis failed.",
        ) from None

@app.post(
    "/v1/analyze/file",
    response_model=ManuscriptResponse,
)
def analyze_file(file: UploadFile = File(...)):

    try:

        extension = Path(
            file.filename or ""
        ).suffix.lower()

        if extension not in SUPPORTED_FILE_EXTENSIONS:

            raise HTTPException(
                status_code=415,
                detail="Only PDF, DOCX and TXT files are supported.",
            )

        content = file.file.read(
            MAX_UPLOAD_BYTES + 1
        )

        if not content:

            raise HTTPException(
                status_code=422,
                detail="Uploaded manuscript is empty.",
            )

        if len(content) > MAX_UPLOAD_BYTES:

            raise HTTPException(
                status_code=413,
                detail="Manuscript exceeds the 10 MiB file size limit.",
            )

        with TemporaryDirectory(
            prefix="manuscript-api-"
        ) as directory:

            manuscript_path = (
                Path(directory)
                / f"manuscript{extension}"
            )

            manuscript_path.write_bytes(content)

            result = analyze_manuscript(
                str(manuscript_path),
                enable_semantic=False,
                enable_rag=False,
                enable_llm=False,
                authorize_external_transmission=False,
            )

        return ManuscriptResponse(
            status="completed",
            overall_decision=result["overall_decision"],
            manuscript_report=result["manuscript_report"],
        )

    except HTTPException:

        raise

    except (
        ValueError,
        pymupdf.FileDataError,
        PackageNotFoundError,
        BadZipFile,
    ):

        raise HTTPException(
            status_code=422,
            detail="The uploaded manuscript could not be processed.",
        ) from None

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="Manuscript analysis failed.",
        ) from None

    finally:

        file.file.close()

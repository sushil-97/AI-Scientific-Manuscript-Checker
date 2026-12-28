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


MAX_MANUSCRIPT_CHARACTERS = 200000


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
                "Provide non-empty manuscript text "
                "within the permitted character limit."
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

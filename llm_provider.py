import os
import json
import re
from llm_grounding import assess_llm_grounding
from llm_engine import (
    DEFAULT_LLM_PROVIDER,
    DEFAULT_LLM_MAX_OUTPUT_TOKENS,
    validate_llm_provider,
    validate_llm_parameters,
    build_llm_explanation_report
)

from llm_prompts import (
    build_editorial_prompt
)


LLM_REQUEST_TIMEOUT = 60.0

MAX_RESPONSE_CHARACTERS = 30000


# ==================================================
# API CONFIGURATION
# ==================================================

def get_openai_api_key():

    api_key = os.environ.get(
        "OPENAI_API_KEY", ""
    ).strip()

    if not api_key:

        raise RuntimeError(
            "OpenAI API key is not configured."
        )

    return api_key


def resolve_llm_model(model=None):

    if model is None:

        model = os.environ.get(
            "OPENAI_MODEL", ""
        )

    if (
        not isinstance(model, str)
        or not model.strip()
    ):
        raise ValueError(
            "An OpenAI model must be configured."
        )

    model = model.strip()

    api_key = os.environ.get(
        "OPENAI_API_KEY", ""
    ).strip()

    if (
        not re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9._:-]{0,127}",
            model
        )
        or model.lower().startswith("sk-")
        or (api_key and model == api_key)
    ):
        raise ValueError(
            "Invalid OpenAI model identifier."
        )

    return model

# ==================================================
# OPENAI CLIENT INITIALIZATION
# ==================================================

def create_openai_client():

    api_key = get_openai_api_key()

    from openai import OpenAI

    return OpenAI(
        api_key=api_key,
        base_url="https://api.openai.com/v1",
        timeout=LLM_REQUEST_TIMEOUT,
        max_retries=0
    )


# ==================================================
# RESPONSE TEXT VALIDATION
# ==================================================

def validate_response_text(value):

    if not isinstance(value, str):

        raise TypeError(
            "Response field must be a string."
        )

    normalized = value.strip()

    if not normalized:

        raise ValueError(
            "Response field cannot be empty."
        )

    return normalized


def reject_duplicate_json_keys(pairs):

    result = {}

    for key, value in pairs:

        if key in result:

            raise ValueError(
                "Duplicate JSON field detected."
            )

        result[key] = value

    return result


# ==================================================
# STRUCTURED LLM RESPONSE VALIDATION
# ==================================================

def validate_llm_response(
    response_text,
    expected_finding_ids
):

    if not isinstance(response_text, str):

        raise TypeError(
            "LLM response must be a string."
        )

    if not response_text.strip():

        raise ValueError(
            "LLM response cannot be empty."
        )

    if len(response_text) > (
        MAX_RESPONSE_CHARACTERS
    ):

        raise ValueError(
            "Maximum response length exceeded."
        )

    response = json.loads(
        response_text,
        object_pairs_hook=reject_duplicate_json_keys
    )

    if not isinstance(response, dict):

        raise ValueError(
            "LLM response must be a JSON object."
        )

    expected_fields = {
        "summary",
        "findings",
        "limitations"
    }

    if set(response.keys()) != expected_fields:

        raise ValueError(
            "Invalid LLM response structure."
        )

    summary = validate_response_text(
        response["summary"]
    )

    if not isinstance(
        response["findings"], list
    ):

        raise ValueError(
            "Response findings must be a list."
        )

    if not isinstance(
        response["limitations"], list
    ):

        raise ValueError(
            "Response limitations must be a list."
        )

    expected_ids = set(
        expected_finding_ids
    )

    validated_findings = []

    seen_ids = set()

    for finding in response["findings"]:

        if not isinstance(finding, dict):

            raise ValueError(
                "Invalid response finding."
            )

        required_fields = {
            "finding_id",
            "explanation",
            "recommendation"
        }

        if set(finding.keys()) != required_fields:

            raise ValueError(
                "Invalid response finding fields."
            )

        finding_id = finding["finding_id"]

        if (
            not isinstance(finding_id, str)
            or finding_id not in expected_ids
        ):

            raise ValueError(
                "Unknown editorial finding ID."
            )

        if finding_id in seen_ids:

            raise ValueError(
                "Duplicate editorial finding ID."
            )

        seen_ids.add(finding_id)

        validated_findings.append({
            "finding_id": finding_id,
            "explanation": validate_response_text(
                finding["explanation"]
            ),
            "recommendation": validate_response_text(
                finding["recommendation"]
            )
        })

    if seen_ids != expected_ids:

        raise ValueError(
            "Required editorial findings are missing."
        )

    limitations = [
        validate_response_text(item)
        for item in response["limitations"]
    ]

    mandatory_limitation = (
        "AI-generated explanations require "
        "human editorial verification."
    )

    if mandatory_limitation not in limitations:

        limitations.append(
            mandatory_limitation
        )

    return {
        "summary": summary,
        "findings": validated_findings,
        "limitations": limitations
    }


# ==================================================
# LLM EDITORIAL EXPLANATION GENERATION
# ==================================================

def generate_editorial_explanation(
    findings,
    guidelines=None,
    enabled=False,
    authorize_external_transmission=False,
    provider=DEFAULT_LLM_PROVIDER,
    model=None,
    max_output_tokens=DEFAULT_LLM_MAX_OUTPUT_TOKENS
):

    report = build_llm_explanation_report()

    report.update({
        "external_transmission_attempted": False,
        "response_validation_passed": False,
        "structural_validation_passed": False,
        "grounding_assessment": None,
        "semantic_accuracy_verified": False,
        "prompt_version": None,
        "error_type": None
    })

    # LLM remains disabled by default.
    if enabled is not True:

        return report

    # Require explicit authorization.
    if authorize_external_transmission is not True:

        report["status"] = "BLOCKED"

        report["reason"] = (
            "External transmission of editorial "
            "findings was not authorized."
        )

        return report

    # Prepare and validate configuration.
    try:

        provider = validate_llm_provider(
            provider
        )

        report["provider"] = provider

        model = resolve_llm_model(model)

        report["model"] = model

        parameters = validate_llm_parameters(
            max_output_tokens=max_output_tokens
        )

        prompt = build_editorial_prompt(
            findings,
            guidelines
        )

        report["prompt_version"] = (
            prompt["prompt_version"]
        )

        expected_finding_ids = [
            item["finding_id"]
            for item in prompt["context"]["findings"]
        ]

        client = create_openai_client()

    except Exception as error:

        report["status"] = "CONFIGURATION_ERROR"

        report["error_type"] = (
            type(error).__name__
        )

        report["reason"] = (
            "LLM configuration or editorial "
            "input validation failed."
        )

        return report

    # Generate the editorial explanation.
    try:

        report[
            "external_transmission_attempted"
        ] = True

        response = client.responses.create(
            model=model,
            instructions=prompt["system_prompt"],
            input=prompt["user_prompt"],
            max_output_tokens=(
                parameters["max_output_tokens"]
            ),
            text={
                "format": {
                    "type": "json_object"
                }
            },
            store=False
        )

    except Exception as error:

        report["status"] = "API_ERROR"

        report["error_type"] = (
            type(error).__name__
        )

        report["reason"] = (
            "LLM provider request failed."
        )

        return report

    finally:

        try:

            client.close()

        except Exception:

            pass

    # Reject incomplete or invalid responses.
    try:

        if response.status != "completed":

            raise ValueError(
                "LLM response was not completed."
            )

        explanation = validate_llm_response(
            response.output_text,
            expected_finding_ids
        )
        report["structural_validation_passed"] = True

        source_findings = {
            item["finding_id"]: item
            for item in prompt["context"]["findings"]
        }

        grounding = assess_llm_grounding(
            explanation,
            source_findings,
        )

        report["grounding_assessment"] = grounding

        if grounding["status"] == "REVIEW_REQUIRED":

            report["status"] = "INVALID_RESPONSE"

            report["error_type"] = "GroundingRiskDetected"

            report["reason"] = (
                "The generated explanation contains "
                "potentially unsupported claims and "
                "has been withheld."
            )

            return report

    except Exception as error:

        report["status"] = "INVALID_RESPONSE"

        report["error_type"] = (
            type(error).__name__
        )

        report["reason"] = (
            "LLM response validation failed."
        )

        return report

    # Successful structured explanation.
    report["status"] = "COMPLETED"

    report["explanation_generated"] = True

    report["response_validation_passed"] = True

    report["editorial_explanation"] = explanation

    report["editorial_decision_modified"] = False

    report["human_verification_required"] = True

    report["reason"] = (
        "Editorial explanation generated. "
        "Human verification is required."
    )

    return report

import sys
from pathlib import Path

import pytest

sys.path.insert(
    0,
    str(Path(__file__).resolve().parent.parent)
)

from llm_engine import (
    LLM_ENGINE_VERSION,
    DEFAULT_LLM_PROVIDER,
    DEFAULT_LLM_TEMPERATURE,
    DEFAULT_LLM_MAX_OUTPUT_TOKENS,
    get_llm_configuration,
    get_supported_llm_providers,
    validate_llm_provider,
    validate_llm_parameters,
    get_editorial_safeguards,
    validate_explanation_input,
    build_llm_explanation_report
)


# ==================================================
# PART A: LLM CONFIGURATION
# ==================================================

def test_llm_engine_version():

    assert LLM_ENGINE_VERSION == "1.0"


def test_default_llm_provider():

    assert DEFAULT_LLM_PROVIDER == "openai"


def test_default_temperature():

    assert DEFAULT_LLM_TEMPERATURE == 0.0


def test_default_max_output_tokens():

    assert DEFAULT_LLM_MAX_OUTPUT_TOKENS == 1500


def test_llm_configuration_fields():

    configuration = get_llm_configuration()

    expected_fields = {
        "engine_version",
        "default_provider",
        "default_temperature",
        "default_max_output_tokens",
        "enabled_by_default",
        "purpose",
        "supported_providers",
        "editorial_safeguards"
    }

    assert set(configuration.keys()) == expected_fields


def test_llm_disabled_by_default():

    configuration = get_llm_configuration()

    assert configuration["enabled_by_default"] is False


def test_llm_configuration_purpose():

    configuration = get_llm_configuration()

    assert configuration["purpose"] == (
        "Editorial explanation generation"
    )


def test_configuration_independence():

    configuration = get_llm_configuration()

    configuration["editorial_safeguards"][
        "human_verification_required"
    ] = False

    assert get_llm_configuration()[
        "editorial_safeguards"
    ]["human_verification_required"] is True


# ==================================================
# PART B: PROVIDER VALIDATION
# ==================================================

def test_supported_provider_registry():

    providers = get_supported_llm_providers()

    assert "openai" in providers


def test_openai_provider_metadata():

    providers = get_supported_llm_providers()

    assert providers["openai"] == {
        "name": "OpenAI",
        "deployment": "cloud",
        "api_key_required": True
    }


def test_provider_registry_independence():

    providers = get_supported_llm_providers()

    providers["openai"]["name"] = "Modified"

    assert get_supported_llm_providers()[
        "openai"
    ]["name"] == "OpenAI"


@pytest.mark.parametrize(
    "provider",
    [
        "openai",
        "OPENAI",
        "OpenAI",
        " openai "
    ]
)
def test_valid_provider_normalization(provider):

    assert validate_llm_provider(provider) == "openai"


@pytest.mark.parametrize(
    "provider",
    [
        "",
        "unknown",
        "unsupported",
        "   "
    ]
)
def test_unsupported_provider(provider):

    with pytest.raises(ValueError):

        validate_llm_provider(provider)


@pytest.mark.parametrize(
    "provider",
    [
        None,
        123,
        True,
        [],
        {}
    ]
)
def test_invalid_provider_type(provider):

    with pytest.raises(TypeError):

        validate_llm_provider(provider)


# ==================================================
# PART C: GENERATION PARAMETER VALIDATION
# ==================================================

def test_default_generation_parameters():

    result = validate_llm_parameters()

    assert result == {
        "temperature": 0.0,
        "max_output_tokens": 1500
    }


@pytest.mark.parametrize(
    "temperature",
    [0, 0.25, 0.5, 0.75, 1]
)
def test_valid_temperature(temperature):

    result = validate_llm_parameters(
        temperature=temperature
    )

    assert result["temperature"] == float(
        temperature
    )


@pytest.mark.parametrize(
    "temperature",
    [
        -0.1,
        1.1,
        None,
        "invalid",
        True,
        False,
        float("nan"),
        float("inf"),
        float("-inf")
    ]
)
def test_invalid_temperature(temperature):

    with pytest.raises(ValueError):

        validate_llm_parameters(
            temperature=temperature
        )


@pytest.mark.parametrize(
    "max_output_tokens",
    [1, 100, 1500, 3000]
)
def test_valid_output_token_limit(max_output_tokens):

    result = validate_llm_parameters(
        max_output_tokens=max_output_tokens
    )

    assert result["max_output_tokens"] == (
        max_output_tokens
    )


@pytest.mark.parametrize(
    "max_output_tokens",
    [
        0,
        -1,
        1.5,
        None,
        True,
        False,
        "1500"
    ]
)
def test_invalid_output_token_limit(max_output_tokens):

    with pytest.raises(ValueError):

        validate_llm_parameters(
            max_output_tokens=max_output_tokens
        )


def test_temperature_float_conversion():

    result = validate_llm_parameters(
        temperature=1
    )

    assert isinstance(
        result["temperature"],
        float
    )


# ==================================================
# PART D: EDITORIAL SAFEGUARDS
# ==================================================

def test_human_verification_required():

    safeguards = get_editorial_safeguards()

    assert safeguards[
        "human_verification_required"
    ] is True


@pytest.mark.parametrize(
    "safeguard",
    [
        "editorial_decision_override_allowed",
        "unsupported_claims_allowed",
        "fabricated_references_allowed",
        "automatic_rejection_allowed",
        "automatic_acceptance_allowed",
        "full_manuscript_transmission_allowed"
    ]
)
def test_prohibited_llm_behaviour(safeguard):

    safeguards = get_editorial_safeguards()

    assert safeguards[safeguard] is False


def test_editorial_safeguard_independence():

    safeguards = get_editorial_safeguards()

    safeguards[
        "editorial_decision_override_allowed"
    ] = True

    assert get_editorial_safeguards()[
        "editorial_decision_override_allowed"
    ] is False


def test_editorial_safeguard_count():

    assert len(
        get_editorial_safeguards()
    ) == 7


# ==================================================
# PART E: EXPLANATION INPUT VALIDATION
# ==================================================

def test_valid_explanation_input():

    findings = {
        "module": "sample_size",
        "status": "POTENTIAL_DISCREPANCY",
        "methods_count": 250,
        "results_count": 230
    }

    result = validate_explanation_input(
        findings
    )

    assert result == findings


def test_empty_explanation_input():

    with pytest.raises(ValueError):

        validate_explanation_input({})


@pytest.mark.parametrize(
    "findings",
    [
        None,
        [],
        "Manuscript text",
        123,
        True
    ]
)
def test_invalid_explanation_input(findings):

    with pytest.raises(TypeError):

        validate_explanation_input(findings)


# ==================================================
# PART F: INITIAL EXPLANATION REPORT
# ==================================================

def test_initial_report_disabled():

    report = build_llm_explanation_report()

    assert report["status"] == "DISABLED"


def test_initial_report_engine_version():

    report = build_llm_explanation_report()

    assert report["engine_version"] == (
        LLM_ENGINE_VERSION
    )


def test_initial_report_no_provider():

    report = build_llm_explanation_report()

    assert report["provider"] is None


def test_initial_report_no_model():

    report = build_llm_explanation_report()

    assert report["model"] is None


def test_initial_report_no_generated_explanation():

    report = build_llm_explanation_report()

    assert report["explanation_generated"] is False


def test_initial_report_explanation_is_none():

    report = build_llm_explanation_report()

    assert report["editorial_explanation"] is None


def test_initial_report_decision_not_modified():

    report = build_llm_explanation_report()

    assert report[
        "editorial_decision_modified"
    ] is False


def test_initial_report_human_verification():

    report = build_llm_explanation_report()

    assert report[
        "human_verification_required"
    ] is True


def test_initial_report_disabled_reason():

    report = build_llm_explanation_report()

    assert report["reason"] == (
        "LLM editorial explanation was not enabled."
    )


def test_initial_report_independence():

    report = build_llm_explanation_report()

    report["status"] = "MODIFIED"

    assert build_llm_explanation_report()[
        "status"
    ] == "DISABLED"

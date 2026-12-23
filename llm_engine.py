import math


LLM_ENGINE_VERSION = "1.0"

DEFAULT_LLM_PROVIDER = "openai"

DEFAULT_LLM_TEMPERATURE = 0.0

DEFAULT_LLM_MAX_OUTPUT_TOKENS = 1500


SUPPORTED_LLM_PROVIDERS = {
    "openai": {
        "name": "OpenAI",
        "deployment": "cloud",
        "api_key_required": True
    }
}


EDITORIAL_SAFEGUARDS = {
    "human_verification_required": True,
    "editorial_decision_override_allowed": False,
    "unsupported_claims_allowed": False,
    "fabricated_references_allowed": False,
    "automatic_rejection_allowed": False,
    "automatic_acceptance_allowed": False,
    "full_manuscript_transmission_allowed": False
}


# ==================================================
# LLM CONFIGURATION
# ==================================================

def get_llm_configuration():

    return {
        "engine_version": LLM_ENGINE_VERSION,
        "default_provider": DEFAULT_LLM_PROVIDER,
        "default_temperature": DEFAULT_LLM_TEMPERATURE,
        "default_max_output_tokens": (
            DEFAULT_LLM_MAX_OUTPUT_TOKENS
        ),
        "enabled_by_default": False,
        "purpose": "Editorial explanation generation",
        "supported_providers": list(
            SUPPORTED_LLM_PROVIDERS.keys()
        ),
        "editorial_safeguards": (
            EDITORIAL_SAFEGUARDS.copy()
        )
    }


# ==================================================
# SUPPORTED PROVIDERS
# ==================================================

def get_supported_llm_providers():

    return {
        provider: metadata.copy()
        for provider, metadata
        in SUPPORTED_LLM_PROVIDERS.items()
    }


def validate_llm_provider(provider):

    if not isinstance(provider, str):

        raise TypeError(
            "LLM provider must be a string."
        )

    normalized_provider = (
        provider.strip().lower()
    )

    if normalized_provider not in (
        SUPPORTED_LLM_PROVIDERS
    ):

        raise ValueError(
            f"Unsupported LLM provider: {provider}"
        )

    return normalized_provider


# ==================================================
# GENERATION PARAMETER VALIDATION
# ==================================================

def validate_llm_parameters(
    temperature=DEFAULT_LLM_TEMPERATURE,
    max_output_tokens=DEFAULT_LLM_MAX_OUTPUT_TOKENS
):

    if (
        isinstance(temperature, bool)
        or not isinstance(temperature, (int, float))
        or not math.isfinite(temperature)
        or not 0 <= temperature <= 1
    ):

        raise ValueError(
            "Temperature must be between 0 and 1."
        )

    if (
        isinstance(max_output_tokens, bool)
        or not isinstance(max_output_tokens, int)
        or max_output_tokens < 1
    ):

        raise ValueError(
            "Maximum output tokens must be "
            "a positive integer."
        )

    return {
        "temperature": float(temperature),
        "max_output_tokens": max_output_tokens
    }


# ==================================================
# EDITORIAL SAFEGUARDS
# ==================================================

def get_editorial_safeguards():

    return EDITORIAL_SAFEGUARDS.copy()


# ==================================================
# LLM EXPLANATION INPUT VALIDATION
# ==================================================

def validate_explanation_input(findings):

    if not isinstance(findings, dict):

        raise TypeError(
            "Editorial findings must be a dictionary."
        )

    if not findings:

        raise ValueError(
            "Editorial findings cannot be empty."
        )

    return findings


# ==================================================
# INITIAL LLM EXPLANATION REPORT
# ==================================================

def build_llm_explanation_report():

    return {
        "status": "DISABLED",
        "engine_version": LLM_ENGINE_VERSION,
        "provider": None,
        "model": None,
        "explanation_generated": False,
        "editorial_explanation": None,
        "editorial_decision_modified": False,
        "human_verification_required": True,
        "reason": (
            "LLM editorial explanation was not enabled."
        )
    }

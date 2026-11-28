"""Google Gemini Interactions API integration and user-safe error messages."""

import os
from dataclasses import dataclass

import httpx2
from google import genai
from google.genai import errors as genai_errors

from config import DEFAULT_MODEL
from validation import InputValidationError, validate_required_fields, validate_temperature


class GeminiServiceError(RuntimeError):
    """A safe, readable message suitable for showing in the UI."""


@dataclass(frozen=True)
class GenerationResult:
    text: str
    temperature_adjusted: bool


def _friendly_gemini_error(error: genai_errors.APIError) -> GeminiServiceError:
    try:
        status_code = int(error.code)
    except (TypeError, ValueError):
        status_code = 0

    message = str(getattr(error, "message", "")).lower()

    if status_code == 401 or (
        status_code == 400
        and "api key" in message
        and any(word in message for word in ("invalid", "not valid", "expired"))
    ):
        return GeminiServiceError(
            "The Gemini API key was rejected. Check GEMINI_API_KEY in your .env file."
        )
    if status_code == 403:
        return GeminiServiceError(
            "The Gemini API key does not have permission to use the Gemini API or selected model."
        )
    if status_code == 429:
        if any(word in message for word in ("quota", "billing", "resource exhausted")):
            return GeminiServiceError(
                "Gemini API quota is exhausted. Check your Google AI Studio usage and billing limits."
            )
        return GeminiServiceError(
            "Gemini is rate limiting requests. Wait a moment and try again."
        )
    if status_code == 404:
        return GeminiServiceError(
            "The configured Gemini model was not found or is unavailable to this API key."
        )
    if status_code == 400:
        return GeminiServiceError(
            "Gemini rejected the request. Check the selected model and try again."
        )
    if status_code >= 500:
        return GeminiServiceError(
            f"Gemini returned a server error (HTTP {status_code}). Please try again."
        )
    return GeminiServiceError("The Gemini request failed. Please try again.")


def generate_text(
    prompt: str,
    *,
    api_key: str | None = None,
    model: str | None = None,
    temperature: float = 0.7,
    client: object | None = None,
) -> GenerationResult:
    """Generate text with Gemini without exposing credentials or raw errors."""
    checked = validate_required_fields({"Prompt": prompt})
    checked_temperature = validate_temperature(temperature)
    configured_key = api_key if api_key is not None else os.getenv("GEMINI_API_KEY", "")
    if not configured_key.strip():
        raise GeminiServiceError(
            "Gemini API key is missing. Add GEMINI_API_KEY to your .env file, then restart the app."
        )

    selected_model = (model or DEFAULT_MODEL).strip()
    if not selected_model:
        raise InputValidationError("Model name is required.")
    if len(selected_model) > 100:
        raise InputValidationError("Model name must be 100 characters or fewer.")

    api_client = client or genai.Client(api_key=configured_key.strip())
    # Interactions requires a value above zero; use the nearest supported setting
    # for a 0.0 slider selection and report the adjustment in the UI.
    api_temperature = 0.01 if checked_temperature == 0.0 else checked_temperature
    try:
        interaction = api_client.interactions.create(
            model=selected_model,
            input=checked["Prompt"],
            generation_config={"temperature": api_temperature},
        )
    except genai_errors.APIError as error:
        raise _friendly_gemini_error(error) from error
    except httpx2.TimeoutException as error:
        raise GeminiServiceError("The Gemini request timed out. Please try again.") from error
    except httpx2.NetworkError as error:
        raise GeminiServiceError(
            "Could not connect to the Gemini API. Check your network and try again."
        ) from error
    except httpx2.HTTPError as error:
        raise GeminiServiceError(
            "A network error interrupted the Gemini request. Please try again."
        ) from error

    generated_text = getattr(interaction, "output_text", "")
    if not isinstance(generated_text, str) or not generated_text.strip():
        raise GeminiServiceError("Gemini returned an empty response. Please try again.")
    return GenerationResult(
        text=generated_text.strip(),
        temperature_adjusted=(checked_temperature == 0.0),
    )

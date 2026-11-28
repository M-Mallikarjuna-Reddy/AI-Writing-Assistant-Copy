"""Validation helpers shared by the interface, prompts, and API service."""

import math
from collections.abc import Mapping

from config import MAX_FIELD_LENGTH, MAX_TOTAL_INPUT_LENGTH, MAX_BLOG_WORD_COUNT, MIN_BLOG_WORD_COUNT


class InputValidationError(ValueError):
    """Raised when a user-provided value is missing or outside safe limits."""


def validate_required_fields(fields: Mapping[str, object]) -> dict[str, str]:
    """Return trimmed text fields after checking required values and size limits."""
    if not fields:
        raise InputValidationError("Please complete the required fields.")

    cleaned: dict[str, str] = {}
    total_length = 0
    for label, value in fields.items():
        if not isinstance(value, str) or not value.strip():
            raise InputValidationError(f"{label} is required.")
        text = value.strip()
        if len(text) > MAX_FIELD_LENGTH:
            raise InputValidationError(
                f"{label} must be {MAX_FIELD_LENGTH:,} characters or fewer."
            )
        cleaned[label] = text
        total_length += len(text)

    if total_length > MAX_TOTAL_INPUT_LENGTH:
        raise InputValidationError(
            f"Combined input must be {MAX_TOTAL_INPUT_LENGTH:,} characters or fewer."
        )
    return cleaned


def validate_temperature(value: object) -> float:
    """Validate the API temperature value and return it as a float."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InputValidationError("Temperature must be a number from 0.0 to 2.0.")
    temperature = float(value)
    if not math.isfinite(temperature) or not 0.0 <= temperature <= 2.0:
        raise InputValidationError("Temperature must be a number from 0.0 to 2.0.")
    return temperature


def validate_blog_word_count(value: object) -> int:
    """Validate the requested approximate blog length."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise InputValidationError("Approximate word count must be a whole number.")
    if not MIN_BLOG_WORD_COUNT <= value <= MAX_BLOG_WORD_COUNT:
        raise InputValidationError(
            f"Approximate word count must be between {MIN_BLOG_WORD_COUNT} and {MAX_BLOG_WORD_COUNT}."
        )
    return value

import math

import pytest

from validation import (
    InputValidationError,
    validate_required_fields,
    validate_temperature,
)


@pytest.mark.parametrize("value", [-0.01, 2.01, math.nan, math.inf, -math.inf, "warm", True])
def test_invalid_temperature_values_are_rejected(value):
    with pytest.raises(InputValidationError, match="Temperature"):
        validate_temperature(value)


@pytest.mark.parametrize("value", [0, 0.5, 1, 1.8, 2])
def test_valid_temperature_values_are_normalized(value):
    assert validate_temperature(value) == float(value)


def test_required_fields_are_trimmed_and_returned():
    assert validate_required_fields({"Topic": "  essays  "}) == {"Topic": "essays"}


@pytest.mark.parametrize("fields", [{"Topic": ""}, {"Topic": "  "}, {"Topic": None}, {}])
def test_empty_required_fields_are_rejected(fields):
    with pytest.raises(InputValidationError):
        validate_required_fields(fields)


def test_required_field_length_is_limited():
    with pytest.raises(InputValidationError, match="characters or fewer"):
        validate_required_fields({"Topic": "x" * 12_001})

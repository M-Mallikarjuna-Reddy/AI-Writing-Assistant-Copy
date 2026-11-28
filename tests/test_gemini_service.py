from types import SimpleNamespace
from unittest.mock import Mock

import httpx2
import pytest
from google.genai import errors as genai_errors

from services.gemini_service import GeminiServiceError, generate_text


def gemini_api_error(code, message):
    return genai_errors.APIError(code, {"error": {"message": message}})


def test_generate_text_uses_interactions_api_and_selected_temperature():
    create = Mock(return_value=SimpleNamespace(output_text=" Draft text "))
    client = SimpleNamespace(interactions=SimpleNamespace(create=create))

    result = generate_text(
        "Write a draft.",
        api_key="test-key",
        model="gemini-test",
        temperature=1.2,
        client=client,
    )

    assert result.text == "Draft text"
    assert result.temperature_adjusted is False
    create.assert_called_once_with(
        model="gemini-test",
        input="Write a draft.",
        generation_config={"temperature": 1.2},
    )


def test_zero_temperature_is_mapped_to_gemini_minimum_and_reported():
    create = Mock(return_value=SimpleNamespace(output_text="Draft text"))
    client = SimpleNamespace(interactions=SimpleNamespace(create=create))

    result = generate_text(
        "Write a draft.", api_key="test-key", temperature=0.0, client=client
    )

    assert result.temperature_adjusted is True
    assert create.call_args.kwargs["generation_config"] == {"temperature": 0.01}


def test_missing_api_key_fails_before_network_request(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = SimpleNamespace(interactions=SimpleNamespace(create=Mock()))

    with pytest.raises(GeminiServiceError, match="API key is missing"):
        generate_text("Write a draft.", api_key="", client=client)

    client.interactions.create.assert_not_called()


def test_invalid_temperature_does_not_call_api():
    create = Mock()
    client = SimpleNamespace(interactions=SimpleNamespace(create=create))

    with pytest.raises(ValueError, match="Temperature"):
        generate_text("Write a draft.", api_key="test-key", temperature=2.1, client=client)

    create.assert_not_called()


@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (gemini_api_error(401, "invalid API key"), "API key was rejected"),
        (gemini_api_error(400, "API key not valid"), "API key was rejected"),
        (gemini_api_error(403, "access denied"), "does not have permission"),
        (gemini_api_error(429, "Quota exceeded"), "quota is exhausted"),
        (gemini_api_error(429, "Too many requests"), "rate limiting"),
        (gemini_api_error(404, "model not found"), "model was not found"),
        (gemini_api_error(400, "invalid request"), "rejected the request"),
    ],
)
def test_gemini_api_errors_are_translated_to_safe_messages(error, expected):
    client = SimpleNamespace(interactions=SimpleNamespace(create=Mock(side_effect=error)))

    with pytest.raises(GeminiServiceError, match=expected) as raised:
        generate_text("Write a draft.", api_key="test-key", client=client)

    assert "test-key" not in str(raised.value)


def test_network_errors_are_translated_to_readable_messages():
    network_error = httpx2.ConnectError(
        "network failure", request=Mock(headers={})
    )
    client = SimpleNamespace(
        interactions=SimpleNamespace(create=Mock(side_effect=network_error))
    )

    with pytest.raises(GeminiServiceError, match="connect to the Gemini API"):
        generate_text("Write a draft.", api_key="test-key", client=client)

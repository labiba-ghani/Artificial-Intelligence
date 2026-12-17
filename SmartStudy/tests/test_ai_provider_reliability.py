"""Tests for shared AI provider reliability."""

from types import SimpleNamespace
from unittest.mock import patch

import httpx
import pytest

from groq import RateLimitError

from services.ai_provider import ask_ai


def make_response(content="Test academic answer."):

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=SimpleNamespace(
                    content=content
                )
            )
        ]
    )


def make_rate_limit_error(delay="1"):

    request = httpx.Request(
        "POST",
        "https://api.groq.com/openai/v1/chat/completions",
    )

    response = httpx.Response(
        status_code=429,
        request=request,
        headers={"Retry-After": delay},
    )

    return RateLimitError(
        "Rate limit reached.",
        response=response,
        body=None,
    )


def test_groq_success_without_retry():

    with patch(
        "services.ai_provider.os.getenv",
        return_value="test-key",
    ), patch(
        "services.ai_provider.Groq"
    ) as mock_client:

        operation = (
            mock_client.return_value
            .chat.completions.create
        )

        operation.return_value = make_response()

        result = ask_ai("Explain BFS.")

        assert result == "Test academic answer."
        operation.assert_called_once()

        mock_client.assert_called_once_with(
            api_key="test-key",
            timeout=60,
            max_retries=0,
        )


def test_groq_rate_limit_recovery():

    with patch(
        "services.ai_provider.os.getenv",
        return_value="test-key",
    ), patch(
        "services.ai_provider.Groq"
    ) as mock_client, patch(
        "agent.retry_handler.time.sleep"
    ) as mock_sleep:

        operation = (
            mock_client.return_value
            .chat.completions.create
        )

        operation.side_effect = [
            make_rate_limit_error(),
            make_response(),
        ]

        assert ask_ai("Explain BFS.") == (
            "Test academic answer."
        )

        assert operation.call_count == 2
        mock_sleep.assert_called_once_with(1.0)


def test_groq_retry_budget_exhausted():

    with patch(
        "services.ai_provider.os.getenv",
        return_value="test-key",
    ), patch(
        "services.ai_provider.Groq"
    ) as mock_client, patch(
        "agent.retry_handler.time.sleep"
    ) as mock_sleep:

        operation = (
            mock_client.return_value
            .chat.completions.create
        )

        operation.side_effect = make_rate_limit_error()

        with pytest.raises(RateLimitError):

            ask_ai("Explain BFS.")

        assert operation.call_count == 3
        assert mock_sleep.call_count == 2


def test_excessive_retry_delay_rejected():

    with patch(
        "services.ai_provider.os.getenv",
        return_value="test-key",
    ), patch(
        "services.ai_provider.Groq"
    ) as mock_client, patch(
        "agent.retry_handler.time.sleep"
    ) as mock_sleep:

        operation = (
            mock_client.return_value
            .chat.completions.create
        )

        operation.side_effect = make_rate_limit_error("120")

        with pytest.raises(RateLimitError):

            ask_ai("Explain BFS.")

        operation.assert_called_once()
        mock_sleep.assert_not_called()


def test_ollama_timeout_configuration():

    with patch(
        "services.ai_provider.Client"
    ) as mock_client:

        mock_client.return_value.chat.return_value = (
            SimpleNamespace(
                message=SimpleNamespace(
                    content="Local academic answer."
                )
            )
        )

        result = ask_ai(
            "Explain BFS.",
            provider="ollama",
        )

        assert result == "Local academic answer."

        mock_client.assert_called_once_with(timeout=120)
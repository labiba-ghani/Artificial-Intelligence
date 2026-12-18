"""Regression tests for provider failure recovery."""

from unittest.mock import patch

import httpx
import pytest

from agent.error_handler import (
    classify_provider_failure,
    handle_provider_exception,
)

from services.contextual_question_service import (
    ContextResolutionError,
    resolve_contextual_question,
)

from services.conversation_context_service import (
    ConversationTurn,
)

from services.assistant_service import answer_question


CONTEXT = (
    ConversationTurn(
        question="Explain BFS.",
        answer="BFS explores nodes level by level.",
    ),
)


@pytest.mark.parametrize(
    "exception, expected",
    [
        (TimeoutError("secret"), "timeout"),
        (httpx.ReadTimeout("secret"), "timeout"),
        (httpx.ConnectTimeout("secret"), "timeout"),
        (httpx.WriteTimeout("secret"), "timeout"),
        (httpx.PoolTimeout("secret"), "timeout"),
        (ConnectionError("secret"), "connection"),
        (httpx.ConnectError("secret"), "connection"),
        (RuntimeError("secret"), "unexpected"),
        (ValueError("secret"), "unexpected"),
    ],
)
def test_failure_classification(exception, expected):

    assert classify_provider_failure(exception) == expected


@pytest.mark.parametrize(
    "provider, alternative",
    [
        ("groq", "Ollama"),
        ("ollama", "Groq"),
    ],
)
def test_timeout_recovery_message(provider, alternative):

    result = handle_provider_exception(
        provider,
        TimeoutError("PRIVATE_API_INFORMATION"),
    )

    assert "too long" in result
    assert "try again" in result
    assert alternative in result
    assert "PRIVATE_API_INFORMATION" not in result


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_connection_recovery_message(provider):

    result = handle_provider_exception(
        provider,
        ConnectionError("PRIVATE_CONNECTION_DETAILS"),
    )

    assert "connection" in result.lower()
    assert "try again" in result
    assert "PRIVATE_CONNECTION_DETAILS" not in result


@patch("services.contextual_question_service.ask_ai")
def test_contextual_timeout_is_not_ambiguity(mock_ai):

    mock_ai.side_effect = TimeoutError("PRIVATE_DETAILS")

    with pytest.raises(ContextResolutionError) as error:

        resolve_contextual_question(
            "Compare it with DFS.",
            context=CONTEXT,
            provider="ollama",
        )

    message = str(error.value)

    assert "too long" in message
    assert "Ollama" in message
    assert "PRIVATE_DETAILS" not in message
    assert "specify the topic" not in message


@patch("services.contextual_question_service.ask_ai")
def test_invalid_contextual_response_remains_rejected(mock_ai):

    mock_ai.return_value = "Invalid JSON"

    with pytest.raises(ContextResolutionError) as error:

        resolve_contextual_question(
            "Compare it with DFS.",
            context=CONTEXT,
        )

    assert "specify the topic" in str(error.value)


@patch("services.contextual_question_service.ask_ai")
@patch("services.assistant_service.smartstudy_agent.run_agent_with_status")
def test_contextual_failure_stops_downstream_execution(
    mock_agent,
    mock_ai,
):

    mock_ai.side_effect = TimeoutError("PRIVATE_DETAILS")

    response = answer_question(
        question="Compare it with DFS.",
        context=CONTEXT,
        provider="ollama",
    )

    assert response.status == "failed"
    assert not response.can_save_history
    assert "too long" in response.answer

    mock_agent.assert_not_called()


@patch("services.contextual_question_service.ask_ai")
def test_contextual_recovery_after_timeout(mock_ai):

    mock_ai.side_effect = [
        TimeoutError("Temporary failure"),
        '{"question": "Compare BFS with DFS."}',
    ]

    with pytest.raises(ContextResolutionError):

        resolve_contextual_question(
            "Compare it with DFS.",
            context=CONTEXT,
        )

    result = resolve_contextual_question(
        "Compare it with DFS.",
        context=CONTEXT,
    )

    assert result == "Compare BFS with DFS."
    assert mock_ai.call_count == 2
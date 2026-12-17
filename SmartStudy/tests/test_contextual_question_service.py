"""Tests for contextual academic question resolution."""

import json

from unittest.mock import patch

import pytest

from services.conversation_context_service import (
    ConversationTurn,
)

from services.contextual_question_service import (
    resolve_contextual_question,
    ContextResolutionError,
)


CONTEXT = (
    ConversationTurn(
        question="Explain BFS.",
        answer="BFS explores nodes level by level.",
    ),
)


@patch("services.contextual_question_service.ask_ai")
def test_independent_question_bypasses_ai(mock_ai):

    result = resolve_contextual_question(
        "What is a primary key?",
        context=CONTEXT,
    )

    assert result == "What is a primary key?"
    mock_ai.assert_not_called()


@patch("services.contextual_question_service.ask_ai")
def test_example_resolution(mock_ai):

    mock_ai.return_value = json.dumps({
        "question": "Give me an example of BFS."
    })

    result = resolve_contextual_question(
        "Give me an example.",
        context=CONTEXT,
    )

    assert result == "Give me an example of BFS."
    mock_ai.assert_not_called()


@patch("services.contextual_question_service.ask_ai")
def test_comparison_resolution(mock_ai):

    mock_ai.return_value = json.dumps({
        "question": "Compare BFS with DFS."
    })

    result = resolve_contextual_question(
        "Compare it with DFS.",
        context=CONTEXT,
    )

    assert result == "Compare BFS with DFS."


@patch("services.contextual_question_service.ask_ai")
def test_selected_provider_preserved(mock_ai):

    mock_ai.return_value = json.dumps({
        "question": "Explain BFS in simple terms."
    })

    resolve_contextual_question(
        "Explain it simply.",
        context=CONTEXT,
        provider="ollama",
    )

    assert mock_ai.call_args.kwargs["provider"] == "ollama"


@patch("services.contextual_question_service.ask_ai")
def test_missing_context_requires_clarification(mock_ai):

    with pytest.raises(ContextResolutionError):

        resolve_contextual_question(
            "Give me an example."
        )

    mock_ai.assert_not_called()


@pytest.mark.parametrize(
    "response",
    [
        "",
        None,
        "Not valid JSON",
        "UNRESOLVED_CONTEXT",
        "[]",
        "{}",
        '{"question": ""}',
        '{"question": null}',
        '{"question": "Explain it."}',
        '{"question": "UNRESOLVED_CONTEXT"}',
        json.dumps({"question": "x" * 2000}),
    ],
)
@patch("services.contextual_question_service.ask_ai")
def test_invalid_resolution_rejected(
    mock_ai,
    response,
):

    mock_ai.return_value = response

    with pytest.raises(ContextResolutionError):

        resolve_contextual_question(
            "Explain it.",
            context=CONTEXT,
        )


@patch("services.contextual_question_service.ask_ai")
def test_provider_failure_handled(mock_ai):

    mock_ai.side_effect = TimeoutError(
        "Provider unavailable"
    )

    with pytest.raises(ContextResolutionError):

        resolve_contextual_question(
            "Explain it.",
            context=CONTEXT,
        )


@patch("services.contextual_question_service.ask_ai")
def test_context_included_in_prompt(mock_ai):

    mock_ai.return_value = json.dumps({
        "question": "Explain BFS more simply."
    })

    resolve_contextual_question(
        "Explain it.",
        context=CONTEXT,
    )

    prompt = mock_ai.call_args.args[0]

    assert "Explain BFS." in prompt
    assert "BFS explores nodes level by level." in prompt
    assert "Explain it." in prompt
    assert "reference data" in prompt


@pytest.mark.parametrize(
    "question",
    ["", "   ", None, 123],
)
def test_invalid_question_rejected(question):

    with pytest.raises(ValueError):
        resolve_contextual_question(question)


@patch("services.contextual_question_service.ask_ai")
def test_advantages_after_topic_change(mock_ai):

    context = (
        ConversationTurn(
            question="Explain constraint satisfaction problems.",
            answer="CSP consists of variables, domains and constraints.",
        ),
        ConversationTurn(
            question="What is a primary key?",
            answer="A primary key uniquely identifies a row.",
        ),
    )

    result = resolve_contextual_question(
        "Give me its advantages.",
        context=context,
    )

    assert result == (
        "Explain the advantages of a primary key."
    )

    mock_ai.assert_not_called()


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "Give me its applications.",
            "Explain the applications of BFS.",
        ),
        (
            "Explain its limitations.",
            "Explain the limitations of BFS.",
        ),
        (
            "Give me another example.",
            "Give me another example of BFS.",
        ),
        (
            "Give me an example.",
            "Give me an example of BFS.",
        ),
    ],
)
@patch("services.contextual_question_service.ask_ai")
def test_deterministic_followup_resolution(
    mock_ai,
    question,
    expected,
):

    result = resolve_contextual_question(
        question,
        context=CONTEXT,
    )

    assert result == expected

    mock_ai.assert_not_called()


@patch("services.contextual_question_service.ask_ai")
def test_personalized_context_not_used_as_academic_topic(
    mock_ai,
):

    context = (
        ConversationTurn(
            question="What is my overall accuracy?",
            answer="Your overall accuracy is 65 percent.",
        ),
    )

    mock_ai.return_value = "UNRESOLVED_CONTEXT"

    with pytest.raises(ContextResolutionError):

        resolve_contextual_question(
            "Give me its advantages.",
            context=context,
        )

    mock_ai.assert_called_once()
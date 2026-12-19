"""Tests for provider-specific structured quiz generation."""

import json

from unittest.mock import patch

import pytest

from services.ai_provider import ask_ai
from services.quiz_schema import (
    QUIZ_RESPONSE_SCHEMA,
    QUIZ_GENERATION_SCHEMA,
)
from services.quiz_service import generate_quiz


VALID_QUIZ = {
    "question": "What is the purpose of a primary key?",
    "options": [
        "Uniquely identify each row.",
        "Allow duplicate identifiers.",
        "Sort every database table.",
        "Remove all foreign keys.",
    ],
    "correct_answer": 0,
    "explanation": (
        "A primary key uniquely identifies each row."
    ),
}

CONTEXT = (
    "A primary key uniquely identifies each row "
    "in a database table. Its values cannot be NULL."
)


def test_quiz_schema_requires_all_fields():

    assert set(QUIZ_RESPONSE_SCHEMA["required"]) == {
        "question",
        "options",
        "correct_answer",
        "explanation",
    }


def test_quiz_schema_requires_four_options():

    options = QUIZ_RESPONSE_SCHEMA["properties"]["options"]

    assert options["minItems"] == 4
    assert options["maxItems"] == 4


def test_quiz_schema_limits_answer_index():

    answer = QUIZ_RESPONSE_SCHEMA["properties"][
        "correct_answer"
    ]

    assert answer["type"] == "integer"
    assert answer["minimum"] == 0
    assert answer["maximum"] == 3


def test_quiz_schema_supports_insufficient_evidence():

    error_schema = QUIZ_GENERATION_SCHEMA["anyOf"][1]

    assert error_schema["required"] == ["error"]

    assert error_schema["properties"]["error"]["enum"] == [
        "insufficient_topic_evidence"
    ]


def test_ollama_provider_receives_schema():

    with patch("services.ai_provider.Client") as client:

        chat = client.return_value.chat

        chat.return_value.message.content = json.dumps(
            VALID_QUIZ
        )

        result = ask_ai(
            "Generate a quiz.",
            provider="ollama",
            response_schema=QUIZ_GENERATION_SCHEMA,
        )

        assert json.loads(result) == VALID_QUIZ

        kwargs = chat.call_args.kwargs

        assert kwargs["format"] == QUIZ_GENERATION_SCHEMA
        assert kwargs["options"]["temperature"] == 0.2


def test_ordinary_ollama_request_remains_unstructured():

    with patch("services.ai_provider.Client") as client:

        chat = client.return_value.chat
        chat.return_value.message.content = "Academic answer"

        result = ask_ai(
            "Explain primary keys.",
            provider="ollama",
        )

        assert result == "Academic answer"

        kwargs = chat.call_args.kwargs

        assert "format" not in kwargs
        assert "options" not in kwargs


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_quiz_generation_provider_routing(provider):

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(VALID_QUIZ),
    ) as mock_ai:

        quiz = generate_quiz(
            context=CONTEXT,
            topic="primary key",
            provider=provider,
            difficulty="easy",
        )

        assert quiz == VALID_QUIZ

        kwargs = mock_ai.call_args.kwargs

        assert kwargs["provider"] == provider

        if provider == "ollama":

            assert (
                kwargs["response_schema"]
                == QUIZ_GENERATION_SCHEMA
            )

        else:

            assert "response_schema" not in kwargs


def test_structured_output_still_requires_validation():

    invalid_quiz = {
        **VALID_QUIZ,
        "correct_answer": 7,
    }

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(invalid_quiz),
    ) as mock_ai:

        with pytest.raises(
            ValueError,
            match="after two attempts",
        ):

            generate_quiz(
                context=CONTEXT,
                topic="primary key",
                provider="ollama",
            )

        assert mock_ai.call_count == 2


def test_structured_output_preserves_evidence_rejection():

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps({
            "error": "insufficient_topic_evidence",
        }),
    ):

        with pytest.raises(ValueError):

            generate_quiz(
                context=CONTEXT,
                topic="quantum teleportation",
                provider="ollama",
            )


def test_structured_output_rejects_embedded_options():

    invalid_quiz = {
        **VALID_QUIZ,
        "question": (
            "What is the purpose of a primary key?\n"
            "A) Uniquely identify each row.\n"
            "B) Allow duplicate identifiers."
        ),
    }

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(invalid_quiz),
    ):

        with pytest.raises(
            ValueError,
            match="after two attempts",
        ):

            generate_quiz(
                context=CONTEXT,
                topic="primary key",
                provider="ollama",
            )
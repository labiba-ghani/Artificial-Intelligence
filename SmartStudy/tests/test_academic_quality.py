"""Regression tests for Phase 14 academic quality improvements."""

import json
from unittest.mock import patch

import pytest

from agent.system_prompt import SYSTEM_MESSAGE

from services.quiz_service import (
    generate_quiz,
    generate_quiz_from_pdf,
    validate_quiz_response,
)


def make_quiz():
    return {
        "question": "What evaluation function does A* Search use?",
        "options": [
            "g(n) + h(n)",
            "g(n)",
            "h(n)",
            "g(n) - h(n)",
        ],
        "correct_answer": 0,
        "explanation": "A* combines path cost and heuristic cost.",
    }


def test_academic_accuracy_rules_exist():
    prompt = SYSTEM_MESSAGE["content"]

    assert "ACADEMIC ACCURACY RULES:" in prompt
    assert "Correct false premises" in prompt
    assert "State assumptions and conditions" in prompt


def test_intent_rules_exist():
    prompt = SYSTEM_MESSAGE["content"]

    assert "USER INTENT AND TOPIC RELEVANCE:" in prompt
    assert "Do not substitute a related concept" in prompt


def test_existing_agent_rules_preserved():
    prompt = SYSTEM_MESSAGE["content"]

    assert "TOOL SELECTION RULES:" in prompt
    assert "DATA ACCURACY RULES:" in prompt
    assert "STUDY PLANNING RULES:" in prompt
    assert "INCOMPLETE WORKFLOW RULES:" in prompt


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_requested_topic_in_generation_prompt(provider):
    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(make_quiz()),
    ) as mock_ai:

        quiz = generate_quiz(
            context="Lecture covering A* Search and DFS.",
            provider=provider,
            topic="A* Search",
        )

    prompt = mock_ai.call_args.args[0]

    assert "REQUESTED TOPIC:" in prompt
    assert '"A* Search"' in prompt
    assert "Do not substitute a different algorithm" in prompt
    assert quiz["correct_answer"] == 0


def test_pdf_quiz_preserves_requested_topic():
    chunks = [
        {
            "page_number": 1,
            "text": "A* Search uses f(n) = g(n) + h(n).",
        }
    ]

    with patch(
        "services.quiz_service.DocumentRetriever"
    ) as mock_retriever:

        mock_retriever.return_value.search.return_value = [
            {
                **chunk,
                "chunk_id": index,
                "score": 0.85,
                "ranking_score": 0.90,
                "keyword_coverage": 1.0,
            }
            for index, chunk in enumerate(chunks)
        ]

        with patch(
            "services.quiz_service.generate_quiz",
            return_value=make_quiz(),
        ) as mock_generate:

            generate_quiz_from_pdf(
                chunks=chunks,
                topic="A* Search",
                provider="groq",
                difficulty="hard",
            )

    assert mock_generate.call_args.kwargs["topic"] == "A* Search"
    assert mock_generate.call_args.kwargs["difficulty"] == "hard"


@pytest.mark.parametrize(
    "duplicate",
    [
        "g(n) + h(n)",
        "G(N) + H(N)",
        "  g(n)   +   h(n)  ",
    ],
)
def test_duplicate_options_rejected(duplicate):
    quiz = make_quiz()
    quiz["options"][1] = duplicate

    with pytest.raises(ValueError, match="distinct"):
        validate_quiz_response(json.dumps(quiz))


def test_duplicate_options_trigger_retry():
    invalid = make_quiz()
    invalid["options"][1] = invalid["options"][0]

    with patch(
        "services.quiz_service.ask_ai",
        side_effect=[
            json.dumps(invalid),
            json.dumps(make_quiz()),
        ],
    ) as mock_ai:

        quiz = generate_quiz(
            context="A* uses f(n) = g(n) + h(n).",
            topic="A* Search",
        )

    assert mock_ai.call_count == 2
    assert len(set(quiz["options"])) == 4


def test_insufficient_topic_evidence_rejected():
    with patch(
        "services.quiz_service.ask_ai",
        return_value='{"error": "insufficient_topic_evidence"}',
    ) as mock_ai:

        with pytest.raises(ValueError, match="after two attempts"):
            generate_quiz(
                context="Lecture covering DFS only.",
                topic="A* Search",
            )

    assert mock_ai.call_count == 2


def test_legacy_quiz_generation_supported():
    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(make_quiz()),
    ):
        quiz = generate_quiz(
            context="A* Search lecture content."
        )

    assert quiz["correct_answer"] == 0


@pytest.mark.parametrize("topic", ["", "   ", 123])
def test_invalid_explicit_topic_rejected(topic):
    with patch("services.quiz_service.ask_ai") as mock_ai:

        with pytest.raises(ValueError):
            generate_quiz(
                context="Lecture content.",
                topic=topic,
            )

    mock_ai.assert_not_called()


@pytest.mark.parametrize("context", ["", "   ", None])
def test_invalid_context_rejected(context):
    with patch("services.quiz_service.ask_ai") as mock_ai:

        with pytest.raises(ValueError):
            generate_quiz(context=context)

    mock_ai.assert_not_called()

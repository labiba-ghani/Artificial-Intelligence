"""Tests for bounded session-aware quiz regeneration."""

import json
from unittest.mock import patch

import pytest

from services.quiz_service import generate_quiz
from services.adaptive_quiz_service import (
    generate_adaptive_quiz_from_pdf,
)


CONTEXT = (
    "BFS uses a FIFO queue. It explores nodes level by level "
    "and finds shortest paths in unweighted graphs."
)

PREVIOUS = "Which data structure is used by BFS?"


def make_quiz(question, options, explanation):

    return {
        "question": question,
        "options": options,
        "correct_answer": 0,
        "explanation": explanation,
    }


def repeated_quiz():

    return make_quiz(
        "Which data structure is used by the BFS?",
        ["Queue", "Stack", "Heap", "Priority queue"],
        "BFS uses a FIFO queue.",
    )


def distinct_quiz():

    return make_quiz(
        "How does BFS explore graph nodes?",
        [
            "Level by level",
            "Deepest branch first",
            "Randomly",
            "By highest node value",
        ],
        "BFS explores nodes level by level.",
    )


def test_previous_questions_in_prompt():

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(distinct_quiz()),
    ) as mock_ai:

        result = generate_quiz(
            context=CONTEXT,
            topic="BFS",
            previous_questions=[PREVIOUS],
        )

    prompt = mock_ai.call_args.args[0]

    assert "PREVIOUS QUESTIONS:" in prompt
    assert PREVIOUS in prompt
    assert result == distinct_quiz()


def test_duplicate_triggers_regeneration():

    with patch(
        "services.quiz_service.ask_ai",
        side_effect=[
            json.dumps(repeated_quiz()),
            json.dumps(distinct_quiz()),
        ],
    ) as mock_ai:

        result = generate_quiz(
            context=CONTEXT,
            topic="BFS",
            previous_questions=[PREVIOUS],
        )

    assert mock_ai.call_count == 2
    assert result == distinct_quiz()

    retry_prompt = mock_ai.call_args_list[1].args[0]

    assert "REGENERATION REQUIREMENTS:" in retry_prompt
    assert "repeats a previous practice question" in retry_prompt


def test_persistent_duplicates_rejected():

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(repeated_quiz()),
    ) as mock_ai:

        with pytest.raises(
            ValueError,
            match="after two attempts",
        ):
            generate_quiz(
                context=CONTEXT,
                topic="BFS",
                previous_questions=[PREVIOUS],
            )

    assert mock_ai.call_count == 2


def test_first_valid_question_accepted():

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(distinct_quiz()),
    ) as mock_ai:

        generate_quiz(
            context=CONTEXT,
            topic="BFS",
            previous_questions=[PREVIOUS],
        )

    mock_ai.assert_called_once()


def test_previous_questions_not_modified():

    previous = [PREVIOUS]

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(distinct_quiz()),
    ):

        generate_quiz(
            context=CONTEXT,
            topic="BFS",
            previous_questions=previous,
        )

    assert previous == [PREVIOUS]


def test_adaptive_generation_forwards_history():

    with patch(
        "services.adaptive_quiz_service.get_topic_quiz_difficulty",
        return_value="medium",
    ), patch(
        "services.adaptive_quiz_service.generate_quiz_from_pdf",
        return_value=distinct_quiz(),
    ) as mock_generate:

        generate_adaptive_quiz_from_pdf(
            chunks=[],
            topic="BFS",
            previous_questions=[PREVIOUS],
        )

    assert mock_generate.call_args.kwargs[
        "previous_questions"
    ] == [PREVIOUS]

    assert mock_generate.call_args.kwargs[
        "difficulty"
    ] == "medium"


def test_wrong_topic_regenerated():

    invalid = make_quiz(
        "Which data structure is used by DFS?",
        ["Stack", "Queue", "Heap", "Array"],
        "DFS uses a stack.",
    )

    with patch(
        "services.quiz_service.ask_ai",
        side_effect=[
            json.dumps(invalid),
            json.dumps(distinct_quiz()),
        ],
    ) as mock_ai:

        result = generate_quiz(
            context=CONTEXT,
            topic="BFS",
        )

    assert mock_ai.call_count == 2
    assert result == distinct_quiz()

    assert "requested topic" in (
        mock_ai.call_args_list[1].args[0]
    )
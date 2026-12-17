"""Regression tests for failures discovered in live evaluation."""

import json
from unittest.mock import patch

from services.quiz_service import generate_quiz_from_pdf


def test_astar_abbreviated_source_retrieval():

    chunks = [
        {
            "chunk_id": 0,
            "page_number": 1,
            "text": (
                "A* evaluates nodes using f(n) = g(n) + h(n). "
                "It prioritizes the node with the lowest f(n). "
                "For node A, g(A)=4 and h(A)=6. "
                "For node B, g(B)=7 and h(B)=2. "
                "Node A has f(A)=10 and node B has f(B)=9. "
                "Therefore, node B has the lower evaluation cost."
            ),
        }
    ]

    expected_quiz = {
        "question": (
            "Which node should A* expand first "
            "when choosing between nodes A and B?"
        ),
        "options": [
            "Node A",
            "Node B",
            "Both simultaneously",
            "Neither node",
        ],
        "correct_answer": 1,
        "explanation": (
            "Node B has f(B)=9, which is lower "
            "than node A's f(A)=10."
        ),
    }

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(expected_quiz),
    ) as mock_ai:

        result = generate_quiz_from_pdf(
            chunks=chunks,
            topic="A* Search",
            difficulty="hard",
        )

    assert result == expected_quiz
    mock_ai.assert_called_once()


def test_primary_keys_singular_question_accepted():

    chunks = [
        {
            "chunk_id": 0,
            "page_number": 1,
            "text": (
                "A primary key uniquely identifies each row. "
                "Primary key values must be unique "
                "and cannot be NULL."
            ),
        }
    ]

    quiz = {
        "question": "What is the purpose of a primary key?",
        "options": [
            "Uniquely identify each row",
            "Duplicate records",
            "Sort all tables",
            "Remove all constraints",
        ],
        "correct_answer": 0,
        "explanation": (
            "A primary key uniquely identifies each row."
        ),
    }

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(quiz),
    ) as mock_ai:

        result = generate_quiz_from_pdf(
            chunks=chunks,
            topic="Primary Keys",
        )

    assert result == quiz
    mock_ai.assert_called_once()
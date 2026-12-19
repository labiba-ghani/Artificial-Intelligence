"""Regression tests for academic quiz safeguards."""

import pytest

from services.quiz_semantic_service import (
    validate_quiz_semantics,
)


def make_quiz(question, correct_option):

    return {
        "question": question,
        "options": [
            correct_option,
            "It must always be unique.",
            "It must always be a primary key.",
            "It cannot reference another table.",
        ],
        "correct_answer": 0,
        "explanation": correct_option,
    }


@pytest.mark.parametrize(
    "correct_option",
    [
        "Its values must be non-null and match referenced values.",
        "Its values must be non‑null and match referenced values.",
        "Its values must be non–null and match referenced values.",
        "It cannot contain NULL values.",
        "It must not contain NULL values.",
        "NULL values are prohibited.",
        "NULL values are never allowed.",
    ],
)
def test_reject_unconditional_foreign_key_nullability(
    correct_option,
):

    quiz = make_quiz(
        "What condition must a foreign key satisfy?",
        correct_option,
    )

    with pytest.raises(ValueError, match="non-nullability"):
        validate_quiz_semantics(quiz)


@pytest.mark.parametrize(
    "correct_option",
    [
        "Non-null values must match referenced values.",
        "NULL values are allowed unless otherwise constrained.",
        "It may contain NULL values.",
        "It cannot contain NULL if declared NOT NULL.",
        "It must be non-null when constrained by NOT NULL.",
    ],
)
def test_accept_qualified_foreign_key_conditions(
    correct_option,
):

    quiz = make_quiz(
        "What condition applies to foreign key values?",
        correct_option,
    )

    validate_quiz_semantics(quiz)


def test_accept_explicit_not_null_constraint():

    quiz = make_quiz(
        "A foreign key has a NOT NULL constraint. "
        "What condition must its values satisfy?",
        "Its values must be non-null.",
    )

    validate_quiz_semantics(quiz)


def test_primary_key_nullability_not_rejected():

    quiz = make_quiz(
        "What nullability restriction applies to a primary key?",
        "It cannot contain NULL values.",
    )

    validate_quiz_semantics(quiz)


@pytest.mark.parametrize(
    "option",
    [
        "All of the above",
        "None of the above",
        "ALL OF THE ABOVE.",
        "None of above",
        "All of above",
    ],
)
def test_reject_all_or_none_options(option):

    quiz = {
        "question": "What does BFS use to store frontier nodes?",
        "options": [
            "FIFO queue",
            "Stack",
            "Binary tree",
            option,
        ],
        "correct_answer": 0,
        "explanation": "BFS uses a FIFO queue.",
    }

    with pytest.raises(ValueError, match="all-or-none"):
        validate_quiz_semantics(quiz)


def test_accept_independent_options():

    quiz = {
        "question": "What does BFS use to store frontier nodes?",
        "options": [
            "FIFO queue",
            "Stack",
            "Binary tree",
            "Hash table",
        ],
        "correct_answer": 0,
        "explanation": "BFS uses a FIFO queue.",
    }

    validate_quiz_semantics(quiz)
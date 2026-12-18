"""Regression tests for semantic quiz safeguards."""

import json

import pytest

from unittest.mock import patch

from services.quiz_semantic_service import (
    canonicalize_formula,
    have_equivalent_formulas,
    extract_data_structure,
    is_broad_truth_question,
    validate_quiz_semantics,
)

from services.quiz_service import generate_quiz


@pytest.mark.parametrize(
    "first, second",
    [
        ("f(n) = g(n) + h(n)", "f(n) = h(n) + g(n)"),
        ("x = a + b", "x = b + a"),
        ("x = a + b + c", "x = c + a + b"),
        ("x = a + a + b", "x = b + a + a"),
        ("x = 4 + 6", "x = 6 + 4"),
    ],
)
def test_equivalent_addition(first, second):

    assert have_equivalent_formulas(first, second)


@pytest.mark.parametrize(
    "first, second",
    [
        ("f(n) = g(n) + h(n)", "f(n) = g(n) - h(n)"),
        ("x = a + b", "x = a + c"),
        ("x = a + a", "x = a + b"),
        ("x = a + b", "y = a + b"),
        ("x = a - b", "x = b - a"),
        ("x = a / b", "x = b / a"),
        ("x = a + b", "x = a + b + b"),
    ],
)
def test_distinct_formulas(first, second):

    assert not have_equivalent_formulas(first, second)


def test_arbitrary_expression_not_evaluated():

    assert canonicalize_formula(
        "__import__('os').system('echo unsafe')"
    ) is None


@pytest.mark.parametrize(
    "option, expected",
    [
        ("A stack to explore nodes", "stack"),
        ("A queue", "queue"),
        ("A FIFO queue", "queue"),
        ("A LIFO stack", "stack"),
        ("A priority queue", "priority queue"),
        ("A binary tree", "binary tree"),
        ("A heap", "heap"),
        ("None", None),
    ],
)
def test_data_structure_recognition(option, expected):

    assert extract_data_structure(option) == expected


@pytest.mark.parametrize(
    "question",
    [
        "Which of the following statements is true about BFS?",
        "Which statement about DFS is correct?",
        "Which of the following is correct about A*?",
    ],
)
def test_broad_truth_questions(question):

    assert is_broad_truth_question(question)


@pytest.mark.parametrize(
    "question",
    [
        "Which data structure is used by BFS?",
        "What is the evaluation function of A* Search?",
        "Which node has the lowest evaluation cost?",
        "What is a primary key?",
    ],
)
def test_specific_questions(question):

    assert not is_broad_truth_question(question)


@pytest.fixture
def valid_quiz():

    return {
        "question": (
            "Which evaluation function is used by A* Search?"
        ),
        "options": [
            "f(n) = g(n) + h(n)",
            "f(n) = g(n) - h(n)",
            "f(n) = g(n)",
            "f(n) = h(n)",
        ],
        "correct_answer": 0,
        "explanation": (
            "A* combines path cost and estimated goal cost."
        ),
    }


def test_valid_quiz_accepted(valid_quiz):

    validate_quiz_semantics(valid_quiz)


def test_live_astar_failure_rejected(valid_quiz):

    valid_quiz["options"] = [
        "f(n) = g(n) + h(n)",
        "f(n) = g(n) - h(n)",
        "f(n) = h(n) + g(n)",
        "f(n) = h(n) - g(n)",
    ]

    with pytest.raises(ValueError, match="equivalent"):
        validate_quiz_semantics(valid_quiz)


def test_live_bfs_failure_rejected():

    quiz = {
        "question": (
            "Which of the following statements is true "
            "about Breadth-First Search (BFS)?"
        ),
        "options": [
            "BFS uses a queue to explore nodes level by level.",
            "BFS finds shortest paths in weighted graphs.",
            "BFS finds shortest paths in unweighted graphs.",
            "BFS uses recursion.",
        ],
        "correct_answer": 0,
        "explanation": "BFS uses a queue.",
    }

    with pytest.raises(ValueError, match="broad"):
        validate_quiz_semantics(quiz)


def test_live_dfs_failure_rejected():

    quiz = {
        "question": (
            "When implementing Depth-First Search (DFS), "
            "which data structure is typically used?"
        ),
        "options": [
            "A stack to explore nodes in reverse order",
            "A queue",
            "A priority queue",
            "A stack to explore nodes in depth-first order",
        ],
        "correct_answer": 3,
        "explanation": "DFS uses a stack.",
    }

    with pytest.raises(ValueError, match="ambiguous"):
        validate_quiz_semantics(quiz)


def test_distinct_data_structures_accepted():

    quiz = {
        "question": "Which data structure is used by BFS?",
        "options": [
            "A queue",
            "A stack",
            "A priority queue",
            "A hash table",
        ],
        "correct_answer": 0,
        "explanation": "BFS uses a FIFO queue.",
    }

    validate_quiz_semantics(quiz)


def test_semantic_failure_triggers_regeneration(valid_quiz):

    invalid_quiz = {
        **valid_quiz,
        "options": [
            "f(n) = g(n) + h(n)",
            "f(n) = h(n) + g(n)",
            "f(n) = g(n)",
            "f(n) = h(n)",
        ],
    }

    with patch(
        "services.quiz_service.ask_ai",
        side_effect=[
            json.dumps(invalid_quiz),
            json.dumps(valid_quiz),
        ],
    ) as provider:

        result = generate_quiz(
            context="A* uses f(n) = g(n) + h(n).",
            topic="A* Search",
        )

        assert result == valid_quiz
        assert provider.call_count == 2

        retry_prompt = provider.call_args_list[1].args[0]

        assert "equivalent" in retry_prompt


def test_persistent_semantic_failure_rejected(valid_quiz):

    valid_quiz["options"][1] = "f(n) = h(n) + g(n)"

    with patch(
        "services.quiz_service.ask_ai",
        return_value=json.dumps(valid_quiz),
    ) as provider:

        with pytest.raises(
            ValueError,
            match="after two attempts",
        ):
            generate_quiz(
                context="A* uses f(n) = g(n) + h(n).",
                topic="A* Search",
            )

        assert provider.call_count == 2

@pytest.mark.parametrize(
    "question",
    [
        (
            "Which of the following statements correctly "
            "describes Breadth-First Search (BFS)?"
        ),
        (
            "Which of the following accurately "
            "describes DFS?"
        ),
    ],
)
def test_extended_broad_question_detection(question):

    assert is_broad_truth_question(question)


def test_embedded_answer_options_rejected(valid_quiz):

    valid_quiz["question"] = (
        "Which formula is used by A* Search?\n"
        "a) f(n) = g(n) + h(n)\n"
        "b) f(n) = g(n) - h(n)\n"
        "c) f(n) = g(n)\n"
        "d) f(n) = h(n)"
    )

    with pytest.raises(
        ValueError,
        match="embedded answer options",
    ):
        validate_quiz_semantics(valid_quiz)
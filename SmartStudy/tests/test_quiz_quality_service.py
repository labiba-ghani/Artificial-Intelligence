"""Tests for deterministic quiz quality safeguards."""

import pytest

from services.quiz_quality_service import (
    contains_requested_topic,
    validate_quiz_quality,
    are_similar_questions,
)


@pytest.fixture
def quiz():

    return {
        "question": "Which evaluation function is used by A* Search?",
        "options": [
            "f(n) = g(n) + h(n)",
            "f(n) = g(n)",
            "f(n) = h(n)",
            "f(n) = g(n) - h(n)",
        ],
        "correct_answer": 0,
        "explanation": (
            "A* combines the path cost and estimated goal cost."
        ),
    }


@pytest.mark.parametrize(
    "text, topic",
    [
        ("A* Search uses a heuristic.", "A Star Search"),
        ("A-Star Search uses a heuristic.", "A* Search"),
        ("BFS uses a queue.", "Breadth First Search"),
        ("Depth First Search uses a stack.", "DFS"),
        ("CSP has variables and domains.",
         "Constraint Satisfaction Problem"),
    ],
)
def test_academic_topic_aliases(text, topic):

    assert contains_requested_topic(text, topic)


def test_unrelated_algorithm():

    assert not contains_requested_topic(
        "DFS explores a branch before backtracking.",
        "A* Search",
    )


def test_valid_quiz(quiz):

    validate_quiz_quality(quiz, "A* Search")


def test_wrong_topic_rejected(quiz):

    quiz["question"] = "Which algorithm uses a stack?"
    quiz["options"] = ["DFS", "BFS", "A*", "UCS"]

    with pytest.raises(ValueError, match="requested topic"):
        validate_quiz_quality(quiz, "A* Search")


def test_equivalent_options_rejected(quiz):

    quiz["options"] = [
        "Queue",
        "queue.",
        "Stack",
        "Tree",
    ]

    with pytest.raises(ValueError, match="equivalent"):
        validate_quiz_quality(quiz)


def test_vague_question_rejected(quiz):

    quiz["question"] = "Which one?"

    with pytest.raises(ValueError, match="vague"):
        validate_quiz_quality(quiz)


def test_contradictory_explanation(quiz):

    quiz["explanation"] = "The correct answer is option B."

    with pytest.raises(ValueError, match="contradicts"):
        validate_quiz_quality(quiz)


def test_consistent_explanation(quiz):

    quiz["explanation"] = "The correct answer is option A."

    validate_quiz_quality(quiz)


def test_exact_duplicate():

    assert are_similar_questions(
        "What is BFS?",
        "WHAT IS BFS?",
    )


def test_punctuation_duplicate():

    assert are_similar_questions(
        "What is a primary key?",
        "What is a primary key!",
    )


def test_close_rephrasing():

    assert are_similar_questions(
        "Which data structure is used by BFS?",
        "Which data structure is used by the BFS?",
    )


def test_different_algorithms():

    assert not are_similar_questions(
        "What is BFS?",
        "What is DFS?",
    )


def test_different_numbers():

    assert not are_similar_questions(
        "Calculate the value when g(n) is 5.",
        "Calculate the value when g(n) is 8.",
    )


def test_different_operators():

    assert not are_similar_questions(
        "Calculate the result of 5 + 3.",
        "Calculate the result of 5 - 3.",
    )


def test_negative_question_distinction():

    assert not are_similar_questions(
        "Which statement about BFS is correct?",
        "Which statement about BFS is not correct?",
    )


def test_empty_questions():

    assert not are_similar_questions("", "")

@pytest.mark.parametrize(
    "first, second",
    [
        (
            "What is BFS?",
            "What is DFS?",
        ),
        (
            "Which data structure is used by BFS?",
            "Which data structure is used by DFS?",
        ),
        (
            "What is the purpose of BFS?",
            "What is the purpose of A* Search?",
        ),
        (
            "What is the role of SVM?",
            "What is the role of KNN?",
        ),
    ],
)
def test_distinct_academic_concepts(first, second):

    assert not are_similar_questions(first, second)


def test_astar_alias_duplicate():

    assert are_similar_questions(
        "What is A* Search?",
        "What is A-Star Search?",
    )


def test_same_concept_close_rephrasing():

    assert are_similar_questions(
        "Which data structure is used by BFS?",
        "Which data structure is used by the BFS?",
    )

@pytest.mark.parametrize(
    "text, topic",
    [
        (
            "What is a primary key?",
            "Primary Keys",
        ),
        (
            "What is a foreign key?",
            "Foreign Keys",
        ),
        (
            "Which properties do primary keys have?",
            "Primary Key",
        ),
        (
            "What does A* prioritize?",
            "A* Search",
        ),
        (
            "How does A Star calculate its evaluation cost?",
            "A* Search",
        ),
    ],
)
def test_live_benchmark_topic_variations(text, topic):

    assert contains_requested_topic(text, topic)


def test_primary_and_foreign_keys_remain_distinct():

    assert not contains_requested_topic(
        "What is a foreign key?",
        "Primary Keys",
    )


def test_astar_and_dfs_remain_distinct():

    assert not contains_requested_topic(
        "What data structure does DFS use?",
        "A* Search",
    )
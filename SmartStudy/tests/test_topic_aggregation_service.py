"""Regression tests for canonical adaptive learning."""

from unittest.mock import patch

import pytest

from services.topic_aggregation_service import (
    aggregate_topic_performance,
)

from services.topic_normalization_service import (
    normalize_topic,
)

from services.weak_topic_service import (
    get_learning_topic_assessment,
)

from services.adaptive_quiz_service import (
    get_topic_quiz_difficulty,
)


def record(topic, total, correct):

    return {
        "topic": topic,
        "total_quizzes": total,
        "correct_answers": correct,
    }


@pytest.mark.parametrize(
    "topic, expected",
    [
        ("CSP", "constraint satisfaction problem"),
        ("CSPS", "constraint satisfaction problem"),
        (
            "Constraint Satisfaction Problems",
            "constraint satisfaction problem",
        ),
        ("A*", "a* search"),
        ("A-Star Search", "a* search"),
        ("A Star Search", "a* search"),
        ("BFS", "breadth-first search"),
        ("DFS", "depth-first search"),
        ("Primary Keys", "primary key"),
        ("Foreign Keys", "foreign key"),
        ("ML", "machine learning"),
        ("SVM", "support vector machine"),
    ],
)
def test_canonical_topic_aliases(topic, expected):

    assert normalize_topic(topic) == expected


def test_historical_csp_aggregation():

    records = [
        record("CSP", 14, 9),
        record("Constraint Satisfaction Problem", 7, 5),
    ]

    assert aggregate_topic_performance(records) == [
        record("constraint satisfaction problem", 21, 14)
    ]


def test_weighted_performance_aggregation():

    records = [
        record("BFS", 10, 9),
        record("Breadth First Search", 2, 0),
    ]

    result = aggregate_topic_performance(records)

    assert result == [
        record("breadth-first search", 12, 9)
    ]


def test_distinct_algorithms_remain_separate():

    records = [
        record("BFS", 3, 2),
        record("DFS", 4, 3),
        record("A*", 5, 4),
    ]

    assert len(aggregate_topic_performance(records)) == 3


def test_invalid_historical_question_excluded():

    records = [
        record("What is a primary key?", 3, 2),
        record("Primary Keys", 4, 3),
    ]

    assert aggregate_topic_performance(records) == [
        record("primary key", 4, 3)
    ]


@pytest.mark.parametrize(
    "total, correct",
    [
        (0, 0),
        (-1, 0),
        (3, -1),
        (3, 4),
        (True, 1),
        (3, True),
    ],
)
def test_invalid_performance_excluded(total, correct):

    assert aggregate_topic_performance([
        record("CSP", total, correct)
    ]) == []


def test_empty_history():

    assert aggregate_topic_performance([]) == []


def test_original_records_not_modified():

    records = [record("CSP", 4, 3)]

    original = [item.copy() for item in records]

    aggregate_topic_performance(records)

    assert records == original


def test_assessment_combines_historical_aliases():

    records = [
        record("CSP", 14, 9),
        record("Constraint Satisfaction Problem", 7, 5),
    ]

    with patch(
        "services.weak_topic_service.get_quiz_topic_performance",
        return_value=records,
    ):

        results = get_learning_topic_assessment()

    assert len(results) == 1
    assert results[0]["total_quizzes"] == 21
    assert results[0]["correct_answers"] == 14
    assert results[0]["accuracy"] == 66.67
    assert results[0]["classification"] == "Developing"


def test_aliases_combine_before_minimum_attempt_check():

    records = [
        record("BFS", 2, 2),
        record("Breadth First Search", 1, 1),
    ]

    with patch(
        "services.weak_topic_service.get_quiz_topic_performance",
        return_value=records,
    ):

        results = get_learning_topic_assessment()

    assert len(results) == 1
    assert results[0]["total_quizzes"] == 3
    assert results[0]["classification"] == "Strong"


@pytest.mark.parametrize(
    "topic",
    [
        "CSP",
        "CSPS",
        "Constraint Satisfaction Problem",
        "Constraint Satisfaction Problems",
    ],
)
def test_adaptive_difficulty_alias_matching(topic):

    plans = [
        {
            "topic": "constraint satisfaction problem",
            "difficulty": "medium",
        }
    ]

    with patch(
        "services.adaptive_quiz_service.get_adaptive_quiz_plans",
        return_value=plans,
    ):

        assert get_topic_quiz_difficulty(topic) == "medium"


def test_unseen_topic_starts_easy():

    with patch(
        "services.adaptive_quiz_service.get_adaptive_quiz_plans",
        return_value=[],
    ):

        assert get_topic_quiz_difficulty("A* Search") == "easy"

@pytest.mark.parametrize(
    "topic, expected",
    [
        ("primarykey", "primary key"),
        ("primarykeys", "primary key"),
        ("PRIMARY-KEYS", "primary key"),
        ("foreignkey", "foreign key"),
        ("foreignkeys", "foreign key"),
        ("FOREIGN-KEYS", "foreign key"),
        ("uniquekey", "unique key"),
        ("uniquekeys", "unique key"),
        ("UNIQUE-KEYS", "unique key"),
    ],
)
def test_legacy_compact_topic_aliases(topic, expected):

    assert normalize_topic(topic) == expected


def test_historical_compact_topic_aggregation():

    records = [
        record("foreignkeys", 5, 3),
        record("Foreign Key", 3, 2),
        record("FOREIGN-KEYS", 2, 1),
    ]

    assert aggregate_topic_performance(records) == [
        record("foreign key", 10, 6)
    ]


def test_legacy_adaptive_difficulty_matching():

    plans = [
        {
            "topic": "foreignkeys",
            "classification": "Developing",
            "difficulty": "medium",
        }
    ]

    with patch(
        "services.adaptive_quiz_service.get_adaptive_quiz_plans",
        return_value=plans,
    ):

        assert get_topic_quiz_difficulty(
            "Foreign Keys"
        ) == "medium"

        assert get_topic_quiz_difficulty(
            "FOREIGN-KEYS"
        ) == "medium"
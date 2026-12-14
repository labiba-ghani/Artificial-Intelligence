"""Tests for deterministic analytics topic normalization."""

import pytest

from services.topic_normalization_service import (
    normalize_topic,
    is_valid_topic,
)

from services.extended_analytics_service import (
    build_mode_analytics,
)


@pytest.mark.parametrize(
    "original, expected",
    [
        ("CSP", "constraint satisfaction problem"),
        (" csp ", "constraint satisfaction problem"),
        ("CSPs", "constraint satisfaction problem"),
        (
            "Constraint Satisfaction Problems",
            "constraint satisfaction problem",
        ),
        ("DFS", "depth-first search"),
        ("Depth First Search", "depth-first search"),
        ("BFS", "breadth-first search"),
        ("Breadth First Search", "breadth-first search"),
        ("A* Search", "a* search"),
        ("A Star Search", "a* search"),
        ("Primary Key", "primary key"),
        ("Foreign   Key", "foreign key"),
        ("DBMS", "database management systems"),
        ("Machine Learning", "machine learning"),
    ],
)
def test_topic_normalization(original, expected):
    assert normalize_topic(original) == expected


@pytest.mark.parametrize(
    "topic",
    [
        None,
        123,
        "",
        "   ",
        "What is a primary key?",
        "Which constraint guarantees unique identifiers",
        "Explain the purpose of a database index",
        "x" * 121,
        " ".join(["word"] * 13),
    ],
)
def test_invalid_topic_labels(topic):
    assert normalize_topic(topic) is None
    assert not is_valid_topic(topic)


def test_valid_topic():
    assert is_valid_topic("Constraint Satisfaction Problems")


def test_unrelated_topics_remain_separate():
    assert normalize_topic("primary key") != normalize_topic(
        "foreign key"
    )


def test_csp_aliases_are_combined():
    records = [
        {
            "topic": "CSP",
            "score": 1,
            "quiz_mode": "quick",
        },
        {
            "topic": "Constraint Satisfaction Problems",
            "score": 0,
            "quiz_mode": "quick",
        },
    ]

    result = build_mode_analytics(records, "overall")

    assert len(result["topics"]) == 1

    topic = result["topics"][0]

    assert topic["topic"] == "constraint satisfaction problem"
    assert topic["attempted"] == 2
    assert topic["correct"] == 1
    assert topic["accuracy"] == 50.0


def test_invalid_topics_preserve_overall_accuracy():
    records = [
        {
            "topic": "CSP",
            "score": 1,
            "quiz_mode": "quick",
        },
        {
            "topic": "Which algorithm is correct?",
            "score": 0,
            "quiz_mode": "legacy",
        },
    ]

    result = build_mode_analytics(records, "overall")

    assert result["summary"]["attempted"] == 2
    assert result["summary"]["accuracy"] == 50.0

    assert len(result["topics"]) == 1
    assert result["topics"][0]["attempted"] == 1
    assert result["excluded_topic_answers"] == 1


def test_normalization_preserves_original_records():
    records = [
        {
            "topic": "CSP",
            "score": 1,
            "quiz_mode": "quick",
        },
    ]

    before = [record.copy() for record in records]

    build_mode_analytics(records, "overall")

    assert records == before

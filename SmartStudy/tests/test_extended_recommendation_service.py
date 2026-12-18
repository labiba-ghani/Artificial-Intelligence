"""Tests for evidence-aware Learning Compass recommendations."""

from unittest.mock import patch

import pytest

from services.extended_recommendation_service import (
    aggregate_topic_performance,
    build_recommendations,
    summarize_recommendations,
    get_learning_compass,
)


def make_records(topic, scores):
    return [
        {
            "topic": topic,
            "score": score,
        }
        for score in scores
    ]


def test_empty_records():
    assert build_recommendations([]) == []


def test_topic_normalization():
    records = (
        make_records("CSP", [1, 0])
        + make_records(
            "Constraint Satisfaction Problems",
            [1, 1],
        )
    )

    result = aggregate_topic_performance(records)

    assert result == [{
        "topic": "constraint satisfaction problem",
        "correct_answers": 3,
        "total_quizzes": 4,
    }]


def test_primary_key_aliases():
    records = (
        make_records("Primary Keys", [1, 0])
        + make_records("primary key", [1])
    )

    result = build_recommendations(records)

    assert len(result) == 1
    assert result[0]["attempted"] == 3
    assert result[0]["correct"] == 2
    assert result[0]["accuracy"] == 66.67


def test_question_style_topics_excluded():
    records = make_records(
        "Which constraint guarantees unique values?",
        [0, 1],
    )

    assert build_recommendations(records) == []


@pytest.mark.parametrize(
    "score",
    [None, -1, 2, True, False, "1", 1.0],
)
def test_invalid_scores_excluded(score):
    records = make_records("Python", [score])

    assert build_recommendations(records) == []


@pytest.mark.parametrize(
    "topic",
    [None, "", "   ", 123],
)
def test_invalid_topics_excluded(topic):
    records = make_records(topic, [1])

    assert build_recommendations(records) == []


def test_high_priority():
    result = build_recommendations(
        make_records("Python", [0, 0, 1])
    )[0]

    assert result["priority"] == "High"
    assert result["accuracy"] == 33.33
    assert result["sufficient_data"] is True


def test_medium_priority():
    result = build_recommendations(
        make_records("Python", [1, 1, 0])
    )[0]

    assert result["priority"] == "Medium"
    assert result["accuracy"] == 66.67


def test_low_priority():
    result = build_recommendations(
        make_records("Python", [1, 1, 1, 1, 0])
    )[0]

    assert result["priority"] == "Low"
    assert result["accuracy"] == 80.0


def test_fifty_percent_boundary():
    result = build_recommendations(
        make_records("Python", [1, 1, 0, 0])
    )[0]

    assert result["priority"] == "Medium"


@pytest.mark.parametrize(
    "scores",
    [[0], [1], [1, 1], [0, 0], [1, 0]],
)
def test_limited_data_overrides_accuracy(scores):
    result = build_recommendations(
        make_records("Python", scores)
    )[0]

    assert result["priority"] == "Limited Data"
    assert result["sufficient_data"] is False


def test_minimum_attempt_boundary():
    result = build_recommendations(
        make_records("Python", [1, 1, 1])
    )[0]

    assert result["sufficient_data"] is True
    assert result["priority"] == "Low"


@pytest.mark.parametrize(
    "minimum",
    [0, -1, True, None, 2.5, "3"],
)
def test_invalid_minimum_attempts(minimum):
    with pytest.raises(ValueError):
        build_recommendations(
            [],
            min_attempts=minimum,
        )


def test_custom_minimum_attempts():
    result = build_recommendations(
        make_records("Python", [1, 1, 1]),
        min_attempts=5,
    )[0]

    assert result["priority"] == "Limited Data"


def test_answer_statistics():
    result = build_recommendations(
        make_records("Python", [1, 0, 1, 0, 1])
    )[0]

    assert result["attempted"] == 5
    assert result["correct"] == 3
    assert result["incorrect"] == 2
    assert result["accuracy"] == 60.0


def test_recommendation_explanations():
    result = build_recommendations(
        make_records("Python", [0, 0, 1])
    )[0]

    assert result["reason"]
    assert result["recommendation"]
    assert len(result["activities"]) == 4


def test_limited_data_remaining_questions():
    result = build_recommendations(
        make_records("Python", [1, 0])
    )[0]

    assert "1 more practice question" in (
        result["recommendation"]
    )


def test_priority_sorting():
    records = (
        make_records("Strong Topic", [1, 1, 1])
        + make_records("Weak Topic", [0, 0, 0])
        + make_records("New Topic", [1])
        + make_records("Developing Topic", [1, 1, 0])
    )

    result = build_recommendations(records)

    assert [
        item["priority"] for item in result
    ] == [
        "High",
        "Medium",
        "Low",
        "Limited Data",
    ]


def test_unrelated_topics_remain_separate():
    records = (
        make_records("BFS", [1, 1, 1])
        + make_records("DFS", [0, 0, 0])
    )

    result = build_recommendations(records)

    assert len(result) == 2

    assert {
        item["topic"] for item in result
    } == {
        "breadth-first search",
        "depth-first search",
    }


def test_summary_counts():
    records = (
        make_records("Python", [0, 0, 0])
        + make_records("Java", [1, 1, 0])
        + make_records("SQL", [1, 1, 1])
        + make_records("HTML", [1])
    )

    summary = summarize_recommendations(
        build_recommendations(records)
    )

    assert summary == {
        "total": 4,
        "high": 1,
        "medium": 1,
        "low": 1,
        "limited_data": 1,
    }


def test_empty_summary():
    assert summarize_recommendations([]) == {
        "total": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "limited_data": 0,
    }


def test_original_records_not_modified():
    records = make_records("CSP", [1, 0, 1])

    original = [record.copy() for record in records]

    build_recommendations(records)

    assert records == original


def test_learning_compass_integration():
    records = make_records("Python", [1, 1, 0])

    with patch(
        "services.extended_recommendation_service."
        "analytics_repository.get_quiz_records",
        return_value=records,
    ) as repository:

        result = get_learning_compass()

    repository.assert_called_once_with(
        mode="overall"
    )

    assert result["summary"]["total"] == 1
    assert result["summary"]["medium"] == 1
    assert result["minimum_attempts"] == 3
    assert len(result["recommendations"]) == 1


def test_database_failure_propagates():
    with patch(
        "services.extended_recommendation_service."
        "analytics_repository.get_quiz_records",
        side_effect=RuntimeError("Database unavailable"),
    ):

        with pytest.raises(RuntimeError):
            get_learning_compass()

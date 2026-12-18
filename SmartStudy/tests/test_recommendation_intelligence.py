import pytest

from services.recommendation_service import (
    generate_topic_recommendations,
)
from services.extended_recommendation_service import (
    build_recommendations,
)
from agent.response_formatter import (
    format_recommendations,
)


def performance(topic, correct, total):
    return {
        "topic": topic,
        "correct_answers": correct,
        "total_quizzes": total,
    }


@pytest.mark.parametrize("correct", [0, 1])
def test_single_attempt_is_insufficient(correct):

    result = generate_topic_recommendations([
        performance("BFS", correct, 1),
    ])[0]

    assert result["priority"] == "Limited Data"
    assert result["classification"] == "Insufficient Data"
    assert result["sufficient_data"] is False
    assert "2 more practice questions" in result["recommendation"]


@pytest.mark.parametrize(
    "correct,total,priority,classification",
    [
        (0, 3, "High", "Weak"),
        (2, 5, "High", "Weak"),
        (2, 4, "Medium", "Developing"),
        (7, 10, "Medium", "Developing"),
        (4, 5, "Low", "Strong"),
        (5, 5, "Low", "Strong"),
    ],
)
def test_classification_boundaries(
    correct,
    total,
    priority,
    classification,
):

    result = generate_topic_recommendations([
        performance("BFS", correct, total),
    ])[0]

    assert result["priority"] == priority
    assert result["classification"] == classification
    assert result["sufficient_data"] is True


def test_topic_aliases_are_aggregated():

    result = generate_topic_recommendations([
        performance("CSP", 1, 2),
        performance("Constraint Satisfaction Problems", 2, 3),
    ])

    assert len(result) == 1
    assert result[0]["attempted"] == 5
    assert result[0]["correct"] == 3
    assert result[0]["accuracy"] == 60.0


def test_priority_order():

    result = generate_topic_recommendations([
        performance("BFS", 0, 1),
        performance("DFS", 5, 5),
        performance("CSP", 1, 5),
        performance("Primary Key", 3, 5),
    ])

    assert [item["priority"] for item in result] == [
        "High",
        "Medium",
        "Low",
        "Limited Data",
    ]


def test_invalid_performance_excluded():

    result = generate_topic_recommendations([
        performance("BFS", 0, 0),
        performance("DFS", 6, 5),
        performance("CSP", -1, 5),
        performance("What is a primary key?", 2, 3),
    ])

    assert result == []


def test_empty_history():

    assert generate_topic_recommendations([]) == []


def test_custom_minimum_attempts():

    result = generate_topic_recommendations(
        [performance("BFS", 3, 3)],
        min_attempts=5,
    )[0]

    assert result["priority"] == "Limited Data"


@pytest.mark.parametrize(
    "minimum",
    [0, -1, True, 2.5, "3"],
)
def test_invalid_minimum_attempts(minimum):

    with pytest.raises(ValueError):

        generate_topic_recommendations(
            [],
            min_attempts=minimum,
        )


def test_recommendation_services_use_same_policy():

    records = [
        {"topic": "BFS", "score": 1},
        {"topic": "Breadth First Search", "score": 0},
        {"topic": "BFS", "score": 1},
        {"topic": "DFS", "score": 0},
    ]

    extended = build_recommendations(records)

    basic = generate_topic_recommendations([
        performance("BFS", 2, 3),
        performance("DFS", 0, 1),
    ])

    assert extended == basic


def test_recommendation_formatter_shows_evidence():

    result = generate_topic_recommendations([
        performance("BFS", 0, 1),
    ])

    response = format_recommendations(result)

    assert "Limited Data" in response
    assert "0 correct out of 1 attempts" in response
    assert "Insufficient data" in response
    assert "Suggested activities" in response


def test_recommendations_do_not_modify_input():

    records = [
        performance("BFS", 1, 3),
    ]

    original = [record.copy() for record in records]

    generate_topic_recommendations(records)

    assert records == original
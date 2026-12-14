"""Unit tests for mode-specific analytics calculations."""

import pytest

from services import extended_analytics_service as analytics


def make_record(topic, score, mode="quick"):
    return {
        "topic": topic,
        "score": score,
        "quiz_mode": mode,
    }


def make_session(
    session_id,
    total,
    answered,
    correct,
    status,
):
    return analytics.enrich_session({
        "id": session_id,
        "topic": "CSP",
        "total_questions": total,
        "answered": answered,
        "correct": correct,
        "status": status,
    })


@pytest.mark.parametrize(
    "numerator, denominator, expected",
    [
        (0, 0, 0.0),
        (0, 5, 0.0),
        (5, 5, 100.0),
        (2, 3, 66.67),
        (17, 26, 65.38),
    ],
)
def test_percentage(numerator, denominator, expected):
    assert analytics.percentage(
        numerator, denominator
    ) == expected


def test_empty_answer_summary():
    assert analytics.summarize_records([]) == {
        "attempted": 0,
        "correct": 0,
        "incorrect": 0,
        "accuracy": 0.0,
    }


def test_answer_summary():
    records = [
        make_record("AI", 1),
        make_record("AI", 0),
        make_record("AI", 1),
    ]

    assert analytics.summarize_records(records) == {
        "attempted": 3,
        "correct": 2,
        "incorrect": 1,
        "accuracy": 66.67,
    }


def test_empty_performance_trend():
    assert analytics.build_performance_trend([]) == []


def test_cumulative_performance_trend():
    records = [
        make_record("AI", 1),
        make_record("AI", 0),
        make_record("AI", 1),
    ]

    assert analytics.build_performance_trend(records) == [
        {"quiz_number": 1, "accuracy": 100.0},
        {"quiz_number": 2, "accuracy": 50.0},
        {"quiz_number": 3, "accuracy": 66.67},
    ]


def test_topic_normalization():
    records = [
        make_record("CSP", 1),
        make_record(" csp ", 0),
        make_record("Csp", 1),
    ]

    topics = analytics.build_topic_performance(records)

    assert len(topics) == 1
    assert topics[0]["topic"] == "constraint satisfaction problem"
    assert topics[0]["attempted"] == 3
    assert topics[0]["accuracy"] == 66.67


def test_topic_whitespace_normalization():
    records = [
        make_record("A* Search", 1),
        make_record("a*   search", 0),
    ]

    topics = analytics.build_topic_performance(records)

    assert len(topics) == 1
    assert topics[0]["topic"] == "a* search"


def test_weakest_topic_appears_first():
    records = [
        make_record("Strong topic", 1),
        make_record("Weak topic", 0),
    ]

    topics = analytics.build_topic_performance(records)

    assert topics[0]["topic"] == "weak topic"


def test_empty_session_summary():
    result = analytics.summarize_sessions([])

    assert result["started"] == 0
    assert result["completed"] == 0
    assert result["completion_rate"] == 0.0
    assert result["average_session_accuracy"] == 0.0
    assert result["best_session"] is None


def test_session_outcome_counts():
    sessions = [
        make_session(1, 5, 5, 4, "completed"),
        make_session(2, 10, 3, 1, "abandoned"),
        make_session(3, 15, 0, 0, "active"),
    ]

    result = analytics.summarize_sessions(sessions)

    assert result["started"] == 3
    assert result["completed"] == 1
    assert result["abandoned"] == 1
    assert result["active"] == 1
    assert result["incomplete"] == 2
    assert result["completion_rate"] == 33.33


def test_average_accuracy_uses_completed_sessions_only():
    sessions = [
        make_session(1, 5, 5, 4, "completed"),
        make_session(2, 10, 10, 6, "completed"),
        make_session(3, 15, 1, 0, "abandoned"),
    ]

    result = analytics.summarize_sessions(sessions)

    assert result["average_session_accuracy"] == 70.0


def test_best_completed_session():
    sessions = [
        make_session(1, 5, 5, 4, "completed"),
        make_session(2, 10, 10, 9, "completed"),
        make_session(3, 15, 1, 1, "abandoned"),
    ]

    result = analytics.summarize_sessions(sessions)

    assert result["best_session"]["id"] == 2


def test_best_session_tie_break():
    sessions = [
        make_session(1, 5, 5, 4, "completed"),
        make_session(2, 10, 10, 8, "completed"),
    ]

    result = analytics.summarize_sessions(sessions)

    assert result["best_session"]["id"] == 2


def test_incomplete_session_metrics():
    session = make_session(
        1, 10, 4, 3, "abandoned"
    )

    assert session["incorrect"] == 1
    assert session["remaining"] == 6
    assert session["accuracy"] == 75.0
    assert session["completion"] == 40.0


def test_empty_session_metrics():
    session = make_session(
        1, 5, 0, 0, "active"
    )

    assert session["accuracy"] == 0.0
    assert session["completion"] == 0.0
    assert session["remaining"] == 5


def test_session_length_comparison():
    sessions = [
        make_session(1, 5, 5, 4, "completed"),
        make_session(2, 5, 2, 1, "abandoned"),
        make_session(3, 10, 10, 8, "completed"),
    ]

    result = analytics.build_session_length_comparison(
        sessions
    )

    assert [item["length"] for item in result] == [
        5, 10, 15, 20
    ]

    five = result[0]

    assert five["started"] == 2
    assert five["completed"] == 1
    assert five["attempted"] == 7
    assert five["correct"] == 5
    assert five["accuracy"] == 71.43
    assert five["completion_rate"] == 50.0

    assert result[2]["started"] == 0
    assert result[3]["started"] == 0


def test_mode_analytics(monkeypatch):
    records = [
        make_record("AI", 1),
        make_record("AI", 0),
    ]

    monkeypatch.setattr(
        analytics.analytics_repository,
        "get_quiz_records",
        lambda mode="overall": records,
    )

    result = analytics.get_mode_analytics("quick")

    assert result["mode"] == "quick"
    assert result["summary"]["accuracy"] == 50.0
    assert len(result["trend"]) == 2
    assert len(result["topics"]) == 1


def test_mode_comparison(monkeypatch):
    records = [
        make_record("AI", 1, "quick"),
        make_record("AI", 0, "session"),
        make_record("AI", 1, "legacy"),
    ]

    monkeypatch.setattr(
        analytics.analytics_repository,
        "get_quiz_records",
        lambda mode="overall": records,
    )

    result = analytics.get_quiz_mode_comparison()

    assert len(result) == 3
    assert sum(item["attempted"] for item in result) == 3
    assert sum(item["correct"] for item in result) == 2


def test_empty_practice_session_analytics(monkeypatch):
    monkeypatch.setattr(
        analytics.analytics_repository,
        "get_quiz_records",
        lambda mode="overall": [],
    )

    monkeypatch.setattr(
        analytics.analytics_repository,
        "get_practice_sessions",
        lambda: [],
    )

    result = analytics.get_practice_session_analytics()

    assert result["summary"]["attempted"] == 0
    assert result["session_summary"]["started"] == 0
    assert result["session_history"] == []
    assert len(result["length_comparison"]) == 4

"""Tests for practice diary presentation and filtering."""

import pytest

from streamlit.testing.v1 import AppTest

from ui.components.session_history import (
    filter_sessions,
    format_session_date,
)


@pytest.fixture
def sessions():
    return [
        {
            "id": 1,
            "topic": "csp",
            "status": "completed",
        },
        {
            "id": 2,
            "topic": "csp",
            "status": "abandoned",
        },
        {
            "id": 3,
            "topic": "search",
            "status": "active",
        },
    ]


def test_empty_history():
    assert filter_sessions([]) == []


def test_history_newest_first(sessions):
    result = filter_sessions(sessions)

    assert [item["id"] for item in result] == [
        3, 2, 1
    ]


@pytest.mark.parametrize(
    "status,expected",
    [
        ("Completed", 1),
        ("Abandoned", 2),
        ("Active", 3),
    ],
)
def test_status_filter(sessions, status, expected):
    result = filter_sessions(
        sessions,
        status=status,
    )

    assert len(result) == 1
    assert result[0]["id"] == expected


def test_topic_search(sessions):
    result = filter_sessions(
        sessions,
        query=" CSP ",
    )

    assert len(result) == 2


def test_combined_filters(sessions):
    result = filter_sessions(
        sessions,
        status="Completed",
        query="csp",
    )

    assert len(result) == 1
    assert result[0]["id"] == 1


def test_no_matching_sessions(sessions):
    assert filter_sessions(
        sessions,
        status="Active",
        query="csp",
    ) == []


def test_invalid_status(sessions):
    with pytest.raises(ValueError):
        filter_sessions(
            sessions,
            status="invalid",
        )


def test_original_sessions_preserved(sessions):
    before = [
        item.copy() for item in sessions
    ]

    filter_sessions(
        sessions,
        status="Completed",
    )

    assert sessions == before


def test_format_session_date():
    assert format_session_date(
        "2026-12-14 10:18:58"
    ) == "14 December 2026, 10:18 UTC"


def test_missing_date():
    assert format_session_date(None) == "Not recorded"


def test_invalid_date():
    assert format_session_date(
        "invalid"
    ) == "Date unavailable"


def test_empty_diary_component():
    app = AppTest.from_string("""
from ui.components.session_history import render_session_history

render_session_history([])
""").run()

    assert not app.exception

    assert any(
        "first entry" in item.value
        for item in app.info
    )


def test_completed_session_card():
    app = AppTest.from_string("""
from ui.components.session_history import render_session_history

render_session_history([
    {
        "id": 1,
        "topic": "csp",
        "status": "completed",
        "total_questions": 5,
        "answered": 5,
        "correct": 4,
        "accuracy": 80.0,
        "completion": 100.0,
        "created_at": "2026-12-14 10:18:58",
        "completed_at": "2026-12-14 10:20:07",
    }
])
""").run()

    assert not app.exception

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Answered"] == "5/5"
    assert metrics["Correct"] == "4"
    assert metrics["Accuracy"] == "80.00%"

    assert any(
        item.value == "Completed"
        for item in app.success
    )


def test_unanswered_session_accuracy():
    app = AppTest.from_string("""
from ui.components.session_history import render_session_history

render_session_history([
    {
        "id": 2,
        "topic": "csp",
        "status": "active",
        "total_questions": 5,
        "answered": 0,
        "correct": 0,
        "accuracy": 0.0,
        "completion": 0.0,
        "created_at": "2026-12-14 10:18:58",
        "completed_at": None,
    }
])
""").run()

    assert not app.exception

    metrics = {
        metric.label: metric.value
        for metric in app.metric
    }

    assert metrics["Accuracy"] == "Not attempted"

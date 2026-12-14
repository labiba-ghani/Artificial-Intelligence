"""Tests for topic performance presentation and filtering."""

import pytest

from streamlit.testing.v1 import AppTest

from ui.components.topic_performance import (
    filter_topics,
    get_topic_highlights,
)


def make_topic(name, attempted, correct):
    return {
        "topic": name,
        "attempted": attempted,
        "correct": correct,
        "incorrect": attempted - correct,
        "accuracy": round(
            correct / attempted * 100, 2
        ) if attempted else 0.0,
    }


@pytest.fixture
def topics():
    return [
        make_topic("csp", 8, 5),
        make_topic("a* search", 5, 4),
        make_topic("dfs", 10, 3),
    ]


def test_empty_topics():
    assert filter_topics([]) == []
    assert get_topic_highlights([]) == (None, None)


def test_case_insensitive_search(topics):
    result = filter_topics(topics, " CSP ")

    assert len(result) == 1
    assert result[0]["topic"] == "csp"


def test_partial_search(topics):
    result = filter_topics(topics, "search")

    assert len(result) == 1
    assert result[0]["topic"] == "a* search"


def test_no_matching_topics(topics):
    assert filter_topics(topics, "unknown") == []


@pytest.mark.parametrize(
    "sort_by,expected",
    [
        ("Lowest accuracy", "dfs"),
        ("Highest accuracy", "a* search"),
        ("Most attempted", "dfs"),
        ("Topic name", "a* search"),
    ],
)
def test_sorting(topics, sort_by, expected):
    result = filter_topics(
        topics,
        sort_by=sort_by,
    )

    assert result[0]["topic"] == expected


def test_invalid_sorting(topics):
    with pytest.raises(ValueError):
        filter_topics(
            topics,
            sort_by="invalid",
        )


def test_filter_preserves_original_records(topics):
    before = [item.copy() for item in topics]

    filter_topics(
        topics,
        sort_by="Highest accuracy",
    )

    assert topics == before


def test_topic_highlights(topics):
    strongest, weakest = get_topic_highlights(topics)

    assert strongest["topic"] == "a* search"
    assert weakest["topic"] == "dfs"


def test_single_topic_has_no_comparative_weakest():
    topic = make_topic("csp", 8, 5)

    strongest, weakest = get_topic_highlights(
        [topic]
    )

    assert strongest == topic
    assert weakest is None


def test_equal_accuracy_has_no_weakest():
    topics = [
        make_topic("csp", 4, 2),
        make_topic("dfs", 6, 3),
    ]

    strongest, weakest = get_topic_highlights(topics)

    assert strongest["topic"] == "dfs"
    assert weakest is None


def test_zero_attempt_topics_not_ranked():
    strongest, weakest = get_topic_highlights([
        make_topic("csp", 0, 0),
    ])

    assert strongest is None
    assert weakest is None


def test_component_renders():
    app = AppTest.from_string("""
from ui.components.topic_performance import render_topic_performance

render_topic_performance([
    {
        "topic": "csp",
        "attempted": 8,
        "correct": 5,
        "incorrect": 3,
        "accuracy": 62.5,
    }
], "session")
""").run()

    assert not app.exception

    assert any(
        item.value == "Your Learning Chapters"
        for item in app.subheader
    )

    assert app.metric[0].value == "62.50%"


def test_component_search():
    app = AppTest.from_string("""
from ui.components.topic_performance import render_topic_performance

render_topic_performance([
    {
        "topic": "csp",
        "attempted": 8,
        "correct": 5,
        "incorrect": 3,
        "accuracy": 62.5,
    }
], "quick")
""").run()

    app.text_input(
        key="analytics_topic_search_quick"
    ).set_value("unknown").run()

    assert not app.exception

    assert any(
        "No topics match" in item.value
        for item in app.info
    )

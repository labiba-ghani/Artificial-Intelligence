"""Learning Compass component and interface tests."""

from pathlib import Path
from unittest.mock import patch

import pytest

from streamlit.testing.v1 import AppTest

from services.extended_recommendation_service import (
    build_recommendations,
    summarize_recommendations,
)

from ui.components.recommendations import (
    filter_recommendations,
)


PAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "ui"
    / "pages"
    / "recommendations.py"
)


@pytest.fixture
def recommendations():

    records = []

    topics = {
        "Python": [0, 0, 1],
        "CSP": [1, 1, 0],
        "SQL": [1, 1, 1],
        "Foreign Key": [0],
    }

    for topic, scores in topics.items():

        records.extend(
            {"topic": topic, "score": score}
            for score in scores
        )

    return build_recommendations(records)


@pytest.fixture
def dashboard(recommendations):

    return {
        "recommendations": recommendations,
        "summary": summarize_recommendations(
            recommendations
        ),
        "minimum_attempts": 3,
    }


def test_all_recommendations(recommendations):

    result = filter_recommendations(recommendations)

    assert len(result) == 4


def test_case_insensitive_search(recommendations):

    result = filter_recommendations(
        recommendations,
        search="  PYTHON  ",
    )

    assert len(result) == 1
    assert result[0]["topic"] == "python"


def test_alias_search(recommendations):

    result = filter_recommendations(
        recommendations,
        search="CSP",
    )

    assert len(result) == 1

    assert result[0]["topic"] == (
        "constraint satisfaction problem"
    )


def test_partial_search(recommendations):

    result = filter_recommendations(
        recommendations,
        search="satisfaction",
    )

    assert len(result) == 1


def test_no_matching_search(recommendations):

    assert filter_recommendations(
        recommendations,
        search="unknown topic",
    ) == []


@pytest.mark.parametrize(
    "priority",
    ["High", "Medium", "Low", "Limited Data"],
)
def test_priority_filters(recommendations, priority):

    result = filter_recommendations(
        recommendations,
        priority=priority,
    )

    assert len(result) == 1
    assert result[0]["priority"] == priority


def test_combined_search_and_filter(recommendations):

    result = filter_recommendations(
        recommendations,
        search="CSP",
        priority="Medium",
    )

    assert len(result) == 1

    assert filter_recommendations(
        recommendations,
        search="CSP",
        priority="High",
    ) == []


def test_lowest_accuracy_sort(recommendations):

    result = filter_recommendations(
        recommendations,
        sort_by="Lowest accuracy",
    )

    assert [
        item["accuracy"] for item in result
    ] == [0.0, 33.33, 66.67, 100.0]


def test_highest_accuracy_sort(recommendations):

    result = filter_recommendations(
        recommendations,
        sort_by="Highest accuracy",
    )

    assert [
        item["accuracy"] for item in result
    ] == [100.0, 66.67, 33.33, 0.0]


def test_most_practised_sort(recommendations):

    result = filter_recommendations(
        recommendations,
        sort_by="Most practised",
    )

    assert result[-1]["attempted"] == 1


def test_topic_name_sort(recommendations):

    result = filter_recommendations(
        recommendations,
        sort_by="Topic name",
    )

    topics = [item["topic"] for item in result]

    assert topics == sorted(topics)


def test_default_priority_sort(recommendations):

    result = filter_recommendations(recommendations)

    assert [
        item["priority"] for item in result
    ] == [
        "High",
        "Medium",
        "Low",
        "Limited Data",
    ]


def test_filter_does_not_mutate_input(recommendations):

    original = recommendations.copy()

    filter_recommendations(
        recommendations,
        sort_by="Highest accuracy",
    )

    assert recommendations == original


def test_empty_filter():

    assert filter_recommendations([]) == []


def test_page_renders(dashboard):

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        return_value=dashboard,
    ) as service:

        app = AppTest.from_file(
            str(PAGE_PATH),
            default_timeout=30,
        ).run()

        assert len(app.exception) == 0
        assert len(app.expander) == 4

        service.assert_called_once_with()

        assert any(
            "Showing 4 of 4 topics" in element.value
            for element in app.caption
        )


def test_page_search(dashboard):

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        return_value=dashboard,
    ):

        app = AppTest.from_file(
            str(PAGE_PATH),
            default_timeout=30,
        ).run()

        app.text_input(
            key="compass_search"
        ).set_value("CSP").run()

        assert len(app.exception) == 0
        assert len(app.expander) == 1

        assert any(
            "Showing 1 of 4 topics" in element.value
            for element in app.caption
        )


def test_page_priority_filter(dashboard):

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        return_value=dashboard,
    ):

        app = AppTest.from_file(
            str(PAGE_PATH),
            default_timeout=30,
        ).run()

        app.selectbox(
            key="compass_priority"
        ).select("Limited Data").run()

        assert len(app.exception) == 0
        assert len(app.expander) == 1


def test_page_no_matches(dashboard):

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        return_value=dashboard,
    ):

        app = AppTest.from_file(
            str(PAGE_PATH),
            default_timeout=30,
        ).run()

        app.text_input(
            key="compass_search"
        ).set_value("nonexistent topic").run()

        assert len(app.exception) == 0
        assert len(app.expander) == 0

        assert any(
            "Showing 0 of 4 topics" in element.value
            for element in app.caption
        )


def test_page_database_failure():

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        side_effect=RuntimeError(
            "Sensitive database information"
        ),
    ):

        app = AppTest.from_file(
            str(PAGE_PATH),
            default_timeout=30,
        ).run()

        assert len(app.exception) == 0
        assert len(app.error) == 1

        assert "Unable to load" in app.error[0].value

        assert (
            "Sensitive database information"
            not in app.error[0].value
        )


def test_empty_dashboard():

    dashboard = {
        "recommendations": [],
        "summary": summarize_recommendations([]),
        "minimum_attempts": 3,
    }

    root = Path(__file__).resolve().parents[1]

    with patch(
        "services.extended_recommendation_service."
        "get_learning_compass",
        return_value=dashboard,
    ):

        app = AppTest.from_file(
            str(root / "app.py"),
            default_timeout=30,
        ).run()

        app.switch_page(
            "ui/pages/recommendations.py"
        ).run()

        assert len(app.exception) == 0
        assert len(app.expander) == 0
        assert len(app.error) == 0

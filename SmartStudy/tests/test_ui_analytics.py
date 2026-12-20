"""Progress Journal presentation and integration tests."""

from pathlib import Path
from unittest.mock import patch

import pytest

from streamlit.testing.v1 import AppTest
from ui.components.analytics import encouragement


PAGE = (
    Path(__file__).resolve().parents[1]
    / "ui" / "pages" / "analytics.py"
)


@pytest.mark.parametrize(
    "accuracy,phrase",
    [
        (0, "Every attempt"),
        (49, "Every attempt"),
        (50, "Keep building"),
        (79, "Keep building"),
        (80, "paying off"),
        (100, "paying off"),
    ],
)
def test_encouragement(accuracy, phrase):
    assert phrase in encouragement(accuracy)


def make_data(mode="overall", populated=True):
    return {
        "mode": mode,
        "summary": {
            "attempted": 4 if populated else 0,
            "correct": 3 if populated else 0,
            "incorrect": 1 if populated else 0,
            "accuracy": 75.0 if populated else 0.0,
        },
        "trend": [
            {"quiz_number": 1, "accuracy": 100.0},
            {"quiz_number": 2, "accuracy": 50.0},
        ] if populated else [],
        "topics": [],
    }


def make_dashboard():
    return {
        "overall": make_data("overall"),
        "quick": make_data("quick"),
        "session": {
            **make_data("session"),
            "session_summary": {
                "started": 2,
                "completed": 1,
                "abandoned": 1,
                "active": 0,
                "incomplete": 1,
                "completion_rate": 50.0,
                "average_session_accuracy": 80.0,
                "best_session": {
                    "correct": 4,
                    "total_questions": 5,
                },
            },
            "length_comparison": [
                {
                    "length": length,
                    "started": 0,
                    "completed": 0,
                    "attempted": 0,
                    "correct": 0,
                    "accuracy": 0.0,
                    "completion_rate": 0.0,
                }
                for length in (5, 10, 15, 20)
            ],
            "session_history": [],
        },
        "mode_comparison": [],
        "activity": {
            "general_questions": 4,
            "document_questions": 0,
            "quizzes": 4,
            "total_interactions": 8,
        },
    }


@pytest.fixture
def environment():
    with patch(
        "services.extended_analytics_service.get_analytics_dashboard",
        return_value=make_dashboard(),
    ) as dashboard_service:
        yield dashboard_service


def launch():
    return AppTest.from_file(
        str(PAGE),
        default_timeout=20,
    ).run()


def metrics(app):
    return {
        metric.label: metric.value
        for metric in app.metric
    }


def select_view(app, view):
    app.session_state["analytics_view"] = view
    return app.run()


def test_overall_metrics(environment):
    app = launch()

    assert not app.exception

    result = metrics(app)

    assert result["Questions Attempted"] == "4"
    assert result["Correct Answers"] == "3"
    assert result["Accuracy"] == "75.00%"
    assert result["Total Interactions"] == "8"


def test_quick_practice_view(environment):
    dashboard_service = environment

    app = launch()
    select_view(app, "Quick Practice")

    assert not app.exception

    assert dashboard_service.call_count == 2

    assert metrics(app)["Questions Attempted"] == "4"
    assert "Total Interactions" not in metrics(app)


def test_practice_session_view(environment):
    dashboard_service = environment

    app = launch()
    select_view(app, "Practice Sessions")

    assert not app.exception

    assert dashboard_service.call_count == 2

    result = metrics(app)

    assert result["Sessions Started"] == "2"
    assert result["Completed Sessions"] == "1"
    assert result["Incomplete Sessions"] == "1"
    assert result["Completion Rate"] == "50.00%"
    assert result["Best Session Score"] == "4/5"


def test_empty_analytics(environment):
    dashboard_service = environment

    dashboard_service.return_value["overall"] = make_data(
        populated=False
    )

    app = launch()

    assert not app.exception
    assert metrics(app)["Questions Attempted"] == "0"
    assert metrics(app)["Accuracy"] == "Not attempted"


def test_service_errors_are_isolated(environment):
    dashboard_service = environment

    dashboard_service.side_effect = RuntimeError(
        "private details"
    )

    app = launch()

    assert not app.exception
    assert len(app.error) == 1

    assert all(
        "private details" not in error.value
        for error in app.error
    )

    assert "Total Interactions" not in metrics(app)


def test_switch_back_to_overall(environment):
    app = launch()

    select_view(app, "Quick Practice")
    select_view(app, "Practice Sessions")
    select_view(app, "Overall")

    assert not app.exception
    assert metrics(app)["Total Interactions"] == "8"
    assert "Sessions Started" not in metrics(app)


def test_single_snapshot_per_render(environment):
    app = launch()

    assert not app.exception
    environment.assert_called_once_with()

    select_view(app, "Quick Practice")
    assert environment.call_count == 2

    select_view(app, "Practice Sessions")
    assert environment.call_count == 3


def test_excluded_topic_answers(environment):
    environment.return_value["overall"][
        "excluded_topic_answers"
    ] = 2

    app = launch()

    assert not app.exception

    assert any(
        "2 recorded answer(s)" in caption.value
        for caption in app.caption
    )

    assert metrics(app)["Questions Attempted"] == "4"


def test_no_excluded_topic_notice(environment):
    app = launch()

    assert not app.exception

    assert not any(
        "excluded from topic comparisons" in caption.value
        for caption in app.caption
    )

def test_mixed_session_length_cards(environment):
    data = environment.return_value["session"]["length_comparison"]

    data[0].update({
        "started": 1,
        "completed": 1,
        "attempted": 5,
        "correct": 4,
        "accuracy": 80.0,
        "completion_rate": 100.0,
    })

    app = launch()
    select_view(app, "Practice Sessions")

    assert not app.exception
    assert not app.error

    assert any(
        "1 of 1 sessions completed" in item.value
        for item in app.caption
    )

    assert any(
        "Not attempted yet" in item.value
        for item in app.caption
    )

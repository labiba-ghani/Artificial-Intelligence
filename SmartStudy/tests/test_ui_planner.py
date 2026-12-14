"""Automated tests for the redesigned Study Diary."""

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from ui.components.planner import (
    summarize_schedule,
    render_study_session,
    CLASSIFICATION_STYLES,
)


PAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "ui" / "pages" / "planner.py"
)


@pytest.fixture
def schedule():
    return [
        {
            "day": day,
            "total_minutes": 60,
            "sessions": [
                {
                    "topic": "foreign keys",
                    "classification": "Weak",
                    "duration_minutes": 35,
                    "activity": "Review basic concepts",
                },
                {
                    "topic": "primary keys",
                    "classification": "Developing",
                    "duration_minutes": 25,
                    "activity": "Revise key concepts",
                },
            ],
        }
        for day in range(1, 8)
    ]


def create_app():
    app = AppTest.from_file(
        str(PAGE_PATH),
        default_timeout=30,
    ).run()

    assert not app.exception
    return app


def generate(app):
    button = next(
        button
        for button in app.button
        if button.label == "Generate Study Plan"
    )

    button.click()
    app.run()

    assert not app.exception


def test_schedule_summary(schedule):
    assert summarize_schedule(schedule) == {
        "days": 7,
        "minutes": 420,
        "sessions": 14,
        "topics": 2,
    }


def test_empty_summary():
    assert summarize_schedule([]) == {
        "days": 0,
        "minutes": 0,
        "sessions": 0,
        "topics": 0,
    }


def test_summary_preserves_original_schedule(schedule):
    from copy import deepcopy

    original = deepcopy(schedule)
    summarize_schedule(schedule)

    assert schedule == original


@pytest.mark.parametrize(
    "classification",
    ["Weak", "Developing", "Strong", "Insufficient Data"],
)
def test_classification_supported(classification):
    assert classification in CLASSIFICATION_STYLES


def test_session_content_is_escaped():
    session = {
        "topic": "<script>alert(1)</script>",
        "classification": "Weak",
        "duration_minutes": 10,
        "activity": "<img src=x onerror=alert(1)>",
    }

    with patch("ui.components.planner.st.html") as html:
        render_study_session(session)

    output = html.call_args.args[0]

    assert "<script>" not in output
    assert "<img src=x" not in output
    assert "&lt;" in output


def test_default_preferences():
    app = create_app()

    assert app.number_input(key="planner_minutes").value == 60
    assert app.number_input(key="planner_days").value == 7


def test_input_limits():
    app = create_app()

    minutes = app.number_input(key="planner_minutes")
    days = app.number_input(key="planner_days")

    assert minutes.min == 1
    assert minutes.max == 480
    assert days.min == 1
    assert days.max == 30


def test_no_automatic_generation():
    with patch(
        "services.study_plan_service.get_daily_study_schedule"
    ) as service:
        create_app()

    service.assert_not_called()


def test_generate_schedule(schedule):
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=schedule,
    ) as service:
        app = create_app()
        generate(app)

    service.assert_called_once_with(
        minutes_per_day=60,
        number_of_days=7,
    )

    assert app.session_state["study_schedule"] == schedule
    assert len(app.expander) == 7
    assert app.success


def test_custom_preferences():
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=[],
    ) as service:
        app = create_app()

        app.number_input(
            key="planner_minutes"
        ).set_value(90)

        app.number_input(
            key="planner_days"
        ).set_value(5)

        app.run()
        generate(app)

    service.assert_called_once_with(
        minutes_per_day=90,
        number_of_days=5,
    )

    assert app.session_state["study_minutes_preference"] == 90
    assert app.session_state["study_days_preference"] == 5


def test_empty_generated_schedule():
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=[],
    ):
        app = create_app()
        generate(app)

    assert not app.success
    assert not app.expander


def test_schedule_with_no_activities():
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=[
            {"day": 1, "total_minutes": 0, "sessions": []}
        ],
    ):
        app = create_app()
        generate(app)

    assert not app.success
    assert not app.expander


def test_service_failure_is_safe():
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        side_effect=RuntimeError("Sensitive database details"),
    ):
        app = create_app()
        generate(app)

    errors = " ".join(item.value for item in app.error)

    assert "Unable to generate your study plan." in errors
    assert "Sensitive database details" not in errors


def test_failed_regeneration_preserves_previous_plan(schedule):
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        side_effect=[schedule, RuntimeError("Failure")],
    ):
        app = create_app()
        generate(app)
        generate(app)

    assert app.session_state["study_schedule"] == schedule
    assert app.warning


def test_rerun_does_not_regenerate_schedule(schedule):
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=schedule,
    ) as service:
        app = create_app()
        generate(app)
        app.run()

    service.assert_called_once()
    assert app.session_state["study_schedule"] == schedule


def test_changed_preferences_show_previous_plan_notice(schedule):
    with patch(
        "services.study_plan_service.get_daily_study_schedule",
        return_value=schedule,
    ) as service:
        app = create_app()
        generate(app)

        app.number_input(
            key="planner_minutes"
        ).set_value(90)

        app.run()

    service.assert_called_once()

    assert any(
        "Your preferences have changed" in item.value
        for item in app.info
    )

    assert app.session_state["study_schedule"] == schedule

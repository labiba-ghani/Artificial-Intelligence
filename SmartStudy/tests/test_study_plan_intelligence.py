from collections import defaultdict
from unittest.mock import patch

import pytest

from services.study_plan_service import (
    get_personalized_study_plan,
    get_daily_study_schedule,
    generate_study_sessions,
)


ASSESSMENTS = [
    {
        "topic": "breadth-first search",
        "classification": "Weak",
    },
    {
        "topic": "depth-first search",
        "classification": "Developing",
    },
    {
        "topic": "a* search",
        "classification": "Insufficient Data",
    },
    {
        "topic": "primary key",
        "classification": "Strong",
    },
]


@pytest.mark.parametrize(
    "minutes",
    [1, 5, 15, 30, 45, 60, 120, 1440],
)
def test_exact_plan_duration(minutes):

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=ASSESSMENTS,
    ):

        plan = get_personalized_study_plan(
            total_minutes=minutes
        )

    assert sum(
        session["duration_minutes"]
        for session in plan
    ) == minutes

    assert all(
        session["duration_minutes"] > 0
        for session in plan
    )


def test_weak_topics_receive_more_time():

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=ASSESSMENTS,
    ):

        plan = get_personalized_study_plan(100)

    allocations = {
        session["classification"]: session["duration_minutes"]
        for session in plan
    }

    assert (
        allocations["Weak"]
        > allocations["Developing"]
        > allocations["Insufficient Data"]
        > allocations["Strong"]
    )


@pytest.mark.parametrize(
    "minutes,days",
    [
        (1, 1),
        (5, 7),
        (15, 3),
        (30, 7),
        (45, 5),
        (60, 7),
        (120, 14),
        (60, 30),
    ],
)
def test_exact_daily_schedule(minutes, days):

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=ASSESSMENTS,
    ):

        schedule = get_daily_study_schedule(
            minutes_per_day=minutes,
            number_of_days=days,
        )

    assert len(schedule) == days

    for day in schedule:

        assert day["total_minutes"] == minutes

        assert sum(
            session["duration_minutes"]
            for session in day["sessions"]
        ) == minutes

        assert all(
            session["duration_minutes"] > 0
            for session in day["sessions"]
        )


def test_schedule_preserves_topic_allocations():

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=ASSESSMENTS,
    ):

        plan = get_personalized_study_plan(300)

        schedule = get_daily_study_schedule(
            minutes_per_day=60,
            number_of_days=5,
        )

    expected = {
        session["topic"]: session["duration_minutes"]
        for session in plan
    }

    actual = defaultdict(int)

    for day in schedule:

        for session in day["sessions"]:

            actual[session["topic"]] += (
                session["duration_minutes"]
            )

    assert dict(actual) == expected


def test_daily_schedule_has_learning_progression():

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=[ASSESSMENTS[0]],
    ):

        schedule = get_daily_study_schedule(
            minutes_per_day=30,
            number_of_days=5,
        )

    activities = [
        day["sessions"][0]["activity"]
        for day in schedule
    ]

    assert len(set(activities)) == 5

    assert "basic concepts" in activities[0]
    assert "reassessment" in activities[-1]


def test_insufficient_data_activity():

    sessions = generate_study_sessions([
        {
            "topic": "a* search",
            "classification": "Insufficient Data",
            "allocated_minutes": 20,
        },
    ])

    assert "diagnostic" in sessions[0]["activity"]


def test_no_history_does_not_invent_topics():

    with patch(
        "services.study_plan_service.get_adaptive_quiz_plans",
        return_value=[],
    ):

        plan = get_personalized_study_plan(60)

        schedule = get_daily_study_schedule(
            minutes_per_day=30,
            number_of_days=3,
        )

    assert plan == []

    assert len(schedule) == 3

    assert all(
        day["sessions"] == []
        and day["total_minutes"] == 0
        for day in schedule
    )


@pytest.mark.parametrize(
    "minutes",
    [-1, True, 1.5, "20"],
)
def test_invalid_allocated_minutes(minutes):

    with pytest.raises(ValueError):

        generate_study_sessions([
            {
                "topic": "breadth-first search",
                "classification": "Weak",
                "allocated_minutes": minutes,
            },
        ])
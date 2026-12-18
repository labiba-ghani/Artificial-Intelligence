import pytest

from services.study_activity_service import (
    select_study_activity,
    apply_schedule_progression,
    ACTIVITY_PROGRESSION,
)


CLASSIFICATIONS = [
    "Weak",
    "Developing",
    "Strong",
    "Insufficient Data",
]


@pytest.mark.parametrize("classification", CLASSIFICATIONS)
def test_valid_activity(classification):

    activity = select_study_activity(
        classification,
        duration_minutes=20,
    )

    assert isinstance(activity, str)
    assert activity.strip()


@pytest.mark.parametrize("classification", CLASSIFICATIONS)
def test_five_session_progression(classification):

    activities = [
        select_study_activity(
            classification,
            duration_minutes=20,
            session_index=index,
            total_sessions=5,
        )
        for index in range(5)
    ]

    assert len(set(activities)) == 5

    assert activities == list(
        ACTIVITY_PROGRESSION[classification]
    )


@pytest.mark.parametrize("classification", CLASSIFICATIONS)
def test_short_sessions_have_realistic_activities(classification):

    micro = select_study_activity(
        classification,
        duration_minutes=1,
    )

    short = select_study_activity(
        classification,
        duration_minutes=4,
    )

    regular = select_study_activity(
        classification,
        duration_minutes=20,
    )

    assert len({micro, short, regular}) == 3


def test_insufficient_data_uses_diagnostic_practice():

    activity = select_study_activity(
        "Insufficient Data",
        duration_minutes=20,
    )

    assert "diagnostic" in activity.lower()


def test_two_sessions_cover_start_and_end():

    first = select_study_activity(
        "Weak", 20, 0, 2
    )

    last = select_study_activity(
        "Weak", 20, 1, 2
    )

    assert first == ACTIVITY_PROGRESSION["Weak"][0]
    assert last == ACTIVITY_PROGRESSION["Weak"][-1]


@pytest.mark.parametrize(
    "duration",
    [0, -1, True, 2.5, "10"],
)
def test_invalid_duration(duration):

    with pytest.raises(ValueError):

        select_study_activity("Weak", duration)


@pytest.mark.parametrize(
    "index,total",
    [
        (-1, 5),
        (5, 5),
        (0, 0),
        (True, 5),
        (0, True),
    ],
)
def test_invalid_progression(index, total):

    with pytest.raises(ValueError):

        select_study_activity(
            "Weak", 20, index, total
        )


def test_invalid_classification():

    with pytest.raises(ValueError):

        select_study_activity("Unknown", 20)


def test_empty_schedule():

    assert apply_schedule_progression([]) == []


def test_progression_preserves_original_schedule():

    schedule = [
        {
            "day": day,
            "total_minutes": 20,
            "sessions": [
                {
                    "topic": "breadth-first search",
                    "classification": "Weak",
                    "duration_minutes": 20,
                    "activity": "Original activity",
                },
            ],
        }
        for day in range(1, 6)
    ]

    updated = apply_schedule_progression(schedule)

    assert len(updated) == 5

    assert len({
        day["sessions"][0]["activity"]
        for day in updated
    }) == 5

    for original, modified in zip(schedule, updated):

        assert original["day"] == modified["day"]

        assert (
            original["total_minutes"]
            == modified["total_minutes"]
        )

        assert (
            original["sessions"][0]["duration_minutes"]
            == modified["sessions"][0]["duration_minutes"]
        )

        assert (
            original["sessions"][0]["activity"]
            == "Original activity"
        )
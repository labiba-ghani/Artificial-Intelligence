"""Integration tests for the extended analytics repository."""

import pytest

from contextlib import closing

from database import db_manager
from database import analytics_repository as repository
from services import practice_session_service as practice


@pytest.fixture(autouse=True)
def isolated_database(monkeypatch, tmp_path):
    monkeypatch.setattr(
        db_manager,
        "DATABASE_PATH",
        tmp_path / "analytics_test.db",
    )

    db_manager.initialize_database()


@pytest.fixture
def populated_database():
    db_manager.save_learning_interaction(
        "quiz", "AI", "Historical answer", 1
    )

    db_manager.save_learning_interaction(
        "general_question", "AI", "General answer"
    )

    practice.record_quick_practice_answer(
        "AI", "Quick answer one", 1,
        attempt_id="quick-1",
    )

    practice.record_quick_practice_answer(
        "AI", "Quick answer two", 0,
        attempt_id="quick-2",
    )

    session_id = practice.start_practice_session("CSP", 5)

    for number in range(1, 6):
        practice.record_session_answer(
            session_id,
            number,
            f"Answer {number}",
            int(number != 5),
        )

    abandoned_id = practice.start_practice_session("CSP", 10)

    practice.record_session_answer(
        abandoned_id, 1, "Incorrect answer", 0
    )

    practice.end_practice_session(abandoned_id)

    active_id = practice.start_practice_session("Search", 15)

    return {
        "completed": session_id,
        "abandoned": abandoned_id,
        "active": active_id,
    }


def test_empty_quiz_records():
    assert repository.get_quiz_records() == []


def test_empty_practice_sessions():
    assert repository.get_practice_sessions() == []


@pytest.mark.parametrize(
    "mode, expected",
    [
        ("overall", 9),
        ("quick", 2),
        ("session", 6),
        ("legacy", 1),
    ],
)
def test_mode_filtering(populated_database, mode, expected):
    records = repository.get_quiz_records(mode)

    assert len(records) == expected

    if mode != "overall":
        assert all(
            record["quiz_mode"] == mode
            for record in records
        )


def test_invalid_mode():
    with pytest.raises(ValueError):
        repository.get_quiz_records("invalid")


def test_non_quiz_records_excluded(populated_database):
    records = repository.get_quiz_records()

    assert len(records) == 9

    assert all(
        record["score"] in (0, 1)
        for record in records
    )


def test_records_are_chronological(populated_database):
    records = repository.get_quiz_records()

    ids = [record["id"] for record in records]

    assert ids == sorted(ids)


def test_completed_session_counts(populated_database):
    sessions = repository.get_practice_sessions()

    session = next(
        item for item in sessions
        if item["id"] == populated_database["completed"]
    )

    assert session["status"] == "completed"
    assert session["answered"] == 5
    assert session["correct"] == 4


def test_abandoned_session_counts(populated_database):
    sessions = repository.get_practice_sessions()

    session = next(
        item for item in sessions
        if item["id"] == populated_database["abandoned"]
    )

    assert session["status"] == "abandoned"
    assert session["answered"] == 1
    assert session["correct"] == 0


def test_empty_active_session_included(populated_database):
    sessions = repository.get_practice_sessions()

    session = next(
        item for item in sessions
        if item["id"] == populated_database["active"]
    )

    assert session["status"] == "active"
    assert session["answered"] == 0
    assert session["correct"] == 0


def test_session_history_order(populated_database):
    sessions = repository.get_practice_sessions()

    ids = [session["id"] for session in sessions]

    assert ids == sorted(ids, reverse=True)


def test_analytics_does_not_modify_learning_records(
    populated_database,
):
    def snapshot():
        with closing(
            db_manager.get_database_connection()
        ) as connection:

            history = connection.execute("""
                SELECT * FROM learning_history
                ORDER BY id
            """).fetchall()

            sessions = connection.execute("""
                SELECT * FROM practice_sessions
                ORDER BY id
            """).fetchall()

            return history, sessions

    before = snapshot()

    for mode in repository.SUPPORTED_MODES:
        repository.get_quiz_records(mode)

    repository.get_practice_sessions()

    assert snapshot() == before


def test_mode_totals_reconcile(populated_database):
    overall = repository.get_quiz_records()

    classified = sum(
        len(repository.get_quiz_records(mode))
        for mode in ("quick", "session", "legacy")
    )

    assert len(overall) == classified


def test_analytics_snapshot_reconciles(populated_database):
    snapshot = repository.get_analytics_snapshot()

    assert len(snapshot["quiz_records"]) == 9
    assert len(snapshot["sessions"]) == 3

    session_answers = [
        record for record in snapshot["quiz_records"]
        if record["quiz_mode"] == "session"
    ]

    assert len(session_answers) == sum(
        session["answered"]
        for session in snapshot["sessions"]
    )

    assert sum(
        record["score"] for record in session_answers
    ) == sum(
        session["correct"]
        for session in snapshot["sessions"]
    )

    assert snapshot["activity_counts"]["quiz"] == 9


def test_empty_analytics_snapshot():
    snapshot = repository.get_analytics_snapshot()

    assert snapshot["quiz_records"] == []
    assert snapshot["sessions"] == []
    assert snapshot["activity_counts"] == {}


def test_unified_dashboard(populated_database):
    from services.extended_analytics_service import (
        get_analytics_dashboard,
    )

    dashboard = get_analytics_dashboard()

    assert dashboard["overall"]["summary"]["attempted"] == 9
    assert dashboard["quick"]["summary"]["attempted"] == 2
    assert dashboard["session"]["summary"]["attempted"] == 6

    assert sum(
        item["attempted"]
        for item in dashboard["mode_comparison"]
    ) == 9

    assert dashboard["session"]["session_summary"]["started"] == 3
    assert dashboard["session"]["session_summary"]["completed"] == 1

    assert dashboard["activity"]["total_interactions"] == 10


def test_snapshot_consistency_during_concurrent_write(
    populated_database,
    monkeypatch,
):
    import sqlite3

    with closing(
        sqlite3.connect(db_manager.DATABASE_PATH)
    ) as connection:
        connection.execute("PRAGMA journal_mode=WAL")

    original_connection = db_manager.get_database_connection
    writes = []

    def write_during_snapshot(statement):
        normalized = " ".join(statement.lower().split())

        if (
            normalized.startswith("select p.id")
            and not writes
        ):
            with closing(
                sqlite3.connect(db_manager.DATABASE_PATH)
            ) as writer:
                writer.execute("""
                    INSERT INTO learning_history (
                        interaction_type,
                        topic,
                        content,
                        score,
                        quiz_mode,
                        attempt_id
                    )
                    VALUES (
                        'quiz',
                        'AI',
                        'Concurrent answer',
                        1,
                        'quick',
                        'concurrent-test'
                    )
                """)

                writer.commit()

            writes.append(True)

    def instrumented_connection():
        connection = original_connection()
        connection.set_trace_callback(write_during_snapshot)
        return connection

    monkeypatch.setattr(
        db_manager,
        "get_database_connection",
        instrumented_connection,
    )

    snapshot = repository.get_analytics_snapshot()

    assert writes == [True]

    assert len(snapshot["quiz_records"]) == 9
    assert snapshot["activity_counts"]["quiz"] == 9

    monkeypatch.setattr(
        db_manager,
        "get_database_connection",
        original_connection,
    )

    latest = repository.get_analytics_snapshot()

    assert len(latest["quiz_records"]) == 10
    assert latest["activity_counts"]["quiz"] == 10


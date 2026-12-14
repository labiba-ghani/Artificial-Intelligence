"""Database tests for persistent practice sessions."""

from contextlib import closing

import pytest

from database import db_manager
from database import practice_session_repository as repository


@pytest.fixture(autouse=True)
def isolated_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db_manager,
        "DATABASE_PATH",
        tmp_path / "practice_test.db",
    )

    db_manager.initialize_database()


def test_create_session():
    session_id = repository.create_session("AI", 5)

    session = repository.get_session(session_id)

    assert session["topic"] == "AI"
    assert session["total_questions"] == 5
    assert session["status"] == "active"
    assert session["answered"] == 0
    assert session["correct"] == 0


def test_missing_session():
    assert repository.get_session(999) is None


def test_save_session_answer():
    session_id = repository.create_session("AI", 5)

    record_id = repository.save_session_answer(
        session_id, 1, "Correct answer", 1
    )

    assert record_id > 0

    session = repository.get_session(session_id)

    assert session["answered"] == 1
    assert session["correct"] == 1


def test_incorrect_answer():
    session_id = repository.create_session("AI", 5)

    repository.save_session_answer(
        session_id, 1, "Incorrect answer", 0
    )

    session = repository.get_session(session_id)

    assert session["answered"] == 1
    assert session["correct"] == 0


def test_duplicate_answer_rejected():
    session_id = repository.create_session("AI", 5)

    repository.save_session_answer(
        session_id, 1, "Answer", 1
    )

    with pytest.raises(ValueError):
        repository.save_session_answer(
            session_id, 1, "Duplicate", 1
        )

    assert repository.get_session(session_id)["answered"] == 1


def test_skipped_question_rejected():
    session_id = repository.create_session("AI", 5)

    with pytest.raises(ValueError):
        repository.save_session_answer(
            session_id, 2, "Skipped answer", 1
        )

    assert repository.get_session(session_id)["answered"] == 0


def test_unknown_session_answer_rejected():
    with pytest.raises(ValueError):
        repository.save_session_answer(
            999, 1, "Answer", 1
        )


@pytest.mark.parametrize("length", [5, 10, 15, 20])
def test_automatic_completion(length):
    session_id = repository.create_session("AI", length)

    for number in range(1, length + 1):
        repository.save_session_answer(
            session_id,
            number,
            f"Answer {number}",
            number % 2,
        )

    session = repository.get_session(session_id)

    assert session["status"] == "completed"
    assert session["answered"] == length
    assert session["correct"] == length // 2 + length % 2
    assert session["completed_at"] is not None


def test_completed_session_rejects_answers():
    session_id = repository.create_session("AI", 5)

    for number in range(1, 6):
        repository.save_session_answer(
            session_id, number, "Answer", 1
        )

    with pytest.raises(ValueError):
        repository.save_session_answer(
            session_id, 6, "Extra answer", 1
        )


def test_abandonment_preserves_answers():
    session_id = repository.create_session("AI", 5)

    repository.save_session_answer(
        session_id, 1, "Answer", 1
    )

    assert repository.abandon_session(session_id) is True

    session = repository.get_session(session_id)

    assert session["status"] == "abandoned"
    assert session["answered"] == 1
    assert session["correct"] == 1


def test_abandoned_session_rejects_answers():
    session_id = repository.create_session("AI", 5)

    repository.abandon_session(session_id)

    with pytest.raises(ValueError):
        repository.save_session_answer(
            session_id, 1, "Answer", 1
        )


def test_repeated_abandonment():
    session_id = repository.create_session("AI", 5)

    assert repository.abandon_session(session_id) is True
    assert repository.abandon_session(session_id) is False


def test_completed_session_cannot_be_abandoned():
    session_id = repository.create_session("AI", 5)

    for number in range(1, 6):
        repository.save_session_answer(
            session_id, number, "Answer", 1
        )

    assert repository.abandon_session(session_id) is False

    assert repository.get_session(
        session_id
    )["status"] == "completed"


def test_quick_practice_classification():
    record_id = repository.save_quick_practice_answer(
        "AI", "Answer", 1
    )

    with closing(
        db_manager.get_database_connection()
    ) as connection:
        record = connection.execute("""
            SELECT quiz_mode,
                   practice_session_id,
                   question_number
            FROM learning_history
            WHERE id = ?
        """, (record_id,)).fetchone()

    assert record == ("quick", None, None)


def test_session_answer_classification():
    session_id = repository.create_session("AI", 5)

    record_id = repository.save_session_answer(
        session_id, 1, "Answer", 1
    )

    with closing(
        db_manager.get_database_connection()
    ) as connection:
        record = connection.execute("""
            SELECT quiz_mode,
                   practice_session_id,
                   question_number
            FROM learning_history
            WHERE id = ?
        """, (record_id,)).fetchone()

    assert record == ("session", session_id, 1)


def test_existing_analytics_includes_both_modes():
    repository.save_quick_practice_answer(
        "AI", "Quick answer", 1
    )

    session_id = repository.create_session("AI", 5)

    repository.save_session_answer(
        session_id, 1, "Session answer", 0
    )

    records = db_manager.get_all_quiz_records()

    assert len(records) == 2
    assert sum(record["score"] for record in records) == 1


def test_sessions_are_independent():
    first = repository.create_session("AI", 5)
    second = repository.create_session("DBMS", 10)

    repository.save_session_answer(
        first, 1, "Answer", 1
    )

    assert repository.get_session(first)["answered"] == 1
    assert repository.get_session(second)["answered"] == 0


def test_database_integrity():
    with closing(
        db_manager.get_database_connection()
    ) as connection:
        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall() == []


def test_identical_session_answer_retry():
    session_id = repository.create_session("AI", 5)

    first = repository.save_session_answer(
        session_id, 1, "Answer", 1
    )

    second = repository.save_session_answer(
        session_id, 1, "Answer", 1
    )

    assert first == second
    assert repository.get_session(session_id)["answered"] == 1


def test_final_answer_retry_after_completion():
    session_id = repository.create_session("AI", 5)

    for number in range(1, 6):
        record_id = repository.save_session_answer(
            session_id, number, "Answer", 1
        )

    repeated_id = repository.save_session_answer(
        session_id, 5, "Answer", 1
    )

    assert repeated_id == record_id

    session = repository.get_session(session_id)

    assert session["answered"] == 5
    assert session["status"] == "completed"


def test_quick_practice_retry():
    first = repository.save_quick_practice_answer(
        "AI", "Answer", 1, attempt_id="attempt-001"
    )

    second = repository.save_quick_practice_answer(
        "AI", "Answer", 1, attempt_id="attempt-001"
    )

    assert first == second
    assert len(db_manager.get_all_quiz_records()) == 1


def test_conflicting_quick_practice_retry():
    repository.save_quick_practice_answer(
        "AI", "Answer", 1, attempt_id="attempt-001"
    )

    with pytest.raises(ValueError):
        repository.save_quick_practice_answer(
            "AI", "Different answer", 0,
            attempt_id="attempt-001"
        )

    assert len(db_manager.get_all_quiz_records()) == 1


def test_independent_quick_practice_attempts():
    first = repository.save_quick_practice_answer(
        "AI", "Answer", 1, attempt_id="attempt-001"
    )

    second = repository.save_quick_practice_answer(
        "AI", "Answer", 1, attempt_id="attempt-002"
    )

    assert first != second
    assert len(db_manager.get_all_quiz_records()) == 2


@pytest.mark.parametrize("score", [-1, 2, True, None])
def test_repository_rejects_invalid_scores(score):
    session_id = repository.create_session("AI", 5)

    with pytest.raises(ValueError):
        repository.save_session_answer(
            session_id, 1, "Answer", score
        )

    with pytest.raises(ValueError):
        repository.save_quick_practice_answer(
            "AI", "Answer", score
        )

    assert db_manager.get_all_quiz_records() == []


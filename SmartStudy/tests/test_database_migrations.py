"""Regression tests for SmartStudy database migrations."""

import sqlite3
from contextlib import closing

import pytest

from database.migrations import (
    SCHEMA_VERSION,
    migrate_database,
)


@pytest.fixture
def legacy_database(tmp_path):
    path = tmp_path / "legacy.db"

    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE learning_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interaction_type TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    content TEXT NOT NULL,
                    score INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.executemany("""
                INSERT INTO learning_history (
                    interaction_type,
                    topic,
                    content,
                    score
                )
                VALUES (?, ?, ?, ?)
            """, [
                ("quiz", "A* Search", "Correct answer", 1),
                ("quiz", "CSP", "Incorrect answer", 0),
                ("general_question", "AI", "Explanation", None),
                ("document_question", "DBMS", "Answer", None),
            ])

    return path


def test_fresh_database_migration(tmp_path):
    path = tmp_path / "fresh.db"

    migrate_database(path)

    with closing(sqlite3.connect(path)) as connection:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

        assert "learning_history" in tables
        assert "practice_sessions" in tables

        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        assert version == SCHEMA_VERSION


def test_existing_records_are_preserved(legacy_database):
    with closing(sqlite3.connect(legacy_database)) as connection:
        before = connection.execute("""
            SELECT id, interaction_type, topic,
                   content, score, created_at
            FROM learning_history
            ORDER BY id
        """).fetchall()

    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        after = connection.execute("""
            SELECT id, interaction_type, topic,
                   content, score, created_at
            FROM learning_history
            ORDER BY id
        """).fetchall()

    assert before == after
    assert len(after) == 4


def test_new_columns_exist(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        columns = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(learning_history)"
            )
        }

    assert {
        "quiz_mode",
        "practice_session_id",
        "question_number",
    }.issubset(columns)


def test_historical_quizzes_classified_as_legacy(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        records = connection.execute("""
            SELECT quiz_mode
            FROM learning_history
            WHERE interaction_type = 'quiz'
        """).fetchall()

    assert records == [("legacy",), ("legacy",)]


def test_non_quiz_records_remain_unclassified(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        records = connection.execute("""
            SELECT quiz_mode, practice_session_id, question_number
            FROM learning_history
            WHERE interaction_type != 'quiz'
        """).fetchall()

    assert records == [
        (None, None, None),
        (None, None, None),
    ]


def test_migration_is_idempotent(legacy_database):
    migrate_database(legacy_database)
    migrate_database(legacy_database)
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM learning_history"
        ).fetchone()[0]

    assert count == 4


@pytest.mark.parametrize("length", [5, 10, 15, 20])
def test_supported_session_lengths(legacy_database, length):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        with connection:
            connection.execute("""
                INSERT INTO practice_sessions (
                    topic, total_questions
                )
                VALUES (?, ?)
            """, ("Artificial Intelligence", length))

        record = connection.execute("""
            SELECT total_questions, status
            FROM practice_sessions
        """).fetchone()

    assert record == (length, "active")


@pytest.mark.parametrize("length", [0, -1, 3, 25])
def test_invalid_session_lengths_rejected(legacy_database, length):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                INSERT INTO practice_sessions (
                    topic, total_questions
                )
                VALUES (?, ?)
            """, ("AI", length))


def test_invalid_session_status_rejected(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                INSERT INTO practice_sessions (
                    topic, total_questions, status
                )
                VALUES ('AI', 5, 'invalid')
            """)


def test_invalid_quiz_mode_rejected(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                UPDATE learning_history
                SET quiz_mode = 'invalid'
                WHERE id = 1
            """)


def test_invalid_session_reference_rejected(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                UPDATE learning_history
                SET practice_session_id = 999
                WHERE id = 1
            """)


def test_duplicate_session_question_rejected(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        with connection:
            cursor = connection.execute("""
                INSERT INTO practice_sessions (
                    topic, total_questions
                )
                VALUES ('AI', 5)
            """)

            session_id = cursor.lastrowid

            connection.execute("""
                UPDATE learning_history
                SET quiz_mode = 'session',
                    practice_session_id = ?,
                    question_number = 1
                WHERE id = 1
            """, (session_id,))

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                UPDATE learning_history
                SET quiz_mode = 'session',
                    practice_session_id = ?,
                    question_number = 1
                WHERE id = 2
            """, (session_id,))


def test_invalid_question_number_rejected(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute("""
                UPDATE learning_history
                SET question_number = 0
                WHERE id = 1
            """)


def test_future_schema_version_rejected(legacy_database):
    with closing(sqlite3.connect(legacy_database)) as connection:
        connection.execute("PRAGMA user_version = 999")

    with pytest.raises(RuntimeError):
        migrate_database(legacy_database)


def test_failed_migration_rolls_back(tmp_path):
    path = tmp_path / "invalid.db"

    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute("""
                CREATE TABLE learning_history (
                    id INTEGER PRIMARY KEY
                )
            """)

    with pytest.raises(sqlite3.OperationalError):
        migrate_database(path)

    with closing(sqlite3.connect(path)) as connection:
        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        columns = [
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(learning_history)"
            )
        ]

        session_table = connection.execute("""
            SELECT name FROM sqlite_master
            WHERE name = 'practice_sessions'
        """).fetchone()

    assert version == 0
    assert columns == ["id"]
    assert session_table is None


def test_database_integrity(legacy_database):
    migrate_database(legacy_database)

    with closing(sqlite3.connect(legacy_database)) as connection:
        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert violations == []

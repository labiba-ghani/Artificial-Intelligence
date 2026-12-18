"""Regression tests for database initialization efficiency."""

import sqlite3

import pytest

from database.migrations import (
    migrate_database,
    SCHEMA_VERSION,
)


def test_current_schema_avoids_write_transaction(tmp_path):

    path = tmp_path / "performance.db"

    migrate_database(path)

    # Hold a separate write reservation.
    # Current-schema initialization should not need one.
    connection = sqlite3.connect(path)

    try:

        connection.execute("BEGIN IMMEDIATE")

        migrate_database(path)

        assert connection.in_transaction

    finally:

        connection.rollback()
        connection.close()


def test_new_database_still_migrates(tmp_path):

    path = tmp_path / "new.db"

    migrate_database(path)

    with sqlite3.connect(path) as connection:

        version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        tables = {
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            )
        }

    assert version == SCHEMA_VERSION

    assert {
        "learning_history",
        "practice_sessions",
        "documents",
    }.issubset(tables)


def test_future_schema_rejected(tmp_path):

    path = tmp_path / "future.db"

    with sqlite3.connect(path) as connection:

        connection.execute(
            f"PRAGMA user_version = {SCHEMA_VERSION + 1}"
        )

    with pytest.raises(
        RuntimeError,
        match="newer than supported",
    ):

        migrate_database(path)


def test_repeated_initialization_preserves_records(tmp_path):

    path = tmp_path / "existing.db"

    migrate_database(path)

    with sqlite3.connect(path) as connection:

        connection.execute(
            """
            INSERT INTO learning_history (
                interaction_type,
                topic,
                content
            )
            VALUES (?, ?, ?)
            """,
            (
                "general_question",
                "Artificial Intelligence",
                "Explain BFS.",
            ),
        )

    for _ in range(10):
        migrate_database(path)

    with sqlite3.connect(path) as connection:

        count = connection.execute(
            "SELECT COUNT(*) FROM learning_history"
        ).fetchone()[0]

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert count == 1
    assert integrity == "ok"
    assert violations == []
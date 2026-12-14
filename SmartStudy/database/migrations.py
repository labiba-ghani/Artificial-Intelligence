"""Versioned, non-destructive SmartStudy database migrations."""

import sqlite3
from contextlib import closing

SCHEMA_VERSION = 2


def migrate_database(database_path):
    """Upgrade the learning history schema atomically."""

    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        try:
            connection.execute("BEGIN IMMEDIATE")

            version = connection.execute(
                "PRAGMA user_version"
            ).fetchone()[0]

            if version > SCHEMA_VERSION:
                raise RuntimeError(
                    "Database schema is newer than supported."
                )

            if version == SCHEMA_VERSION:
                connection.commit()
                return

            connection.execute("""
                CREATE TABLE IF NOT EXISTS learning_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interaction_type TEXT NOT NULL,
                    topic TEXT NOT NULL,
                    content TEXT NOT NULL,
                    score INTEGER,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS practice_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic TEXT NOT NULL
                        CHECK (length(trim(topic)) > 0),
                    total_questions INTEGER NOT NULL
                        CHECK (total_questions IN (5, 10, 15, 20)),
                    status TEXT NOT NULL DEFAULT 'active'
                        CHECK (
                            status IN (
                                'active',
                                'completed',
                                'abandoned'
                            )
                        ),
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,
                    completed_at TEXT
                )
            """)

            columns = {
                row[1]
                for row in connection.execute(
                    "PRAGMA table_info(learning_history)"
                )
            }

            if "quiz_mode" not in columns:
                connection.execute("""
                    ALTER TABLE learning_history
                    ADD COLUMN quiz_mode TEXT
                    CHECK (
                        quiz_mode IN ('legacy', 'quick', 'session')
                    )
                """)

            if "practice_session_id" not in columns:
                connection.execute("""
                    ALTER TABLE learning_history
                    ADD COLUMN practice_session_id INTEGER
                    REFERENCES practice_sessions(id)
                    ON DELETE RESTRICT
                """)

            if "question_number" not in columns:
                connection.execute("""
                    ALTER TABLE learning_history
                    ADD COLUMN question_number INTEGER
                    CHECK (question_number > 0)
                """)

            connection.execute("""
                UPDATE learning_history
                SET quiz_mode = 'legacy'
                WHERE interaction_type = 'quiz'
                  AND quiz_mode IS NULL
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_learning_history_quiz_mode
                ON learning_history(quiz_mode)
            """)

            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                    idx_learning_history_session_question
                ON learning_history(
                    practice_session_id,
                    question_number
                )
                WHERE practice_session_id IS NOT NULL
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_practice_sessions_status
                ON practice_sessions(status)
            """)

            violations = connection.execute(
                "PRAGMA foreign_key_check"
            ).fetchall()

            if violations:
                raise sqlite3.IntegrityError(
                    "Foreign key validation failed."
                )

            if "attempt_id" not in columns:
                connection.execute("""
                    ALTER TABLE learning_history
                    ADD COLUMN attempt_id TEXT
                """)

            connection.execute("""
                CREATE UNIQUE INDEX IF NOT EXISTS
                    idx_learning_history_attempt_id
                ON learning_history(attempt_id)
                WHERE attempt_id IS NOT NULL
            """)

            connection.execute("PRAGMA user_version = 2")
            connection.commit()

        except Exception:
            connection.rollback()
            raise


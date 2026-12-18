"""Versioned, non-destructive SmartStudy database migrations."""

import sqlite3
from contextlib import closing

SCHEMA_VERSION = 3


def migrate_database(database_path):
    """Upgrade the learning history schema atomically."""

    with closing(sqlite3.connect(database_path)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")

        # Avoid acquiring a write transaction when the
        # database already uses the supported schema.
        current_version = connection.execute(
            "PRAGMA user_version"
        ).fetchone()[0]

        if current_version > SCHEMA_VERSION:
            raise RuntimeError(
                "Database schema is newer than supported."
            )

        if current_version == SCHEMA_VERSION:
            return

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
                        # Phase 14A: Persistent document library
            connection.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    file_id TEXT PRIMARY KEY NOT NULL
                        CHECK (length(file_id) = 64),

                    filename TEXT NOT NULL
                        CHECK (length(trim(filename)) > 0),

                    pdf_bytes BLOB NOT NULL,

                    file_size INTEGER NOT NULL
                        CHECK (
                            file_size > 0
                            AND file_size <= 104857600
                            AND file_size = length(pdf_bytes)
                        ),

                    page_count INTEGER NOT NULL
                        CHECK (page_count >= 0),

                    chunk_count INTEGER NOT NULL
                        CHECK (chunk_count >= 0),

                    has_text INTEGER NOT NULL
                        CHECK (has_text IN (0, 1)),

                    pdf_data_json TEXT NOT NULL,

                    chunks_json TEXT NOT NULL,

                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS
                    idx_documents_created_at
                ON documents(created_at)
            """)

            connection.execute("PRAGMA user_version = 3")
            connection.commit()

        except Exception:
            connection.rollback()
            raise


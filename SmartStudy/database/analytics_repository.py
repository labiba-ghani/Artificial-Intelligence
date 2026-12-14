"""Read-only database operations for extended learning analytics."""

from contextlib import closing

import sqlite3

from database import db_manager


SUPPORTED_MODES = ("overall", "quick", "session", "legacy")


def get_quiz_records(mode="overall"):
    """Retrieve valid quiz answers for the selected practice mode."""

    if mode not in SUPPORTED_MODES:
        raise ValueError("Unsupported analytics mode.")

    db_manager.initialize_database()

    query = """
        SELECT id,
               topic,
               score,
               created_at,
               COALESCE(quiz_mode, 'legacy') AS quiz_mode,
               practice_session_id,
               question_number
        FROM learning_history
        WHERE interaction_type = 'quiz'
          AND score IN (0, 1)
    """

    parameters = []

    if mode != "overall":
        query += """
            AND COALESCE(quiz_mode, 'legacy') = ?
        """

        parameters.append(mode)

    query += " ORDER BY id ASC"

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute(
            query,
            parameters,
        ).fetchall()

        return [dict(row) for row in rows]


def get_practice_sessions():
    """Retrieve session metadata and persisted answer counts."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        rows = connection.execute("""
            SELECT p.id,
                   p.topic,
                   p.total_questions,
                   p.status,
                   p.created_at,
                   p.completed_at,
                   COUNT(h.id) AS answered,
                   COALESCE(SUM(h.score), 0) AS correct
            FROM practice_sessions p
            LEFT JOIN learning_history h
                ON h.practice_session_id = p.id
               AND h.interaction_type = 'quiz'
               AND h.quiz_mode = 'session'
               AND h.score IN (0, 1)
            GROUP BY p.id
            ORDER BY p.id DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_analytics_snapshot():
    """Retrieve analytics data within one SQLite read transaction."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        try:
            connection.execute("BEGIN")

            quiz_records = connection.execute("""
                SELECT id,
                       topic,
                       score,
                       created_at,
                       COALESCE(quiz_mode, 'legacy') AS quiz_mode,
                       practice_session_id,
                       question_number
                FROM learning_history
                WHERE interaction_type = 'quiz'
                  AND score IN (0, 1)
                ORDER BY id ASC
            """).fetchall()

            sessions = connection.execute("""
                SELECT p.id,
                       p.topic,
                       p.total_questions,
                       p.status,
                       p.created_at,
                       p.completed_at,
                       COUNT(h.id) AS answered,
                       COALESCE(SUM(h.score), 0) AS correct
                FROM practice_sessions p
                LEFT JOIN learning_history h
                    ON h.practice_session_id = p.id
                   AND h.interaction_type = 'quiz'
                   AND h.quiz_mode = 'session'
                   AND h.score IN (0, 1)
                GROUP BY p.id
                ORDER BY p.id DESC
            """).fetchall()

            activity_rows = connection.execute("""
                SELECT interaction_type,
                       COUNT(*) AS total
                FROM learning_history
                GROUP BY interaction_type
            """).fetchall()

            snapshot = {
                "quiz_records": [
                    dict(row) for row in quiz_records
                ],
                "sessions": [
                    dict(row) for row in sessions
                ],
                "activity_counts": {
                    row["interaction_type"]: row["total"]
                    for row in activity_rows
                },
            }

            connection.commit()

            return snapshot

        except Exception:
            connection.rollback()
            raise

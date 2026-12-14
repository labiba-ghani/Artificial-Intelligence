"""Persistent storage for SmartStudy practice sessions."""

import sqlite3
from contextlib import closing

from database import db_manager


def create_session(topic, total_questions):
    """Create a persistent practice session."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            cursor = connection.execute("""
                INSERT INTO practice_sessions (
                    topic, total_questions
                )
                VALUES (?, ?)
            """, (topic, total_questions))

            return cursor.lastrowid


def get_session(session_id):
    """Retrieve session metadata and calculated performance."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        record = connection.execute("""
            SELECT
                p.id,
                p.topic,
                p.total_questions,
                p.status,
                p.created_at,
                p.completed_at,
                COUNT(h.id) AS answered,
                COALESCE(SUM(h.score), 0) AS correct
            FROM practice_sessions AS p
            LEFT JOIN learning_history AS h
                ON h.practice_session_id = p.id
                AND h.interaction_type = 'quiz'
                AND h.quiz_mode = 'session'
            WHERE p.id = ?
            GROUP BY p.id
        """, (session_id,)).fetchone()

        return dict(record) if record is not None else None


def save_session_answer(
    session_id,
    question_number,
    content,
    score
):
    """Save an answer and update session status atomically."""

    if type(score) is not int or score not in (0, 1):
        raise ValueError("Invalid quiz score.")

    if type(question_number) is not int or question_number <= 0:
        raise ValueError("Invalid question number.")

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            session = connection.execute("""
                SELECT topic, total_questions, status
                FROM practice_sessions
                WHERE id = ?
            """, (session_id,)).fetchone()

            if session is None:
                raise ValueError("Practice session not found.")

            topic, total_questions, status = session

            existing = connection.execute("""
                SELECT id, content, score
                FROM learning_history
                WHERE practice_session_id = ?
                  AND question_number = ?
                  AND quiz_mode = 'session'
            """, (session_id, question_number)).fetchone()

            if existing is not None:
                if existing[1:] == (content, score):
                    return existing[0]

                raise ValueError(
                    "Conflicting answer for an existing question."
                )

            if status != "active":
                raise ValueError("Practice session is not active.")

            answered = connection.execute("""
                SELECT COUNT(*)
                FROM learning_history
                WHERE practice_session_id = ?
                  AND quiz_mode = 'session'
            """, (session_id,)).fetchone()[0]

            if question_number != answered + 1:
                raise ValueError(
                    "Question number is duplicate or out of sequence."
                )

            if question_number > total_questions:
                raise ValueError("Session question limit exceeded.")

            cursor = connection.execute("""
                INSERT INTO learning_history (
                    interaction_type,
                    topic,
                    content,
                    score,
                    quiz_mode,
                    practice_session_id,
                    question_number
                )
                VALUES ('quiz', ?, ?, ?, 'session', ?, ?)
            """, (
                topic,
                content,
                score,
                session_id,
                question_number,
            ))

            record_id = cursor.lastrowid

            if question_number == total_questions:
                connection.execute("""
                    UPDATE practice_sessions
                    SET status = 'completed',
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (session_id,))

            return record_id


def abandon_session(session_id):
    """End an active session without deleting its answers."""

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            cursor = connection.execute("""
                UPDATE practice_sessions
                SET status = 'abandoned'
                WHERE id = ?
                  AND status = 'active'
            """, (session_id,))

            return cursor.rowcount == 1


def save_quick_practice_answer(
    topic,
    content,
    score,
    attempt_id=None,
):
    """Persist a Quick Practice answer safely."""

    if type(score) is not int or score not in (0, 1):
        raise ValueError("Invalid quiz score.")

    if attempt_id is not None:
        if not isinstance(attempt_id, str) or not attempt_id.strip():
            raise ValueError("Invalid attempt identifier.")

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")

            if attempt_id is not None:
                existing = connection.execute("""
                    SELECT id, topic, content, score, quiz_mode
                    FROM learning_history
                    WHERE attempt_id = ?
                """, (attempt_id,)).fetchone()

                if existing is not None:
                    if existing[1:] == (
                        topic, content, score, "quick"
                    ):
                        return existing[0]

                    raise ValueError(
                        "Conflicting result for an existing attempt."
                    )

            cursor = connection.execute("""
                INSERT INTO learning_history (
                    interaction_type,
                    topic,
                    content,
                    score,
                    quiz_mode,
                    attempt_id
                )
                VALUES ('quiz', ?, ?, ?, 'quick', ?)
            """, (topic, content, score, attempt_id))

            return cursor.lastrowid

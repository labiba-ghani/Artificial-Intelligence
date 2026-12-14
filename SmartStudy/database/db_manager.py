
import sqlite3
from contextlib import closing
from pathlib import Path

from database.migrations import migrate_database


# Store the database inside the SmartStudy/database folder.
DATABASE_PATH = Path(__file__).resolve().parent / "smartstudy.db"


def get_database_connection():
    """Open a SQLite connection with foreign key enforcement."""

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")
    except Exception:
        connection.close()
        raise

    return connection


def initialize_database():
    """Create or upgrade the SmartStudy database."""

    migrate_database(DATABASE_PATH)


def save_learning_interaction(
    interaction_type,
    topic,
    content,
    score=None
):
    """
    Save a learning interaction to the SQLite database.

    Returns the ID of the newly created record.
    """

    initialize_database()

    with closing(get_database_connection()) as connection:
        with connection:
            cursor = connection.execute(
                """
                INSERT INTO learning_history (
                    interaction_type,
                    topic,
                    content,
                    score
                )
                VALUES (?, ?, ?, ?)
                """,
                (interaction_type, topic, content, score)
            )

            record_id = cursor.lastrowid

        return record_id


def get_learning_history(limit=10):
    """
    Retrieve the most recent learning interactions.

    Returns a list of dictionaries.
    """

    initialize_database()

    with closing(get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            """
            SELECT
                id,
                interaction_type,
                topic,
                content,
                score,
                created_at
            FROM learning_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )

        records = cursor.fetchall()

        return [dict(record) for record in records]


def get_all_quiz_records():
    """
    Retrieve all completed quiz interactions.

    Returns a list of dictionaries containing
    quiz topics, scores, and timestamps.
    """

    initialize_database()

    with closing(get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            """
            SELECT
                id,
                interaction_type,
                topic,
                score,
                created_at
            FROM learning_history
            WHERE interaction_type = ?
              AND score IN (0, 1)
            ORDER BY id ASC
            """,
            ("quiz",)
        )

        records = cursor.fetchall()

        return [dict(record) for record in records]


def get_learning_activity_counts():
    """
    Count saved learning interactions by type.

    Returns a dictionary containing the number
    of general questions, document questions,
    and completed quizzes.
    """

    initialize_database()

    with closing(get_database_connection()) as connection:
        cursor = connection.execute(
            """
            SELECT interaction_type, COUNT(*) AS total
            FROM learning_history
            GROUP BY interaction_type
            """
        )

        counts = {
            "general_question": 0,
            "document_question": 0,
            "quiz": 0,
        }

        for interaction_type, total in cursor.fetchall():
            if interaction_type in counts:
                counts[interaction_type] = total

        return counts


def get_quiz_topic_performance():
    """
    Retrieve quiz performance grouped by normalized topic.

    Only completed quizzes with valid scores
    are included in the calculation.
    """
    initialize_database()

    with closing(get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        cursor = connection.execute(
            """
            WITH normalized_quizzes AS (
                SELECT
                    CASE
                        WHEN LOWER(TRIM(topic)) IN (
                            'primary key',
                            'primary keys'
                        )
                        THEN 'primary keys'
                        ELSE LOWER(TRIM(topic))
                    END AS normalized_topic,
                    score
                FROM learning_history
                WHERE interaction_type = ?
                  AND score IN (0, 1)
                  AND TRIM(topic) != ''
            )
            SELECT
                normalized_topic AS topic,
                COUNT(*) AS total_quizzes,
                SUM(score) AS correct_answers
            FROM normalized_quizzes
            GROUP BY normalized_topic
            ORDER BY normalized_topic
            """,
            ("quiz",),
        )

        return [
            dict(record)
            for record in cursor.fetchall()
        ]



if __name__ == "__main__":
    initialize_database()

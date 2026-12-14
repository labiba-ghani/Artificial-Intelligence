"""Database queries for the Learning Scrapbook."""

from contextlib import closing
import sqlite3

from database import db_manager


def get_history_snapshot(
    query="",
    interaction_type="all",
    quiz_mode="all",
    sort="newest",
    page=1,
    page_size=10,
):
    """Retrieve consistent history counts and paginated records."""

    if interaction_type not in (
        "all", "general_question", "document_question", "quiz"
    ):
        raise ValueError("Unsupported interaction type.")

    if quiz_mode not in ("all", "legacy", "quick", "session"):
        raise ValueError("Unsupported quiz mode.")

    if sort not in ("newest", "oldest"):
        raise ValueError("Unsupported sort order.")

    if type(page) is not int or page < 1:
        raise ValueError("Invalid page.")

    if type(page_size) is not int or not 1 <= page_size <= 50:
        raise ValueError("Invalid page size.")

    if not isinstance(query, str) or len(query) > 200:
        raise ValueError("Invalid search query.")

    conditions = []
    parameters = []

    if interaction_type != "all":
        conditions.append("interaction_type = ?")
        parameters.append(interaction_type)

    if quiz_mode != "all":
        conditions.append("interaction_type = 'quiz'")
        conditions.append("COALESCE(quiz_mode, 'legacy') = ?")
        parameters.append(quiz_mode)

    if query.strip():
        conditions.append("""
            (
                instr(casefold(topic), ?) > 0
                OR instr(casefold(content), ?) > 0
            )
        """)

        term = query.strip().casefold()
        parameters.extend([term, term])

    where = (
        " WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    order = "DESC" if sort == "newest" else "ASC"

    db_manager.initialize_database()

    with closing(db_manager.get_database_connection()) as connection:
        connection.row_factory = sqlite3.Row

        connection.create_function(
            "casefold",
            1,
            lambda value: (value or "").casefold(),
            deterministic=True,
        )

        with connection:
            connection.execute("BEGIN")

            counts = {
                "general_question": 0,
                "document_question": 0,
                "quiz": 0,
            }

            for row in connection.execute("""
                SELECT interaction_type, COUNT(*) AS total
                FROM learning_history
                GROUP BY interaction_type
            """):
                counts[row["interaction_type"]] = row["total"]

            matched = connection.execute(
                "SELECT COUNT(*) FROM learning_history" + where,
                parameters,
            ).fetchone()[0]

            page_count = max(
                1, (matched + page_size - 1) // page_size
            )

            current_page = min(page, page_count)
            offset = (current_page - 1) * page_size

            rows = connection.execute(
                """
                SELECT id,
                       interaction_type,
                       topic,
                       content,
                       score,
                       created_at,
                       quiz_mode,
                       practice_session_id,
                       question_number
                FROM learning_history
                """
                + where
                + f" ORDER BY id {order} LIMIT ? OFFSET ?",
                [*parameters, page_size, offset],
            ).fetchall()

            return {
                "counts": counts,
                "total": sum(counts.values()),
                "matched": matched,
                "page": current_page,
                "page_count": page_count,
                "page_size": page_size,
                "records": [dict(row) for row in rows],
            }

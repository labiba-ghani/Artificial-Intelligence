"""Tests for paginated learning history database queries."""

import pytest

from database import db_manager, history_repository


@pytest.fixture
def history_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db_manager,
        "DATABASE_PATH",
        tmp_path / "history.db",
    )

    records = [
        ("general_question", "A* Search", "Heuristic search", None),
        ("document_question", "CSP", "Backtracking explanation", None),
        ("quiz", "CSP", "Correct answer", 1),
        ("quiz", "Primary Key", "Incorrect answer", 0),
        ("general_question", "Python", "100% useful_understanding", None),
        ("general_question", "Unicode", "Straße example", None),
    ]

    for record in records:
        db_manager.save_learning_interaction(*record)

    with db_manager.get_database_connection() as connection:
        connection.execute("""
            UPDATE learning_history
            SET quiz_mode = 'quick'
            WHERE id = 3
        """)

        connection.execute("""
            UPDATE learning_history
            SET quiz_mode = 'legacy'
            WHERE id = 4
        """)

    return db_manager.DATABASE_PATH


def test_history_counts(history_database):
    result = history_repository.get_history_snapshot()

    assert result["total"] == 6
    assert result["matched"] == 6
    assert result["counts"] == {
        "general_question": 3,
        "document_question": 1,
        "quiz": 2,
    }


def test_newest_first(history_database):
    result = history_repository.get_history_snapshot()
    assert [r["id"] for r in result["records"]] == [6, 5, 4, 3, 2, 1]


def test_oldest_first(history_database):
    result = history_repository.get_history_snapshot(sort="oldest")
    assert [r["id"] for r in result["records"]] == [1, 2, 3, 4, 5, 6]


def test_search_topic(history_database):
    result = history_repository.get_history_snapshot(query="csp")
    assert result["matched"] == 2


def test_search_content(history_database):
    result = history_repository.get_history_snapshot(query="BACKTRACKING")
    assert result["matched"] == 1
    assert result["records"][0]["topic"] == "CSP"


def test_unicode_search(history_database):
    result = history_repository.get_history_snapshot(query="STRASSE")
    assert result["matched"] == 1


@pytest.mark.parametrize("query", ["%", "_"])
def test_literal_search(history_database, query):
    result = history_repository.get_history_snapshot(query=query)
    assert result["matched"] == 1
    assert result["records"][0]["topic"] == "Python"


def test_sql_injection_is_literal(history_database):
    result = history_repository.get_history_snapshot(
        query="' OR 1=1 --"
    )
    assert result["matched"] == 0
    assert result["total"] == 6


def test_interaction_filter(history_database):
    result = history_repository.get_history_snapshot(
        interaction_type="quiz"
    )
    assert result["matched"] == 2
    assert result["total"] == 6


@pytest.mark.parametrize(
    "mode, expected",
    [("quick", 1), ("legacy", 1), ("session", 0)],
)
def test_quiz_mode_filter(history_database, mode, expected):
    result = history_repository.get_history_snapshot(
        interaction_type="quiz",
        quiz_mode=mode,
    )
    assert result["matched"] == expected


def test_combined_filters(history_database):
    result = history_repository.get_history_snapshot(
        query="CSP",
        interaction_type="quiz",
        quiz_mode="quick",
    )
    assert result["matched"] == 1
    assert result["records"][0]["score"] == 1


def test_pagination(history_database):
    result = history_repository.get_history_snapshot(
        page=2,
        page_size=2,
    )
    assert result["page_count"] == 3
    assert result["page"] == 2
    assert [r["id"] for r in result["records"]] == [4, 3]


def test_out_of_range_page(history_database):
    result = history_repository.get_history_snapshot(
        page=99,
        page_size=2,
    )
    assert result["page"] == 3


def test_no_matches(history_database):
    result = history_repository.get_history_snapshot(
        query="unavailable topic"
    )
    assert result["matched"] == 0
    assert result["records"] == []
    assert result["page_count"] == 1


def test_empty_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        db_manager, "DATABASE_PATH", tmp_path / "empty.db"
    )
    result = history_repository.get_history_snapshot()
    assert result["total"] == 0
    assert result["records"] == []


@pytest.mark.parametrize("kwargs", [
    {"page": 0},
    {"page": True},
    {"page_size": 0},
    {"page_size": 51},
    {"sort": "invalid"},
    {"interaction_type": "invalid"},
    {"quiz_mode": "invalid"},
    {"query": "a" * 201},
])
def test_invalid_parameters(history_database, kwargs):
    with pytest.raises(ValueError):
        history_repository.get_history_snapshot(**kwargs)


def test_history_is_not_modified(history_database):
    before = db_manager.get_learning_history(limit=100)

    history_repository.get_history_snapshot(
        query="CSP",
        page_size=2,
    )

    after = db_manager.get_learning_history(limit=100)

    assert before == after

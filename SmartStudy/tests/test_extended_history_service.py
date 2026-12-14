"""Validation tests for the Learning Scrapbook service."""

from unittest.mock import patch

import pytest

from services.extended_history_service import get_learning_scrapbook


def test_default_filters():
    with patch(
        "database.history_repository.get_history_snapshot"
    ) as repository:
        get_learning_scrapbook()

        repository.assert_called_once_with(
            query="",
            interaction_type="all",
            quiz_mode="all",
            sort="newest",
            page=1,
            page_size=10,
        )


def test_filter_mapping():
    with patch(
        "database.history_repository.get_history_snapshot"
    ) as repository:
        get_learning_scrapbook(
            query=" CSP ",
            activity="Quiz answers",
            quiz_mode="Practice Sessions",
            sort="Oldest first",
            page=2,
            page_size=20,
        )

        repository.assert_called_once_with(
            query="CSP",
            interaction_type="quiz",
            quiz_mode="session",
            sort="oldest",
            page=2,
            page_size=20,
        )


def test_quiz_filter_ignored_for_non_quiz_activity():
    with patch(
        "database.history_repository.get_history_snapshot"
    ) as repository:
        get_learning_scrapbook(
            activity="AI Assistant",
            quiz_mode="Quick Practice",
        )

        assert repository.call_args.kwargs["quiz_mode"] == "all"


@pytest.mark.parametrize("kwargs", [
    {"activity": "unknown"},
    {"quiz_mode": "unknown"},
    {"sort": "unknown"},
    {"page": 0},
    {"page": True},
    {"page_size": 3},
    {"page_size": True},
    {"query": None},
    {"query": "a" * 201},
])
def test_invalid_filters(kwargs):
    with patch(
        "database.history_repository.get_history_snapshot"
    ) as repository:
        with pytest.raises(ValueError):
            get_learning_scrapbook(**kwargs)

        repository.assert_not_called()


def test_repository_error_propagates():
    with patch(
        "database.history_repository.get_history_snapshot",
        side_effect=RuntimeError("Database unavailable"),
    ):
        with pytest.raises(RuntimeError):
            get_learning_scrapbook()

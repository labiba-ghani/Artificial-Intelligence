"""Tests for the Quiz Center persistence coordinator."""

from unittest.mock import patch

import pytest

from ui import quiz_persistence as persistence
from ui.quiz_session import start_session, register_question


@pytest.fixture
def state():
    return {
        "current_quiz": {
            "question": "What is A* Search?",
            "options": ["Search algorithm", "Database", "Network", "OS"],
            "correct_answer": 0,
            "explanation": "A* is a search algorithm.",
        },
        "quiz_result": {
            "score": 1,
            "is_correct": True,
            "selected_answer": 0,
            "correct_answer": 0,
            "explanation": "A* is a search algorithm.",
        },
        "quiz_selected_answer": 0,
        "active_quiz_topic": "A* Search",
    }


def test_initialize_attempt(state):
    persistence.initialize_attempt(state)

    assert state["quiz_attempt_id"]
    assert not persistence.has_pending_answer(state)


def test_new_questions_receive_unique_identifiers(state):
    persistence.initialize_attempt(state)
    first = state["quiz_attempt_id"]

    persistence.initialize_attempt(state)

    assert state["quiz_attempt_id"] != first


def test_quick_practice_persistence(state):
    persistence.initialize_attempt(state)

    with patch.object(
        persistence.practice_session_service,
        "record_quick_practice_answer",
        return_value=1,
    ) as save:

        assert persistence.persist_answer(state)

        save.assert_called_once()

        arguments = save.call_args.kwargs

        assert arguments["topic"] == "A* Search"
        assert arguments["score"] == 1
        assert arguments["attempt_id"] == state["quiz_attempt_id"]
        assert "What is A* Search?" in arguments["content"]


def test_failed_save_preserves_answer(state):
    persistence.initialize_attempt(state)

    original_result = state["quiz_result"].copy()

    with patch.object(
        persistence.practice_session_service,
        "record_quick_practice_answer",
        side_effect=RuntimeError("Database unavailable"),
    ):
        assert not persistence.persist_answer(state)

    assert persistence.has_pending_answer(state)
    assert state["quiz_result"] == original_result


def test_retry_reuses_attempt_identifier(state):
    persistence.initialize_attempt(state)

    attempt_id = state["quiz_attempt_id"]

    with patch.object(
        persistence.practice_session_service,
        "record_quick_practice_answer",
        side_effect=[RuntimeError("Temporary failure"), 1],
    ) as save:

        assert not persistence.persist_answer(state)
        assert persistence.persist_answer(state)

        assert save.call_count == 2

        for call in save.call_args_list:
            assert call.kwargs["attempt_id"] == attempt_id

    assert not persistence.has_pending_answer(state)


def test_start_persistent_session(state):
    with patch.object(
        persistence.practice_session_service,
        "start_practice_session",
        return_value=42,
    ) as start:

        result = persistence.start_persistent_session(
            state, "A* Search", 5
        )

        assert result == 42
        assert state["quiz_database_session_id"] == 42

        start.assert_called_once_with("A* Search", 5)


def test_session_answer_persistence(state):
    start_session(state, "A* Search", 5)

    register_question(
        state,
        state["current_quiz"]["question"],
    )

    state["quiz_database_session_id"] = 42

    with patch.object(
        persistence.practice_session_service,
        "record_session_answer",
        return_value=1,
    ) as save:

        assert persistence.persist_answer(state)

        arguments = save.call_args.kwargs

        assert arguments["session_id"] == 42
        assert arguments["question_number"] == 1
        assert arguments["score"] == 1


def test_pending_answer_blocks_reset(state):
    state["quiz_history_save_failed"] = True

    assert not persistence.prepare_quiz_reset(state)


def test_reset_without_session(state):
    assert persistence.prepare_quiz_reset(state)


def test_reset_abandons_active_session(state):
    start_session(state, "A* Search", 5)

    state["quiz_database_session_id"] = 42

    with patch.object(
        persistence.practice_session_service,
        "end_practice_session",
        return_value=True,
    ) as end:

        assert persistence.prepare_quiz_reset(state)

        end.assert_called_once_with(42)


def test_failed_abandonment_blocks_reset(state):
    start_session(state, "A* Search", 5)

    state["quiz_database_session_id"] = 42

    with patch.object(
        persistence.practice_session_service,
        "end_practice_session",
        side_effect=RuntimeError("Database unavailable"),
    ):
        assert not persistence.prepare_quiz_reset(state)


@pytest.mark.parametrize("status", ["completed", "abandoned"])
def test_already_closed_session_allows_reset(state, status):
    start_session(state, "A* Search", 5)

    state["quiz_database_session_id"] = 42

    with patch.object(
        persistence.practice_session_service,
        "end_practice_session",
        return_value=False,
    ), patch.object(
        persistence.practice_session_service,
        "get_practice_session",
        return_value={"status": status},
    ):
        assert persistence.prepare_quiz_reset(state)


def test_unconfirmed_session_closure_blocks_reset(state):
    start_session(state, "A* Search", 5)

    state["quiz_database_session_id"] = 42

    with patch.object(
        persistence.practice_session_service,
        "end_practice_session",
        return_value=False,
    ), patch.object(
        persistence.practice_session_service,
        "get_practice_session",
        return_value={"status": "active"},
    ):
        assert not persistence.prepare_quiz_reset(state)

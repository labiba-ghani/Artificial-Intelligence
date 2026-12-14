"""Tests for continuous quiz practice state management."""

import pytest

from ui.quiz_session import (
    start_session,
    get_session,
    has_session,
    register_question,
    record_answer,
    is_duplicate_question,
    get_session_summary,
    is_session_complete,
    clear_session,
)

from ui.session import clear_quiz_state, clear_document_state


@pytest.fixture
def state():
    state = {}
    start_session(state, "A* Search", 5)
    return state


@pytest.mark.parametrize("length", [5, 10, 15, 20])
def test_supported_session_lengths(length):
    state = {}

    start_session(state, "Search Algorithms", length)

    assert get_session(state)["total_questions"] == length


@pytest.mark.parametrize("length", [0, 1, 6, 100, True, "5"])
def test_invalid_session_lengths(length):
    with pytest.raises(ValueError):
        start_session({}, "Search Algorithms", length)


def test_empty_topic_rejected():
    with pytest.raises(ValueError):
        start_session({}, "   ", 5)


def test_topic_is_trimmed():
    state = {}
    start_session(state, "  A* Search  ", 5)

    assert get_session(state)["topic"] == "A* Search"


def test_initial_progress(state):
    summary = get_session_summary(state)

    assert summary["answered"] == 0
    assert summary["remaining"] == 5
    assert summary["accuracy"] == 0
    assert summary["progress"] == 0


def test_register_question(state):
    assert register_question(state, "What is A*?")
    assert get_session_summary(state)["question_number"] == 1


def test_duplicate_question_detection(state):
    register_question(state, "What is A*?")
    record_answer(state, {"score": 1})

    assert is_duplicate_question(state, " WHAT IS A*? ")
    assert not register_question(state, "WHAT IS A*?")


def test_cannot_skip_unanswered_question(state):
    register_question(state, "Question one")

    assert not register_question(state, "Question two")


def test_record_correct_answer(state):
    register_question(state, "Question one")

    assert record_answer(state, {"score": 1})

    summary = get_session_summary(state)

    assert summary["answered"] == 1
    assert summary["correct"] == 1
    assert summary["remaining"] == 4
    assert summary["accuracy"] == 100
    assert summary["progress"] == pytest.approx(0.2)


def test_record_incorrect_answer(state):
    register_question(state, "Question one")

    assert record_answer(state, {"score": 0})

    summary = get_session_summary(state)

    assert summary["incorrect"] == 1
    assert summary["accuracy"] == 0


def test_duplicate_answer_is_prevented(state):
    register_question(state, "Question one")

    assert record_answer(state, {"score": 1})
    assert not record_answer(state, {"score": 1})

    assert get_session_summary(state)["answered"] == 1


def test_answer_without_question_rejected(state):
    assert not record_answer(state, {"score": 1})


@pytest.mark.parametrize("score", [-1, 2, True, "1", None])
def test_invalid_score_rejected(state, score):
    register_question(state, "Question one")

    with pytest.raises(ValueError):
        record_answer(state, {"score": score})

    assert get_session_summary(state)["answered"] == 0


def test_complete_session(state):
    for index, score in enumerate([1, 0, 1, 1, 0]):
        assert register_question(state, f"Question {index}")
        assert record_answer(state, {"score": score})

    summary = get_session_summary(state)

    assert is_session_complete(state)
    assert summary["correct"] == 3
    assert summary["incorrect"] == 2
    assert summary["answered"] == 5
    assert summary["remaining"] == 0
    assert summary["accuracy"] == 60
    assert summary["progress"] == 1.0


def test_completed_session_cannot_accept_extra_questions(state):
    for index in range(5):
        register_question(state, f"Question {index}")
        record_answer(state, {"score": 1})

    assert not register_question(state, "Extra question")
    assert not record_answer(state, {"score": 1})


def test_restart_session(state):
    register_question(state, "Question one")
    record_answer(state, {"score": 1})

    start_session(state, "BFS", 10)

    assert get_session(state)["topic"] == "BFS"
    assert get_session_summary(state)["answered"] == 0


def test_clear_session(state):
    clear_session(state)

    assert not has_session(state)


def test_quiz_reset_clears_practice_session(state):
    clear_quiz_state(state)

    assert not has_session(state)


def test_document_reset_clears_practice_session(state):
    clear_document_state(state)

    assert not has_session(state)


def test_clear_session_preserves_unrelated_state(state):
    state["provider"] = "ollama"
    state["pdf_filename"] = "notes.pdf"

    clear_session(state)

    assert state["provider"] == "ollama"
    assert state["pdf_filename"] == "notes.pdf"


def test_empty_state_is_safe():
    state = {}

    assert not has_session(state)
    assert not is_session_complete(state)
    assert not register_question(state, "Question")
    assert not record_answer(state, {"score": 1})

    clear_session(state)

    assert state == {}

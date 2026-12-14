"""Coordinate quiz persistence and presentation state."""

from uuid import uuid4

from services import practice_session_service
from ui.quiz_session import (
    get_session,
    get_session_summary,
    is_session_complete,
)


def initialize_attempt(state):
    """Assign a stable identifier to a newly generated question."""

    state["quiz_attempt_id"] = uuid4().hex
    state.pop("quiz_history_save_failed", None)


def start_persistent_session(state, topic, total_questions):
    """Create a database session and return its identifier."""

    session_id = practice_session_service.start_practice_session(
        topic,
        total_questions,
    )

    state["quiz_database_session_id"] = session_id

    return session_id


def persist_answer(state):
    """Save an evaluated answer without duplicating records."""

    result = state["quiz_result"]
    quiz = state["current_quiz"]
    selected = state["quiz_selected_answer"]

    content = (
        f"Question: {quiz['question']}\n"
        f"Selected answer: {quiz['options'][selected]}\n"
        f"Correct answer: "
        f"{quiz['options'][result['correct_answer']]}\n"
        f"Explanation: {result['explanation']}"
    )

    try:
        if get_session(state) is not None:
            session_id = state["quiz_database_session_id"]

            number = get_session_summary(
                state
            )["question_number"]

            practice_session_service.record_session_answer(
                session_id=session_id,
                question_number=number,
                content=content,
                score=result["score"],
            )

        else:
            practice_session_service.record_quick_practice_answer(
                topic=state["active_quiz_topic"],
                content=content,
                score=result["score"],
                attempt_id=state["quiz_attempt_id"],
            )

    except Exception:
        state["quiz_history_save_failed"] = True
        return False

    state["quiz_history_save_failed"] = False

    return True


def has_pending_answer(state):
    """Check whether an evaluated answer still requires saving."""

    return bool(state.get("quiz_history_save_failed"))


def prepare_quiz_reset(state):
    """Protect pending answers and close unfinished sessions."""

    if has_pending_answer(state):
        return False

    session_id = state.get("quiz_database_session_id")

    if session_id is None:
        return True

    if is_session_complete(state):
        return True

    try:
        ended = practice_session_service.end_practice_session(
            session_id
        )

        if not ended:
            session = (
                practice_session_service.get_practice_session(
                    session_id
                )
            )

            return (
                session is not None
                and session["status"] in (
                    "completed",
                    "abandoned",
                )
            )

    except Exception:
        return False

    return True

"""Manage continuous quiz practice independently of Streamlit."""

from collections.abc import MutableMapping
from typing import Any

from services.quiz_quality_service import are_similar_questions


SESSION_LENGTHS = (5, 10, 15, 20)

SESSION_KEY = "quiz_practice_session"


def start_session(
    state: MutableMapping[str, Any],
    topic: str,
    total_questions: int,
) -> None:
    """Initialize a new practice session."""

    topic = topic.strip()

    if not topic:
        raise ValueError("A practice topic is required.")

    if type(total_questions) is not int:
        raise ValueError("Invalid session length.")

    if total_questions not in SESSION_LENGTHS:
        raise ValueError("Unsupported session length.")

    state[SESSION_KEY] = {
        "topic": topic,
        "total_questions": total_questions,
        "answers": [],
        "questions": [],
    }


def get_session(state):
    """Return the current practice session."""

    return state.get(SESSION_KEY)


def has_session(state) -> bool:
    return get_session(state) is not None


def normalize_question(question: str) -> str:
    """Normalize question text for basic duplicate detection."""

    return " ".join(question.casefold().split())


def is_duplicate_question(state, question: str) -> bool:
    session = get_session(state)

    if session is None:
        return False

    return any(
        are_similar_questions(question, previous_question)
        for previous_question in session["questions"]
    )


def register_question(state, question: str) -> bool:
    """Register a question without allowing detected duplicates."""

    session = get_session(state)

    if session is None:
        return False

    if is_session_complete(state):
        return False

    if len(session["questions"]) != len(session["answers"]):
        return False

    normalized = normalize_question(question)

    if not normalized or is_duplicate_question(state, question):
        return False

    session["questions"].append(normalized)

    return True


def record_answer(state, result: dict) -> bool:
    """Record an evaluated answer only once."""

    session = get_session(state)

    if session is None or is_session_complete(state):
        return False

    if len(session["answers"]) >= len(session["questions"]):
        return False

    score = result.get("score")

    if type(score) is not int or score not in (0, 1):
        raise ValueError("Invalid answer score.")

    session["answers"].append({
        "score": score,
        "is_correct": score == 1,
    })

    return True


def get_session_summary(state) -> dict:
    """Calculate progress using completed answers."""

    session = get_session(state)

    if session is None:
        return {
            "total_questions": 0,
            "answered": 0,
            "correct": 0,
            "incorrect": 0,
            "remaining": 0,
            "accuracy": 0.0,
            "progress": 0.0,
            "question_number": 0,
            "completed": False,
        }

    total = session["total_questions"]

    answered = len(session["answers"])

    correct = sum(
        answer["score"]
        for answer in session["answers"]
    )

    return {
        "total_questions": total,
        "answered": answered,
        "correct": correct,
        "incorrect": answered - correct,
        "remaining": total - answered,
        "accuracy": (
            correct / answered * 100
            if answered else 0.0
        ),
        "progress": answered / total,
        "question_number": min(
            len(session["questions"]), total
        ),
        "completed": answered >= total,
    }


def is_session_complete(state) -> bool:
    return get_session_summary(state)["completed"]


def clear_session(state) -> None:
    """Remove the practice session."""

    state.pop(SESSION_KEY, None)

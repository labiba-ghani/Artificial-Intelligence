"""Business logic for persistent SmartStudy practice sessions."""

from database import practice_session_repository as repository


SUPPORTED_SESSION_LENGTHS = (5, 10, 15, 20)


def _validate_positive_integer(value, name):
    if type(value) is not int or value <= 0:
        raise ValueError(f"{name} must be a positive integer.")

    return value


def _validate_text(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must not be empty.")

    return value.strip()


def _validate_score(score):
    if type(score) is not int or score not in (0, 1):
        raise ValueError("Score must be either 0 or 1.")

    return score


def start_practice_session(topic, total_questions):
    """Validate and create a persistent practice session."""

    topic = _validate_text(topic, "Topic")

    if (
        type(total_questions) is not int
        or total_questions not in SUPPORTED_SESSION_LENGTHS
    ):
        raise ValueError("Session length must be 5, 10, 15 or 20.")

    return repository.create_session(topic, total_questions)


def record_session_answer(
    session_id,
    question_number,
    content,
    score
):
    """Validate and persist an individual session answer."""

    session_id = _validate_positive_integer(
        session_id, "Session ID"
    )

    question_number = _validate_positive_integer(
        question_number, "Question number"
    )

    content = _validate_text(content, "Answer content")
    score = _validate_score(score)

    return repository.save_session_answer(
        session_id,
        question_number,
        content,
        score,
    )


def get_practice_session(session_id):
    """Return session metadata and derived performance."""

    session_id = _validate_positive_integer(
        session_id, "Session ID"
    )

    session = repository.get_session(session_id)

    if session is None:
        return None

    answered = session["answered"]
    correct = session["correct"]
    total = session["total_questions"]

    return {
        **session,
        "incorrect": answered - correct,
        "remaining": total - answered,
        "accuracy": round(
            correct / answered * 100, 2
        ) if answered else 0.0,
        "progress": answered / total,
    }


def end_practice_session(session_id):
    """Explicitly abandon an unfinished session."""

    session_id = _validate_positive_integer(
        session_id, "Session ID"
    )

    return repository.abandon_session(session_id)


def record_quick_practice_answer(
    topic,
    content,
    score,
    attempt_id=None,
):
    """Validate and persist a Quick Practice result."""

    topic = _validate_text(topic, "Topic")
    content = _validate_text(content, "Answer content")
    score = _validate_score(score)

    if attempt_id is None:
        return repository.save_quick_practice_answer(
            topic, content, score
        )

    attempt_id = _validate_text(
        attempt_id, "Attempt identifier"
    )

    return repository.save_quick_practice_answer(
        topic,
        content,
        score,
        attempt_id=attempt_id,
    )

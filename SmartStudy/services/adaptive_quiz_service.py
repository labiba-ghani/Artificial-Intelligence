
from services.adaptive_learning_service import get_adaptive_quiz_plans
from services.quiz_service import generate_quiz_from_pdf
from services.topic_normalization_service import normalize_topic


def get_topic_quiz_difficulty(
    topic: str,
    min_attempts: int = 3
) -> str:
    """
    Determine quiz difficulty for a topic using
    the student's previous quiz performance.
    """

    # Retrieve adaptive learning plans from quiz history.
    adaptive_plans = get_adaptive_quiz_plans(
        min_attempts=min_attempts
    )

    # Use the same canonical identity as learning analytics.
    normalized_topic = normalize_topic(topic)

    if normalized_topic is None:
        raise ValueError("A valid academic topic is required.")

    for plan in adaptive_plans:

        stored_topic = normalize_topic(plan["topic"])

        if stored_topic == normalized_topic:
            return plan["difficulty"]

    # New topics begin with easy difficulty.
    return "easy"


def generate_adaptive_quiz_from_pdf(
    chunks: list[dict],
    topic: str,
    provider: str = "groq",
    min_attempts: int = 3,
    previous_questions: list[str] | None = None,
) -> dict:
    """
    Generate a PDF-based quiz using difficulty
    selected from the student's learning history.
    """

    if not topic.strip():
        raise ValueError(
            "Please provide a topic for adaptive quiz generation."
        )

    # Determine difficulty using previous performance.
    difficulty = get_topic_quiz_difficulty(
        topic=topic,
        min_attempts=min_attempts
    )

    # Generate a quiz at the selected difficulty.
    generation_options = {}

    if previous_questions:
        generation_options["previous_questions"] = previous_questions

    quiz = generate_quiz_from_pdf(
        chunks=chunks,
        topic=topic,
        provider=provider,
        difficulty=difficulty,
        **generation_options,
    )

    return quiz

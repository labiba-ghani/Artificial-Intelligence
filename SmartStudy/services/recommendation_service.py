"""Shared evidence-aware learning recommendation service."""

from database.db_manager import get_quiz_topic_performance
from services.topic_aggregation_service import (
    aggregate_topic_performance,
)


MINIMUM_ATTEMPTS = 3

PRIORITY_ORDER = {
    "High": 0,
    "Medium": 1,
    "Low": 2,
    "Limited Data": 3,
}


def generate_topic_recommendations(
    topic_performance,
    min_attempts=MINIMUM_ATTEMPTS,
):
    """Generate recommendations from observed quiz performance."""

    if type(min_attempts) is not int or min_attempts < 1:
        raise ValueError(
            "Minimum attempts must be a positive integer."
        )

    valid_records = []

    for record in topic_performance:

        topic = record.get("topic")

        if not isinstance(topic, str):
            continue

        if "?" in topic or len(topic.split()) > 8:
            continue

        valid_records.append(record)

    performance = aggregate_topic_performance(
        valid_records
    )

    recommendations = []

    for record in performance:

        topic = record["topic"]
        attempted = record["total_quizzes"]
        correct = record["correct_answers"]
        incorrect = attempted - correct

        accuracy = round(
            correct / attempted * 100,
            2,
        )

        sufficient_data = attempted >= min_attempts

        if not sufficient_data:

            priority = "Limited Data"
            classification = "Insufficient Data"

            remaining = min_attempts - attempted

            question_label = (
                "question" if remaining == 1
                else "questions"
            )

            message = (
                f"Complete {remaining} more practice "
                f"{question_label} on {topic} before "
                "drawing conclusions about your performance."
            )

            reason = (
                f"Only {attempted} of the minimum "
                f"{min_attempts} quiz attempts are recorded."
            )

            activities = [
                "Review the basic concepts.",
                "Complete additional diagnostic questions.",
                "Reassess performance after more attempts.",
            ]

        elif accuracy < 50:

            priority = "High"
            classification = "Weak"

            message = (
                f"Revise {topic} as a priority. "
                "Review the core concepts and practise "
                "more questions."
            )

            reason = (
                f"You answered {correct} of {attempted} "
                f"questions correctly ({accuracy:.2f}%). "
                "Focused revision may help improve "
                "your understanding."
            )

            activities = [
                "Revisit the core concepts.",
                "Study a worked example.",
                "Complete easy practice questions.",
                "Review incorrect answers and retry.",
            ]

        elif accuracy < 80:

            priority = "Medium"
            classification = "Developing"

            message = (
                f"Continue practising {topic}. "
                "Focus on areas where you made mistakes."
            )

            reason = (
                f"You answered {correct} of {attempted} "
                f"questions correctly ({accuracy:.2f}%). "
                "Further practice may strengthen "
                "your understanding."
            )

            activities = [
                "Review concepts you found difficult.",
                "Complete medium-difficulty questions.",
                "Explain the topic in your own words.",
                "Review mistakes and attempt similar questions.",
            ]

        else:

            priority = "Low"
            classification = "Strong"

            message = (
                f"You are performing well in {topic}. "
                "Review it periodically to retain your knowledge."
            )

            reason = (
                f"You answered {correct} of {attempted} "
                f"questions correctly ({accuracy:.2f}%). "
                "Your recorded performance supports "
                "maintenance and more challenging practice."
            )

            activities = [
                "Recall key concepts without notes.",
                "Attempt more challenging questions.",
                "Apply the topic to unfamiliar examples.",
                "Review the topic periodically.",
            ]

        recommendations.append({
            "topic": topic,
            "accuracy": accuracy,
            "priority": priority,
            "classification": classification,
            "recommendation": message,
            "reason": reason,
            "attempted": attempted,
            "correct": correct,
            "incorrect": incorrect,
            "sufficient_data": sufficient_data,
            "activities": activities,
        })

    recommendations.sort(
        key=lambda item: (
            PRIORITY_ORDER[item["priority"]],
            item["accuracy"],
            -item["attempted"],
            item["topic"],
        )
    )

    return recommendations


def get_personalized_recommendations(
    min_attempts=MINIMUM_ATTEMPTS,
):
    """Generate recommendations from saved quiz performance."""

    return generate_topic_recommendations(
        get_quiz_topic_performance(),
        min_attempts=min_attempts,
    )


def get_display_recommendations():
    """Return validated recommendations for display and tools."""

    recommendations = get_personalized_recommendations()

    display_recommendations = []

    for recommendation in recommendations:

        topic = recommendation.get("topic")

        if not isinstance(topic, str):
            continue

        topic = topic.strip()

        if not topic:
            continue

        if "?" in topic or len(topic.split()) > 8:
            continue

        display_recommendations.append(recommendation)

    return display_recommendations
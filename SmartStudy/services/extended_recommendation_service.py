"""Evidence-aware learning recommendations for the Learning Compass."""

from collections import defaultdict

from database import analytics_repository
from services.topic_normalization_service import normalize_topic
from services.recommendation_service import generate_topic_recommendations


MINIMUM_ATTEMPTS = 3

PRIORITY_ORDER = {
    "High": 0,
    "Medium": 1,
    "Low": 2,
    "Limited Data": 3,
}


def aggregate_topic_performance(records):
    """Combine valid quiz records using canonical topic names."""

    grouped = defaultdict(
        lambda: {
            "correct_answers": 0,
            "total_quizzes": 0,
        }
    )

    for record in records:

        topic = normalize_topic(record.get("topic"))
        score = record.get("score")

        if topic is None:
            continue

        if type(score) is not int or score not in (0, 1):
            continue

        grouped[topic]["total_quizzes"] += 1
        grouped[topic]["correct_answers"] += score

    return [
        {
            "topic": topic,
            **performance,
        }
        for topic, performance in grouped.items()
    ]


def build_recommendations(
    records,
    min_attempts=MINIMUM_ATTEMPTS,
):
    """Generate recommendations with explicit evidence limitations."""

    if type(min_attempts) is not int or min_attempts < 1:
        raise ValueError(
            "Minimum attempts must be a positive integer."
        )

    performance = aggregate_topic_performance(records)

    base_recommendations = generate_topic_recommendations(
        performance
    )

    performance_by_topic = {
        item["topic"]: item
        for item in performance
    }

    recommendations = []

    for recommendation in base_recommendations:

        topic = recommendation["topic"]

        statistics = performance_by_topic[topic]

        attempted = statistics["total_quizzes"]
        correct = statistics["correct_answers"]
        incorrect = attempted - correct

        accuracy = recommendation["accuracy"]
        priority = recommendation["priority"]

        sufficient_data = attempted >= min_attempts

        if not sufficient_data:

            priority = "Limited Data"

            remaining = min_attempts - attempted

            message = (
                f"Complete {remaining} more practice "
                f"{'question' if remaining == 1 else 'questions'} "
                f"on {topic} before drawing conclusions "
                "about your performance."
            )

            reason = (
                "There are too few recorded answers "
                "to assign a revision priority."
            )

            activities = [
                "Review the basic concepts.",
                "Complete additional practice questions.",
                "Check your progress after more attempts.",
            ]

        elif priority == "High":

            message = recommendation["recommendation"]

            reason = (
                "Your observed accuracy is below 50%. "
                "This topic may benefit from focused revision."
            )

            activities = [
                "Revisit the core concepts.",
                "Ask the AI Assistant for worked examples.",
                "Practise and review incorrect answers.",
            ]

        elif priority == "Medium":

            message = recommendation["recommendation"]

            reason = (
                "Your observed accuracy is between "
                "50% and below 80%."
            )

            activities = [
                "Review concepts you found difficult.",
                "Practise additional questions.",
                "Explain the topic in your own words.",
            ]

        else:

            message = recommendation["recommendation"]

            reason = (
                "Your observed accuracy is at least 80%."
            )

            activities = [
                "Review the topic periodically.",
                "Try more challenging practice questions.",
                "Recall key concepts without using notes.",
            ]

        recommendations.append({
            "topic": topic,
            "accuracy": accuracy,
            "priority": priority,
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


def summarize_recommendations(recommendations):
    """Count topics belonging to each recommendation category."""

    summary = {
        "total": len(recommendations),
        "high": 0,
        "medium": 0,
        "low": 0,
        "limited_data": 0,
    }

    keys = {
        "High": "high",
        "Medium": "medium",
        "Low": "low",
        "Limited Data": "limited_data",
    }

    for recommendation in recommendations:

        key = keys[recommendation["priority"]]

        summary[key] += 1

    return summary


def get_learning_compass():
    """Build recommendations from one consistent set of quiz records."""

    records = analytics_repository.get_quiz_records(
        mode="overall"
    )

    recommendations = build_recommendations(records)

    return {
        "recommendations": recommendations,
        "summary": summarize_recommendations(
            recommendations
        ),
        "minimum_attempts": MINIMUM_ATTEMPTS,
    }

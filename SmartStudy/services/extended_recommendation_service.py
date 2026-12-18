"""Evidence-aware learning recommendations for the Learning Compass."""

from collections import defaultdict

from database import analytics_repository
from services.topic_normalization_service import normalize_topic
from services.recommendation_service import (
    generate_topic_recommendations,
    MINIMUM_ATTEMPTS,
    PRIORITY_ORDER,
)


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
    """Use the shared evidence-aware recommendation algorithm."""

    performance = aggregate_topic_performance(records)

    return generate_topic_recommendations(
        performance,
        min_attempts=min_attempts,
    )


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

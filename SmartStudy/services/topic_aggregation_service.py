"""Aggregate equivalent learning topics without modifying stored records."""

from services.topic_normalization_service import normalize_topic


def aggregate_topic_performance(records: list[dict]) -> list[dict]:
    """Combine completed quiz statistics by canonical academic topic."""

    aggregated = {}

    for record in records:

        topic = normalize_topic(record["topic"])

        if topic is None:
            continue

        total = record["total_quizzes"]
        correct = record["correct_answers"]

        if (
            type(total) is not int
            or type(correct) is not int
            or total <= 0
            or correct < 0
            or correct > total
        ):
            continue

        if topic not in aggregated:

            aggregated[topic] = {
                "topic": topic,
                "total_quizzes": 0,
                "correct_answers": 0,
            }

        aggregated[topic]["total_quizzes"] += total
        aggregated[topic]["correct_answers"] += correct

    return [
        aggregated[topic]
        for topic in sorted(aggregated)
    ]
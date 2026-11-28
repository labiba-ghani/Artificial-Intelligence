from services.weak_topic_service import get_learning_topic_assessment
from services.analytics_service import get_quiz_performance_summary


def get_student_progress():
    """
    Retrieve real student performance from
    saved learning history.
    """

    topic_assessments = get_learning_topic_assessment()

    overall_performance = get_quiz_performance_summary()

    # Create a dictionary of topic accuracy scores.
    scores = {
        record["topic"]: record["accuracy"]
        for record in topic_assessments
    }

    # Only consider topics with sufficient quiz attempts.
    assessed_topics = [
        record
        for record in topic_assessments
        if record["classification"] != "Insufficient Data"
    ]

    # Identify the weakest assessed topic.
    weakest = min(
        assessed_topics,
        key=lambda record: record["accuracy"],
        default=None
    )

    return {
        "scores": scores,
        "weakest_topic": (
            weakest["topic"] if weakest else None
        ),
        "weakest_score": (
            weakest["accuracy"] if weakest else None
        ),
        "overall_performance": overall_performance,
        "topic_assessments": topic_assessments,
    }



def get_study_tips(topic: str):
    tips = {
        "BFS": [
            "Understand how a queue works.",
            "Practice graph traversal level by level.",
            "Trace BFS manually on a graph."
        ],
        "DFS": [
            "Understand recursion and stacks.",
            "Practice depth-first traversal.",
            "Compare DFS with BFS."
        ],
        "A* Search": [
            "Understand heuristic functions.",
            "Learn f(n) = g(n) + h(n).",
            "Practice finding paths using A*."
        ]
    }

    return {
        "topic": topic,
        "tips": tips.get(
            topic,
            ["Review the fundamentals and practice questions."]
        )
    }

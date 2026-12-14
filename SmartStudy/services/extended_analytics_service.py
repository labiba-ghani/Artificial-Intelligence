"""Calculate mode-specific learning analytics."""

from collections import defaultdict

from database import analytics_repository
from services.topic_normalization_service import normalize_topic


def percentage(numerator, denominator):
    """Calculate a percentage safely."""

    if denominator == 0:
        return 0.0

    return round(numerator / denominator * 100, 2)


def summarize_records(records):
    """Calculate answer-level performance."""

    attempted = len(records)
    correct = sum(record["score"] for record in records)

    return {
        "attempted": attempted,
        "correct": correct,
        "incorrect": attempted - correct,
        "accuracy": percentage(correct, attempted),
    }


def build_performance_trend(records):
    """Calculate cumulative accuracy in chronological order."""

    trend = []
    correct = 0

    for number, record in enumerate(records, start=1):
        correct += record["score"]

        trend.append({
            "quiz_number": number,
            "accuracy": percentage(correct, number),
        })

    return trend


def build_topic_performance(records):
    """Group answers by normalized learning topic."""

    grouped = defaultdict(list)

    for record in records:
        topic = normalize_topic(record["topic"])

        if topic:
            grouped[topic].append(record)

    results = []

    for topic, topic_records in grouped.items():
        results.append({
            "topic": topic,
            **summarize_records(topic_records),
        })

    return sorted(
        results,
        key=lambda item: (
            item["accuracy"],
            -item["attempted"],
            item["topic"],
        ),
    )


def get_mode_analytics(mode="overall"):
    """Return summary, trend and topic performance."""

    records = analytics_repository.get_quiz_records(mode)

    return {
        "mode": mode,
        "summary": summarize_records(records),
        "trend": build_performance_trend(records),
        "topics": build_topic_performance(records),
    }


def get_quiz_mode_comparison():
    """Compare classified and historical quiz answers."""

    records = analytics_repository.get_quiz_records()

    comparison = []

    for mode in ("quick", "session", "legacy"):
        selected = [
            record for record in records
            if record["quiz_mode"] == mode
        ]

        comparison.append({
            "mode": mode,
            **summarize_records(selected),
        })

    return comparison


def enrich_session(session):
    """Calculate derived metrics for one practice session."""

    answered = session["answered"]
    correct = session["correct"]
    total = session["total_questions"]

    return {
        **session,
        "incorrect": answered - correct,
        "remaining": total - answered,
        "accuracy": percentage(correct, answered),
        "completion": percentage(answered, total),
    }


def summarize_sessions(sessions):
    """Calculate session-level metrics."""

    completed = [
        session for session in sessions
        if session["status"] == "completed"
    ]

    abandoned = [
        session for session in sessions
        if session["status"] == "abandoned"
    ]

    active = [
        session for session in sessions
        if session["status"] == "active"
    ]

    best = max(
        completed,
        key=lambda item: (
            item["accuracy"],
            item["correct"],
            item["id"],
        ),
        default=None,
    )

    return {
        "started": len(sessions),
        "completed": len(completed),
        "abandoned": len(abandoned),
        "active": len(active),
        "incomplete": len(active) + len(abandoned),
        "completion_rate": percentage(
            len(completed), len(sessions)
        ),
        "average_session_accuracy": (
            round(
                sum(
                    item["accuracy"]
                    for item in completed
                ) / len(completed),
                2,
            )
            if completed else 0.0
        ),
        "best_session": best,
    }


def build_session_length_comparison(sessions):
    """Compare performance across supported session lengths."""

    results = []

    for length in (5, 10, 15, 20):
        selected = [
            session for session in sessions
            if session["total_questions"] == length
        ]

        answered = sum(
            session["answered"]
            for session in selected
        )

        correct = sum(
            session["correct"]
            for session in selected
        )

        summary = summarize_sessions(selected)

        results.append({
            "length": length,
            "started": summary["started"],
            "completed": summary["completed"],
            "completion_rate": summary["completion_rate"],
            "attempted": answered,
            "correct": correct,
            "accuracy": percentage(correct, answered),
        })

    return results


def get_practice_session_analytics():
    """Return answer-level and session-level analytics."""

    sessions = [
        enrich_session(session)
        for session in analytics_repository.get_practice_sessions()
    ]

    return {
        **get_mode_analytics("session"),
        "session_summary": summarize_sessions(sessions),
        "length_comparison": build_session_length_comparison(
            sessions
        ),
        "session_history": sessions,
    }


def build_mode_analytics(records, mode):
    """Calculate one analytics view from snapshot records."""

    if mode not in analytics_repository.SUPPORTED_MODES:
        raise ValueError("Unsupported analytics mode.")

    selected = [
        record for record in records
        if mode == "overall"
        or record["quiz_mode"] == mode
    ]

    topics = build_topic_performance(selected)

    return {
        "mode": mode,
        "summary": summarize_records(selected),
        "trend": build_performance_trend(selected),
        "topics": topics,
        "excluded_topic_answers": (
            len(selected)
            - sum(item["attempted"] for item in topics)
        ),
    }


def get_analytics_dashboard():
    """Build all dashboard statistics from one database snapshot."""

    snapshot = analytics_repository.get_analytics_snapshot()

    records = snapshot["quiz_records"]

    sessions = [
        enrich_session(session)
        for session in snapshot["sessions"]
    ]

    overall = build_mode_analytics(records, "overall")
    quick = build_mode_analytics(records, "quick")
    session = build_mode_analytics(records, "session")
    legacy = build_mode_analytics(records, "legacy")

    counts = snapshot["activity_counts"]

    general_questions = counts.get("general_question", 0)
    document_questions = counts.get("document_question", 0)
    quizzes = counts.get("quiz", 0)

    return {
        "overall": overall,
        "quick": quick,
        "session": {
            **session,
            "session_summary": summarize_sessions(sessions),
            "length_comparison":
                build_session_length_comparison(sessions),
            "session_history": sessions,
        },
        "mode_comparison": [
            {
                "mode": item["mode"],
                **item["summary"],
            }
            for item in (quick, session, legacy)
        ],
        "activity": {
            "general_questions": general_questions,
            "document_questions": document_questions,
            "quizzes": quizzes,
            "total_interactions": sum(counts.values()),
        },
    }

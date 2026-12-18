"""Evidence-aware and progressive study activity selection."""


ACTIVITY_PROGRESSION = {
    "Weak": (
        "Review basic concepts and important definitions",
        "Study a worked example and explain each step",
        "Practice easy quizzes and review the answers",
        "Review mistakes and retry difficult questions",
        "Complete a short reassessment of the fundamentals",
    ),
    "Developing": (
        "Revise key concepts and identify knowledge gaps",
        "Apply the concepts to worked examples",
        "Attempt medium quizzes independently",
        "Analyse mistakes and practise similar questions",
        "Complete a mixed assessment to check improvement",
    ),
    "Strong": (
        "Recall important concepts without using notes",
        "Review advanced concepts and challenging examples",
        "Attempt hard quizzes and unfamiliar problems",
        "Explain the topic in your own words",
        "Complete a retention assessment",
    ),
    "Insufficient Data": (
        "Review basic concepts and complete diagnostic questions",
        "Explore a worked example and attempt basic questions",
        "Complete additional diagnostic practice",
        "Review diagnostic answers and identify knowledge gaps",
        "Reassess performance using additional questions",
    ),
}


MICRO_ACTIVITIES = {
    "Weak": "Recall one basic concept",
    "Developing": "Recall one key concept or previous mistake",
    "Strong": "Recall one important concept without notes",
    "Insufficient Data": "Review one basic concept",
}


SHORT_ACTIVITIES = {
    "Weak": "Review one basic concept and attempt a short question",
    "Developing": "Review one knowledge gap or practice question",
    "Strong": "Complete a short retrieval practice exercise",
    "Insufficient Data": "Attempt one short diagnostic question",
}


def select_study_activity(
    classification,
    duration_minutes,
    session_index=0,
    total_sessions=1,
):
    """Select an activity appropriate for evidence, time and progression."""

    if classification not in ACTIVITY_PROGRESSION:
        raise ValueError(
            f"Unknown learning classification: {classification}"
        )

    if type(duration_minutes) is not int or duration_minutes < 1:
        raise ValueError(
            "Duration must be a positive integer."
        )

    if type(total_sessions) is not int or total_sessions < 1:
        raise ValueError(
            "Total sessions must be a positive integer."
        )

    if (
        type(session_index) is not int
        or session_index < 0
        or session_index >= total_sessions
    ):
        raise ValueError(
            "Session index is outside the study progression."
        )

    if duration_minutes <= 2:
        return MICRO_ACTIVITIES[classification]

    if duration_minutes <= 5:
        return SHORT_ACTIVITIES[classification]

    activities = ACTIVITY_PROGRESSION[classification]

    if total_sessions == 1:
        return activities[0]

    # Spread the learning progression across actual sessions.
    stage = (
        session_index * (len(activities) - 1)
        // (total_sessions - 1)
    )

    return activities[stage]


def apply_schedule_progression(schedule):
    """Assign progressive activities without changing study allocations."""

    topic_counts = {}

    for day in schedule:

        for session in day["sessions"]:

            topic = session["topic"]

            topic_counts[topic] = (
                topic_counts.get(topic, 0) + 1
            )

    completed_counts = {}
    updated_schedule = []

    for day in schedule:

        updated_sessions = []

        for session in day["sessions"]:

            topic = session["topic"]

            session_index = completed_counts.get(
                topic, 0
            )

            activity = select_study_activity(
                classification=session["classification"],
                duration_minutes=session["duration_minutes"],
                session_index=session_index,
                total_sessions=topic_counts[topic],
            )

            updated_sessions.append({
                **session,
                "activity": activity,
            })

            completed_counts[topic] = session_index + 1

        updated_schedule.append({
            **day,
            "sessions": updated_sessions,
        })

    return updated_schedule
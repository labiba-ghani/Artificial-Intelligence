# ---------------------------------------------------------
# SmartStudy - Verified Learning Response Formatter
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json


def format_student_progress(result):
    """Format verified student performance."""

    overall = result["overall_performance"]

    lines = [
        "### Overall Quiz Performance",
        "",
        f"- Total quizzes: {overall['total_quizzes']}",
        f"- Correct answers: {overall['correct_answers']}",
        f"- Incorrect answers: {overall['incorrect_answers']}",
        f"- Overall accuracy: {overall['accuracy']:.2f}%",
        "",
        "### Topic Assessments",
        ""
    ]

    assessments = result["topic_assessments"]

    if not assessments:
        lines.append("No topic assessments are available.")

    for topic in assessments:
        lines.extend([
            f"**{topic['topic'].title()}**",
            f"- Quiz attempts: {topic['total_quizzes']}",
            f"- Correct answers: {topic['correct_answers']}",
            f"- Accuracy: {topic['accuracy']:.2f}%",
            f"- Classification: {topic['classification']}",
            ""
        ])

    weakest_topic = result.get("weakest_topic")

    if weakest_topic:
        lines.append(
            "**Lowest adequately assessed topic:** "
            f"{weakest_topic.title()}"
        )

    return "\n".join(lines)


def format_recommendations(result):
    """Format evidence-aware revision recommendations."""

    lines = [
        "### Personalized Revision Recommendations",
        "",
    ]

    if not result:
        lines.append(
            "No personalized recommendations are available. "
            "Complete initial practice questions to build "
            "your learning profile."
        )

    for item in result:

        lines.extend([
            f"**{item['topic'].title()}**",
            f"- Priority: {item['priority']}",
            f"- Accuracy: {item['accuracy']:.2f}%",
        ])

        if "attempted" in item:
            lines.append(
                f"- Evidence: {item['correct']} correct "
                f"out of {item['attempted']} attempts"
            )

        if item.get("sufficient_data") is False:
            lines.append(
                "- Assessment: Insufficient data for "
                "a reliable performance classification"
            )

        if item.get("reason"):
            lines.append(
                f"- Reason: {item['reason']}"
            )

        lines.append(
            f"- Recommendation: {item['recommendation']}"
        )

        if item.get("activities"):

            lines.append("- Suggested activities:")

            for activity in item["activities"]:
                lines.append(f"  - {activity}")

        lines.append("")

    return "\n".join(lines)


def format_adaptive_quiz_plans(result):
    """Format verified adaptive quiz difficulties."""

    lines = ["### Recommended Quiz Difficulties", ""]

    if not result:
        lines.append("No personalized quiz difficulties are available.")

    for item in result:
        lines.extend([
            f"**{item['topic'].title()}**",
            f"- Classification: {item['classification']}",
            f"- Recommended difficulty: {item['difficulty'].title()}",
            ""
        ])

    return "\n".join(lines)


def format_daily_schedule(result):
    """Preserve exact study durations and activities."""

    lines = ["### Personalized Daily Study Schedule", ""]

    if not result or not any(
        day["sessions"] for day in result
    ):
        lines.append(
            "A usable personalized schedule is unavailable. "
            "Complete initial learning activities and try again."
        )
        return "\n".join(lines)

    total_minutes = 0

    for day in result:

        lines.extend([
            f"**Day {day['day']}**",
            ""
        ])

        for session in day["sessions"]:
            lines.append(
                f"- {session['topic'].title()}: "
                f"{session['duration_minutes']} minutes — "
                f"{session['activity']}"
            )

        lines.extend([
            f"- Daily total: {day['total_minutes']} minutes",
            ""
        ])

        total_minutes += day["total_minutes"]

    lines.append(
        f"**Total study duration: {total_minutes} minutes**"
    )

    return "\n".join(lines)


def format_topic_difficulty(result, arguments):
    """Format the difficulty for a specific verified topic."""

    topic = arguments["topic"]

    return (
        "### Recommended Topic Difficulty\n\n"
        f"- Topic: {topic.title()}\n"
        f"- Recommended difficulty: {result.title()}"
    )




def format_study_tips(result):
    """Format topic-specific study tips."""

    lines = [
        "### Study Tips",
        "",
        f"**Topic: {result['topic'].title()}**",
        ""
    ]

    if not result["tips"]:
        lines.append("No study tips are available.")

    for tip in result["tips"]:
        lines.append(f"- {tip}")

    return "\n".join(lines)


def format_quiz_performance_summary(result):
    """Format verified overall quiz statistics."""

    return "\n".join([
        "### Quiz Performance Summary",
        "",
        f"- Total quizzes: {result['total_quizzes']}",
        f"- Correct answers: {result['correct_answers']}",
        f"- Incorrect answers: {result['incorrect_answers']}",
        f"- Overall accuracy: {result['accuracy']:.2f}%"
    ])


def format_learning_activity_summary(result):
    """Format recorded learning interactions."""

    return "\n".join([
        "### Learning Activity Summary",
        "",
        f"- General questions: {result['general_questions']}",
        f"- Document questions: {result['document_questions']}",
        f"- Quizzes: {result['quizzes']}",
        f"- Total interactions: {result['total_interactions']}"
    ])


def format_quiz_performance_trend(result):
    """Format cumulative quiz performance."""

    lines = [
        "### Quiz Performance Trend",
        "",
        "| Quiz number | Cumulative accuracy |",
        "|---|---:|"
    ]

    if not result:
        return (
            "### Quiz Performance Trend\n\n"
            "No quiz performance history is available."
        )

    for item in result:
        lines.append(
            f"| {item['quiz_number']} | "
            f"{item['accuracy']:.2f}% |"
        )

    return "\n".join(lines)


def format_learning_topic_assessment(result):
    """Format verified topic-level assessments."""

    lines = [
        "### Learning Topic Assessments",
        ""
    ]

    if not result:
        lines.append("No topic assessments are available.")

    for item in result:
        lines.extend([
            f"**{item['topic'].title()}**",
            f"- Quiz attempts: {item['total_quizzes']}",
            f"- Correct answers: {item['correct_answers']}",
            f"- Accuracy: {item['accuracy']:.2f}%",
            f"- Classification: {item['classification']}",
            ""
        ])

    return "\n".join(lines)


def format_personalized_study_plan(result):
    """Format verified personalized study allocations."""

    lines = [
        "### Personalized Study Plan",
        ""
    ]

    if not result:
        lines.append(
            "A usable personalized study plan is unavailable. "
            "Complete initial learning activities and try again."
        )

        return "\n".join(lines)

    total_minutes = 0

    for item in result:
        lines.extend([
            f"**{item['topic'].title()}**",
            f"- Classification: {item['classification']}",
            f"- Duration: {item['duration_minutes']} minutes",
            f"- Activity: {item['activity']}",
            ""
        ])

        total_minutes += item["duration_minutes"]

    lines.append(
        f"**Total study duration: {total_minutes} minutes**"
    )

    return "\n".join(lines)


FORMATTERS = {
    "get_study_tips": format_study_tips,
    "get_quiz_performance_summary": format_quiz_performance_summary,
    "get_learning_activity_summary": format_learning_activity_summary,
    "get_quiz_performance_trend": format_quiz_performance_trend,
    "get_learning_topic_assessment": format_learning_topic_assessment,
    "get_personalized_study_plan": format_personalized_study_plan,

    "get_student_progress": format_student_progress,
    "get_personalized_recommendations": format_recommendations,
    "get_adaptive_quiz_plans": format_adaptive_quiz_plans,
    "get_daily_study_schedule": format_daily_schedule
}


def format_verified_results(cached_results):
    """
    Format supported successful tool results without
    requiring another AI provider request.
    """

    sections = []

    for (name, serialized_arguments), result in cached_results.items():

        if result is None:
            continue

        if (
            isinstance(result, dict)
            and result.get("success") is False
        ):
            continue

        try:

            if name == "get_topic_quiz_difficulty":

                arguments = json.loads(serialized_arguments)

                section = format_topic_difficulty(
                    result,
                    arguments
                )

            elif name in FORMATTERS:

                section = FORMATTERS[name](result)

            else:
                continue

            sections.append(section.strip())

        except (KeyError, TypeError, ValueError, AttributeError):
            # Malformed results must not be presented
            # as verified learning information.
            continue

    return "\n\n---\n\n".join(sections)


def build_verified_fallback(cached_results, provider_message):
    """
    Preserve available learning results when an AI
    provider cannot complete its response.
    """

    verified_results = format_verified_results(cached_results)

    if not verified_results:
        return provider_message

    return (
        f"{provider_message}\n\n"
        "The AI-generated explanation could not be completed. "
        "However, SmartStudy retrieved the following verified "
        "learning results. Other requested information may "
        "remain incomplete.\n\n"
        f"{verified_results}"
    )


def describe_workflow_limitations(
    cached_results,
    failed_attempts=None
):
    """Describe unsuccessful or unusable tool results."""

    unavailable = set()

    supported_names = set(FORMATTERS) | {
        "get_topic_quiz_difficulty"
    }

    for key, result in cached_results.items():

        name = key[0]

        if name not in supported_names:
            unavailable.add("Unsupported learning tool")
            continue

        formatted = format_verified_results({
            key: result
        })

        if not formatted:
            unavailable.add(name)

    failed_tools = {
        attempt["tool"]
        for attempt in (failed_attempts or [])
    }

    lines = []

    if failed_tools:

        lines.append(
            "Some tool execution attempts were unsuccessful. "
            "Later attempts may have recovered successfully."
        )

        for name in sorted(failed_tools):
            label = name.removeprefix("get_")
            label = label.replace("_", " ").capitalize()
            lines.append(f"- {label}")

    if unavailable:

        lines.append(
            "Some retrieved results could not be verified "
            "or displayed:"
        )

        for name in sorted(unavailable):
            label = name.removeprefix("get_")
            label = label.replace("_", " ").capitalize()
            lines.append(f"- {label}")

    if not lines:
        return ""

    return (
        "### Workflow Limitations\n\n"
        + "\n".join(lines)
    )


def build_grounded_response(
    cached_results,
    provider_response,
    failed_attempts=None
):
    """Present verified results and explicit limitations."""

    verified_results = format_verified_results(
        cached_results
    )

    limitations = describe_workflow_limitations(
        cached_results,
        failed_attempts
    )

    # Preserve direct educational responses when no
    # learning tools have been executed.
    if not cached_results and not failed_attempts:
        return provider_response

    if not verified_results:

        response = (
            "SmartStudy could not retrieve usable verified "
            "learning results for this request. "
            "Please try again."
        )

    elif (
        not isinstance(provider_response, str)
        or not provider_response.strip()
    ):

        response = build_verified_fallback(
            cached_results,
            "The AI provider returned an empty or invalid response."
        )

    else:

        response = (
            "## Verified Learning Results\n\n"
            "The following information is based on the "
            "learning tools executed for your request. "
            "Additional requested information may remain "
            "unavailable.\n\n"
            f"{verified_results}"
        )

    if limitations:
        response += "\n\n---\n\n" + limitations

    return response

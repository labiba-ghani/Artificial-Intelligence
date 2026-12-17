"""Verify requested workflow deliverables and tool dependencies."""

import json

from agent.response_formatter import format_verified_results
from agent.workflow_analyzer import get_missing_tools
from services.topic_normalization_service import normalize_topic


def get_completed_tools(cached_results):
    """Identify tools that returned usable, displayable results."""

    completed = set()

    for key, result in cached_results.items():

        if result is None:
            continue

        if isinstance(result, dict):
            if result.get("success") is False:
                continue

        if isinstance(result, (list, dict, str)) and not result:
            continue

        if key[0] == "get_daily_study_schedule":
            if not isinstance(result, list):
                continue

            if not any(
                isinstance(day, dict) and day.get("sessions")
                for day in result
            ):
                continue

        if format_verified_results({key: result}):
            completed.add(key[0])

    return completed


def get_verified_weakest_topic(cached_results):
    """Retrieve the weakest topic from verified progress results."""

    for key, result in cached_results.items():

        if key[0] != "get_student_progress":
            continue

        if not isinstance(result, dict):
            continue

        if result.get("success") is False:
            continue

        if not format_verified_results({key: result}):
            continue

        topic = result.get("weakest_topic")

        if isinstance(topic, str) and topic.strip():
            return topic

    return None


def validate_workflow_dependency(intent, name, arguments, cached_results):
    """Prevent unsupported dependent difficulty requests."""

    if intent is None or not intent.dependent_difficulty:
        return

    if name != "get_topic_quiz_difficulty":
        return

    weakest_topic = get_verified_weakest_topic(cached_results)

    if weakest_topic is None:
        raise ValueError(
            "Retrieve student progress and identify an adequately "
            "assessed weakest topic before requesting its difficulty."
        )

    requested_topic = arguments.get("topic")

    if normalize_topic(requested_topic) != normalize_topic(weakest_topic):
        raise ValueError(
            "The difficulty request must use the verified weakest topic."
        )


def verify_workflow(intent, cached_results):
    """Identify missing or incorrectly executed deliverables."""

    completed = get_completed_tools(cached_results)

    if intent.dependent_difficulty:

        weakest_topic = get_verified_weakest_topic(cached_results)
        matching_difficulty = False

        if weakest_topic:

            for key, result in cached_results.items():

                if key[0] != "get_topic_quiz_difficulty":
                    continue

                arguments = json.loads(key[1])

                if (
                    normalize_topic(arguments.get("topic"))
                    == normalize_topic(weakest_topic)
                    and format_verified_results({key: result})
                ):
                    matching_difficulty = True
                    break

        if not matching_difficulty:
            completed.discard("get_topic_quiz_difficulty")

    return get_missing_tools(intent, completed)


def describe_missing_deliverables(intent, cached_results):
    """Produce transparent user-facing completion information."""

    missing = verify_workflow(intent, cached_results)

    if not missing:
        return ""

    labels = {
        "get_student_progress": "Student progress analysis",
        "get_quiz_performance_summary": "Quiz performance summary",
        "get_learning_activity_summary": "Learning activity summary",
        "get_quiz_performance_trend": "Performance trend analysis",
        "get_personalized_recommendations": "Personalized recommendations",
        "get_learning_topic_assessment": "Topic assessments",
        "get_adaptive_quiz_plans": "Adaptive quiz recommendations",
        "get_topic_quiz_difficulty": "Topic-specific quiz difficulty",
        "get_personalized_study_plan": "Personalized study plan",
        "get_daily_study_schedule": "Daily study schedule",
        "get_study_tips": "Topic-specific study tips",
    }

    lines = [
        "### Incomplete Requested Deliverables",
        "",
        "SmartStudy could not verify completion of:",
    ]

    for tool in missing:
        lines.append(f"- {labels.get(tool, tool)}")

    if (
        intent.dependent_difficulty
        and get_verified_weakest_topic(cached_results) is None
    ):
        lines.append(
            "An adequately assessed weakest topic could not be established."
        )

    return "\n".join(lines)

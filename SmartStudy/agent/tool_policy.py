"""Conservative request-specific tool authorization."""

import re

from agent.workflow_analyzer import normalize_request


PERSONAL_TOOLS = frozenset({
    "get_student_progress",
    "get_quiz_performance_summary",
    "get_learning_activity_summary",
    "get_quiz_performance_trend",
    "get_personalized_recommendations",
    "get_learning_topic_assessment",
    "get_adaptive_quiz_plans",
    "get_topic_quiz_difficulty",
    "get_personalized_study_plan",
    "get_daily_study_schedule",
})


def is_clear_academic_request(question, intent):
    """Identify direct, non-personal academic explanations."""

    if intent.requires_tools:
        return False

    text = normalize_request(question)

    personal_or_ambiguous = re.search(
        r"\b(my|me|personalized|progress|performance|"
        r"recommend|revise|revision|study plan|"
        r"schedule|history|difficulty|weakest|"
        r"practice|practise)\b",
        text,
    )

    if personal_or_ambiguous:
        return False

    # Compound requests may contain additional requirements.
    if re.search(r"\b(and|also|then)\b", text):
        return False

    return bool(
        re.match(
            r"^(explain|define|describe|compare|calculate|"
            r"solve|what is|what are|how does|how do)\b",
            text,
        )
    )


def validate_tool_authorization(question, intent, name):
    """Block unnecessary personal data access for clear requests."""

    if question is None or intent is None:
        return

    if (
        name in PERSONAL_TOOLS
        and is_clear_academic_request(question, intent)
    ):
        raise ValueError(
            "Personal learning tools are unnecessary "
            "for this academic request."
        )

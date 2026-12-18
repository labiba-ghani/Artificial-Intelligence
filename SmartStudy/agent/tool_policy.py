"""Request-specific learning tool authorization."""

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

LEARNING_TOOLS = PERSONAL_TOOLS | {"get_study_tips"}


PERSONAL_REQUEST_PATTERN = (
    r"\b("
    r"my\s+(?:overall\s+|learning\s+|quiz\s+)?"
    r"(?:progress|performance|accuracy|results|history|"
    r"scores?|weakest|topics|activity|activities)"
    r"|personalized"
    r"|what should i (?:revise|study|practice|practise)"
    r"|what to (?:study|revise|practice|practise)"
    r"|what i should (?:study|revise|practice|practise)"
    r"|am i improving"
    r"|have i improved"
    r"|(?:study|revision|daily|weekly)\s+(?:plan|schedule)"
    r"|study tips"
    r"|tips (?:for|on|about|to)"
    r"|(?:study|revision|learning) advice"
    r"|revision priorities"
    r"|recommendations?"
    r")\b"
)


ACADEMIC_REQUEST_PATTERN = (
    r"^(?:please\s+)?"
    r"(?:(?:can|could|would)\s+you\s+)?"
    r"(?:"
    r"explain|define|describe|compare|contrast|"
    r"calculate|compute|evaluate|solve|"
    r"differentiate|integrate|simplify|derive|"
    r"prove|demonstrate|discuss|teach|"
    r"find|determine|identify|list|state|"
    r"give|show|tell|"
    r"what|why|how|when|which|"
    r"is|are|does|do|can|must|should|could|would|will|has|have"
    r")\b"
)


def is_clear_academic_request(question, intent):
    """Identify academic requests that do not need learning tools."""

    if intent.requires_tools:
        return False

    text = normalize_request(question)

    if re.search(PERSONAL_REQUEST_PATTERN, text):
        return False

    return bool(
        re.match(ACADEMIC_REQUEST_PATTERN, text)
    )


def validate_tool_authorization(question, intent, name):
    """Prevent unrelated learning tool execution."""

    if question is None or intent is None:
        return

    if (
        name in LEARNING_TOOLS
        and is_clear_academic_request(question, intent)
    ):
        raise ValueError(
            "Learning tools are unnecessary "
            "for this academic request."
        )

    # Ambiguous requests must not automatically grant
    # access to private learning records.
    if name in PERSONAL_TOOLS:

        text = normalize_request(question)

        explicitly_personal = bool(
            re.search(PERSONAL_REQUEST_PATTERN, text)
        )

        if not intent.requires_tools and not explicitly_personal:

            raise ValueError(
                "Personal learning-data access requires "
                "an explicit personalized request."
            )
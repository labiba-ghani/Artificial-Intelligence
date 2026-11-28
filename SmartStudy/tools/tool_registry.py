
# ---------------------------------------------------------
# SmartStudy - Centralized Agent Tool Registry
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

from tools.study_tools import (
    get_student_progress,
    get_study_tips,
)
from services.analytics_service import (
    get_quiz_performance_summary,
    get_learning_activity_summary,
    get_quiz_performance_trend,
)
from services.recommendation_service import (
    get_display_recommendations,
)
from services.weak_topic_service import (
    get_learning_topic_assessment,
)

from services.adaptive_learning_service import (
    get_adaptive_quiz_plans,
)

from services.adaptive_quiz_service import (
    get_topic_quiz_difficulty,
)
from services.study_plan_service import (
    get_personalized_study_plan,
    get_daily_study_schedule,
)
from tools.tool_validator import validate_tool_arguments
# Register the tools available to the SmartStudy agent.
TOOL_FUNCTIONS = {
    "get_student_progress": get_student_progress,
    "get_study_tips": get_study_tips,
    "get_quiz_performance_summary": get_quiz_performance_summary,
    "get_learning_activity_summary": get_learning_activity_summary,
    "get_quiz_performance_trend": get_quiz_performance_trend,
    "get_personalized_recommendations": get_display_recommendations,
    "get_learning_topic_assessment": get_learning_topic_assessment,
    "get_adaptive_quiz_plans": get_adaptive_quiz_plans,
    "get_topic_quiz_difficulty": get_topic_quiz_difficulty,
    "get_personalized_study_plan": get_personalized_study_plan,
    "get_daily_study_schedule": get_daily_study_schedule,
}


def get_registered_tools():
    """Return the names of all registered agent tools."""

    return list(TOOL_FUNCTIONS.keys())


def execute_tool(name: str, arguments=None):
    """Validate and execute a registered agent tool."""

    if name not in TOOL_FUNCTIONS:
        raise ValueError(f"Unknown tool: {name}")

    if arguments is None:
        arguments = {}

    if not isinstance(arguments, dict):
        raise ValueError("Tool arguments must be a dictionary.")

    tool_function = TOOL_FUNCTIONS[name]

    return tool_function(**arguments)

def execute_agent_tool(name: str, arguments=None):
    """
    Validate AI-generated arguments before executing
    a registered learning tool.
    """

    validated_arguments = validate_tool_arguments(
        name,
        arguments
    )

    return execute_tool(name, validated_arguments)
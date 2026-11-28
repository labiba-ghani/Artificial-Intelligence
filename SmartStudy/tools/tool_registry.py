
# ---------------------------------------------------------
# SmartStudy - Centralized Agent Tool Registry
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

from tools.study_tools import (
    get_student_progress,
    get_study_tips,
)


# Register the tools available to the SmartStudy agent.
TOOL_FUNCTIONS = {
    "get_student_progress": get_student_progress,
    "get_study_tips": get_study_tips,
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

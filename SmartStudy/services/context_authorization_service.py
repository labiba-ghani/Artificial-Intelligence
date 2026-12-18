"""Prevent contextual rewriting from expanding learning-data access."""

import re

from agent.workflow_analyzer import (
    analyze_workflow,
    normalize_request,
)

from agent.tool_policy import PERSONAL_REQUEST_PATTERN


class ContextAuthorizationError(ValueError):
    """A contextual rewrite introduced unauthorized access."""


def requests_personal_information(question: str) -> bool:
    """Identify requests that may require personal learning data."""

    text = normalize_request(question)

    intent = analyze_workflow(question)

    return bool(
        intent.requires_tools
        or re.search(PERSONAL_REQUEST_PATTERN, text)
    )


def validate_contextual_authorization(
    original_question: str,
    resolved_question: str,
) -> str:
    """Ensure contextual rewriting cannot expand tool permissions."""

    original_intent = analyze_workflow(original_question)
    resolved_intent = analyze_workflow(resolved_question)

    original_tools = set(original_intent.required_tools)
    resolved_tools = set(resolved_intent.required_tools)

    if resolved_tools - original_tools:
        raise ContextAuthorizationError(
            "The contextual rewrite introduced an "
            "unrequested learning-data operation."
        )

    if (
        requests_personal_information(resolved_question)
        and not requests_personal_information(original_question)
    ):
        raise ContextAuthorizationError(
            "The contextual rewrite introduced an "
            "unrequested personalized operation."
        )

    return resolved_question
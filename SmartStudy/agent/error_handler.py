# ---------------------------------------------------------
# SmartStudy - Agent Error Handling
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import logging

from groq import RateLimitError


logger = logging.getLogger(__name__)


def create_tool_error(tool_name, message, error_type="tool_error"):
    """
    Create a standardized error response for failed tools.
    """

    return {
        "success": False,
        "tool": tool_name,
        "error_type": error_type,
        "error": message
    }


def handle_tool_exception(tool_name, exception):
    """
    Convert tool execution exceptions into structured
    error responses without terminating the agent.
    """

    if isinstance(exception, ValueError):

        return create_tool_error(
            tool_name=tool_name,
            message=str(exception),
            error_type="validation_error"
        )

    # Log unexpected failures for debugging.
    logger.error(
        "Tool execution failed: %s",
        tool_name,
        exc_info=exception
    )

    return create_tool_error(
        tool_name=tool_name,
        message="The requested tool could not complete its operation.",
        error_type="execution_error"
    )


def is_groq_rate_limit_error(exception):
    """
    Determine whether an exception represents a
    Groq API rate-limit failure.
    """

    return isinstance(exception, RateLimitError)


def handle_provider_exception(provider, exception):
    """
    Convert AI provider failures into helpful,
    user-friendly fallback responses.
    """

    # Handle Groq rate-limit errors separately.
    if provider == "groq" and is_groq_rate_limit_error(exception):

        # Avoid logging potentially sensitive provider details.
        logger.error(
            "Groq API rate limit reached (HTTP 429)."
        )

        return (
            "SmartStudy could not complete your request because "
            "Groq's API rate limit has been reached. "
            "Please wait a short while and try again. "
            "You can also select Ollama as an alternative."
        )

    # Record technical details for other provider failures.
    logger.error(
        "AI provider failed: %s",
        provider,
        exc_info=exception
    )

    if provider == "groq":

        return (
            "SmartStudy could not complete your request "
            "using Groq. Please check your API configuration "
            "and internet connection, then try again. "
            "You can also select Ollama as an alternative."
        )

    elif provider == "ollama":

        return (
            "SmartStudy could not complete your request "
            "using Ollama. Please ensure Ollama is running "
            "and the required AI model is installed. "
            "You can also select Groq as an alternative."
        )

    return (
        "SmartStudy encountered an unexpected error. "
        "Please try again."
    )


def ensure_valid_response(response, provider):
    """
    Ensure that the AI provider returns a meaningful
    text response instead of an empty answer.
    """

    if isinstance(response, str) and response.strip():
        return response.strip()

    logger.warning(
        "Empty or invalid AI response received from: %s",
        provider
    )

    return (
        f"SmartStudy received an empty or invalid response "
        f"from {provider.capitalize()}. "
        "Please try again or select another AI provider."
    )
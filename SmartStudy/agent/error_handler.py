# ---------------------------------------------------------
# SmartStudy - Agent Error Handling
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import logging

from groq import RateLimitError
from agent.tool_logger import sanitize_tool_name


logger = logging.getLogger(__name__)


def create_tool_error(tool_name, message, error_type="tool_error"):
    """
    Create a standardized error response for failed tools.
    """

    return {
        "success": False,
        "tool": sanitize_tool_name(tool_name),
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
            message="The requested tool failed validation.",
            error_type="validation_error"
        )

    # Log unexpected failures without exposing sensitive
    # tool names, exception messages or tracebacks.
    logger.error(
        "Tool execution failed: %s | Exception type: %s",
        sanitize_tool_name(tool_name),
        type(exception).__name__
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


def classify_provider_failure(exception):
    """Classify common provider failures without exposing details."""

    exception_names = {
        cls.__name__
        for cls in type(exception).__mro__
    }

    timeout_types = {
        "TimeoutError",
        "TimeoutException",
        "APITimeoutError",
        "ReadTimeout",
        "ConnectTimeout",
        "WriteTimeout",
        "PoolTimeout",
    }

    connection_types = {
        "ConnectionError",
        "APIConnectionError",
        "ConnectError",
        "NetworkError",
        "RemoteProtocolError",
    }

    if exception_names & timeout_types:
        return "timeout"

    if exception_names & connection_types:
        return "connection"

    return "unexpected"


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

    # Record safe diagnostic information without exposing
    # exception messages or complete tracebacks.
    logger.error(
        "AI provider failed: %s | Exception type: %s",
        provider if provider in ("groq", "ollama") else "unknown",
        type(exception).__name__
    )

    failure_type = classify_provider_failure(exception)

    if provider in ("groq", "ollama"):
        provider_name = (
            "Groq" if provider == "groq" else "Ollama"
        )

        alternative = (
            "Ollama" if provider == "groq" else "Groq"
        )

        if failure_type == "timeout":
            return (
                f"SmartStudy could not complete your request "
                f"because {provider_name} took too long to respond. "
                "Please try again with a shorter request, "
                f"or select {alternative}."
            )

        if failure_type == "connection":
            guidance = (
                "Check your internet connection and API configuration."
                if provider == "groq"
                else "Check that Ollama is running and accessible."
            )

            return (
                f"SmartStudy could not complete your request "
                f"because the connection to {provider_name} failed. "
                f"{guidance} "
                f"Please try again or select {alternative}."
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

    # Record only recognized provider names in logs.
    logger.warning(
        "Empty or invalid AI response received from: %s",
        provider if provider in ("groq", "ollama") else "unknown"
    )

    return (
        f"SmartStudy received an empty or invalid response "
        f"from {provider.capitalize()}. "
        "Please try again or select another AI provider."
    )
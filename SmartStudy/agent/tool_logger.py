# ---------------------------------------------------------
# SmartStudy - Centralized Tool Execution Logger
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import logging
import math
import os

from time import perf_counter
from tools.tool_schemas import TOOL_SCHEMAS


logger = logging.getLogger(__name__)


# Arguments approved for structured logging.
SAFE_ARGUMENT_NAMES = {
    "topic",
    "total_minutes",
    "minutes_per_day",
    "number_of_days"
}


# Registered tool names approved for logging.
SAFE_TOOL_NAMES = {
    schema["function"]["name"]
    for schema in TOOL_SCHEMAS
}


# Maximum permitted length of logged text values.
MAX_LOG_VALUE_LENGTH = 100


def sanitize_tool_name(tool_name):
    """
    Prevent unrecognized tool names from exposing
    potentially sensitive information.
    """

    if (
        isinstance(tool_name, str)
        and tool_name in SAFE_TOOL_NAMES
    ):

        return tool_name

    return "[UNKNOWN_TOOL]"


def sanitize_arguments(arguments):
    """
    Prepare a privacy-conscious copy of tool arguments
    without modifying the original arguments.
    """

    if not isinstance(arguments, dict):

        return {}

    safe_arguments = {}

    # Topic logging is disabled by default.
    log_topics = (
        os.getenv("SMARTSTUDY_LOG_TOPICS", "false")
        .strip()
        .lower() == "true"
    )

    for key, value in arguments.items():

        # Exclude unapproved argument names entirely.
        if key not in SAFE_ARGUMENT_NAMES:

            continue

        # Protect potentially sensitive topic text.
        if key == "topic":

            if not log_topics:

                safe_arguments[key] = "[REDACTED]"

            elif isinstance(value, str):

                safe_value = "".join(
                    character
                    if character.isprintable()
                    else " "
                    for character in value
                )

                safe_arguments[key] = (
                    safe_value[:MAX_LOG_VALUE_LENGTH]
                )

            else:

                safe_arguments[key] = "[REDACTED]"

            continue

        # Reject Boolean values as numeric arguments.
        if isinstance(value, bool):

            safe_arguments[key] = "[REDACTED]"

        elif isinstance(value, int):

            safe_arguments[key] = value

        elif (
            isinstance(value, float)
            and math.isfinite(value)
        ):

            safe_arguments[key] = value

        else:

            safe_arguments[key] = "[REDACTED]"

    return safe_arguments


def summarize_result(result):
    """
    Describe the structure of a tool result without
    exposing its actual contents.
    """

    if isinstance(result, dict):

        return {
            "type": "dictionary",
            "field_count": len(result)
        }

    if isinstance(result, list):

        return {
            "type": "list",
            "item_count": len(result)
        }

    if isinstance(result, str):

        return {
            "type": "string",
            "character_count": len(result)
        }

    if result is None:

        return {
            "type": "none"
        }

    return {
        "type": type(result).__name__
    }


def start_execution_timer():
    """
    Start a high-resolution execution timer.
    """

    return perf_counter()


def get_execution_duration(start_time):
    """
    Calculate elapsed execution time in seconds.
    """

    return perf_counter() - start_time


def log_tool_execution(
    tool_name,
    arguments,
    status,
    duration=None,
    result=None
):
    """
    Record a structured tool execution event while
    protecting sensitive information.
    """

    event = {
        "tool": sanitize_tool_name(tool_name),
        "arguments": sanitize_arguments(arguments),
        "status": status
    }

    if duration is not None:

        event["duration_seconds"] = round(
            duration,
            6
        )

    if result is not None:

        event["result_summary"] = summarize_result(
            result
        )

    log_message = json.dumps(
        event,
        sort_keys=True
    )

    if status in (
        "ERROR",
        "VALIDATION_ERROR",
        "INVALID_JSON",
        "EXECUTION_LIMIT"
    ):

        logger.warning(
            "[Agent Tool] %s",
            log_message
        )

    else:

        logger.info(
            "[Agent Tool] %s",
            log_message
        )
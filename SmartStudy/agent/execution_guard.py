# ---------------------------------------------------------
# SmartStudy - Agent Execution Safeguards
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json

from agent.tool_policy import validate_tool_authorization

from agent.workflow_verifier import validate_workflow_dependency

from tools.tool_registry import execute_agent_tool
from tools.tool_validator import validate_tool_arguments

from agent.error_handler import (
    create_tool_error,
    handle_tool_exception
)

from agent.tool_logger import (
    start_execution_timer,
    get_execution_duration,
    log_tool_execution
)


MAX_TOOL_CALLS = 10


class ExecutionGuard:
    """
    Control tool execution within a single agent request.

    Limits total tool-call attempts, reuses successful
    results, handles execution failures and records
    structured tool execution events.
    """

    def __init__(self, intent=None, question=None):

        self.intent = intent
        self.question = question
        self.tool_call_count = 0
        self.cached_results = {}
        self.failed_attempts = []

    def execute(self, name, arguments=None):
        """Execute a tool and retain unsuccessful attempts."""

        result = self._execute(name, arguments)

        if (
            isinstance(result, dict)
            and result.get("success") is False
        ):
            from agent.tool_logger import sanitize_tool_name

            self.failed_attempts.append({
                "tool": sanitize_tool_name(name)
            })

        return result

    def _execute(self, name, arguments=None):

        # Start measuring the complete tool attempt.
        start_time = start_execution_timer()

        # Keep unvalidated arguments out of execution logs.
        validated_arguments = {}

        # Prevent excessive tool calls.
        if self.tool_call_count >= MAX_TOOL_CALLS:

            result = create_tool_error(
                tool_name=name,
                message="Maximum tool-call limit reached.",
                error_type="execution_limit"
            )

            log_tool_execution(
                tool_name=name,
                arguments=validated_arguments,
                status="EXECUTION_LIMIT",
                duration=get_execution_duration(start_time),
                result=result
            )

            return result

        # Count every accepted attempt.
        self.tool_call_count += 1

        try:

            # Convert JSON strings into Python dictionaries.
            if isinstance(arguments, str):

                try:

                    arguments = json.loads(arguments)

                except json.JSONDecodeError:

                    result = create_tool_error(
                        tool_name=name,
                        message="Tool arguments contain invalid JSON.",
                        error_type="invalid_json"
                    )

                    log_tool_execution(
                        tool_name=name,
                        arguments=validated_arguments,
                        status="INVALID_JSON",
                        duration=get_execution_duration(start_time),
                        result=result
                    )

                    return result

            # Validate arguments before checking the cache.
            validated_arguments = validate_tool_arguments(
                name,
                arguments
            )

            # Prevent unnecessary personal learning data access.
            validate_tool_authorization(
                self.question,
                self.intent,
                name
            )

            # Verify request-specific dependencies before execution.
            validate_workflow_dependency(
                self.intent,
                name,
                validated_arguments,
                self.cached_results
            )

            # Generate a consistent request identifier.
            tool_key = (
                name,
                json.dumps(
                    validated_arguments,
                    sort_keys=True
                )
            )

            # Reuse an existing successful result.
            if tool_key in self.cached_results:

                result = self.cached_results[tool_key]

                log_tool_execution(
                    tool_name=name,
                    arguments=validated_arguments,
                    status="CACHE_HIT",
                    duration=get_execution_duration(start_time),
                    result=result
                )

                return result

            # Reuse information from comprehensive progress.
            progress_key = ("get_student_progress", "{}")

            overlapping_fields = {
                "get_quiz_performance_summary": "overall_performance",
                "get_learning_topic_assessment": "topic_assessments",
            }

            progress = self.cached_results.get(progress_key)
            field = overlapping_fields.get(name)

            if (
                field
                and isinstance(progress, dict)
                and progress.get("success") is not False
                and field in progress
                and progress[field] is not None
            ):
                result = progress[field]

                log_tool_execution(
                    tool_name=name,
                    arguments=validated_arguments,
                    status="CACHE_HIT",
                    duration=get_execution_duration(start_time),
                    result=result
                )

                return result

            # Execute the validated tool.
            result = execute_agent_tool(
                name,
                validated_arguments
            )

            # Do not cache explicitly failed tool results.
            if (
                isinstance(result, dict)
                and result.get("success") is False
            ):

                log_tool_execution(
                    tool_name=name,
                    arguments=validated_arguments,
                    status="ERROR",
                    duration=get_execution_duration(start_time),
                    result=result
                )

                return result

            # Store the successful result.
            self.cached_results[tool_key] = result

            log_tool_execution(
                tool_name=name,
                arguments=validated_arguments,
                status="SUCCESS",
                duration=get_execution_duration(start_time),
                result=result
            )

            return result

        except Exception as exception:

            # Return a structured error instead of
            # terminating the entire agent workflow.
            result = handle_tool_exception(
                name,
                exception
            )

            if result.get("error_type") == "validation_error":

                status = "VALIDATION_ERROR"

            else:

                status = "ERROR"

            log_tool_execution(
                tool_name=name,
                arguments=validated_arguments,
                status=status,
                duration=get_execution_duration(start_time),
                result=result
            )

            return result

    def limit_reached(self):
        """
        Check whether the tool-call limit has been reached.
        """

        return self.tool_call_count >= MAX_TOOL_CALLS
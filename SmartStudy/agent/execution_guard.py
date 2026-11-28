# ---------------------------------------------------------
# SmartStudy - Agent Execution Safeguards
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json

from tools.tool_registry import execute_agent_tool
from tools.tool_validator import validate_tool_arguments
from agent.error_handler import (
    create_tool_error,
    handle_tool_exception
)


MAX_TOOL_CALLS = 10


class ExecutionGuard:
    """
    Control tool execution within a single agent request.

    Limits total tool-call attempts, reuses successful
    results and handles tool execution failures.
    """

    def __init__(self):

        self.tool_call_count = 0
        self.cached_results = {}

    def execute(self, name, arguments=None):

        # Prevent excessive tool calls.
        if self.tool_call_count >= MAX_TOOL_CALLS:

            return create_tool_error(
                tool_name=name,
                message="Maximum tool-call limit reached.",
                error_type="execution_limit"
            )

        # Count every accepted attempt.
        self.tool_call_count += 1

        try:

    # Convert JSON strings into Python dictionaries.
            if isinstance(arguments, str):

                try:
                    arguments = json.loads(arguments)

                except json.JSONDecodeError:

                    return create_tool_error(
                        tool_name=name,
                        message="Tool arguments contain invalid JSON.",
                        error_type="invalid_json"
                    )

            # Validate arguments before checking the cache.
            arguments = validate_tool_arguments(
                name,
                arguments
            )

            # Generate a consistent request identifier.
            tool_key = (
                name,
                json.dumps(arguments, sort_keys=True)
            )

            # Reuse an existing successful result.
            if tool_key in self.cached_results:

                print(f"[Agent Guard] Reusing result: {name}")

                return self.cached_results[tool_key]

            # Execute the validated tool.
            result = execute_agent_tool(name, arguments)

            # Store the successful result.
            self.cached_results[tool_key] = result

            return result

        except Exception as exception:

            # Return a structured error instead of
            # terminating the entire agent workflow.
            return handle_tool_exception(name, exception)

    def limit_reached(self):
        """Check whether the tool-call limit has been reached."""

        return self.tool_call_count >= MAX_TOOL_CALLS
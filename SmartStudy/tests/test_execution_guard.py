# ---------------------------------------------------------
# SmartStudy - Automated Execution Guard Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest
from unittest.mock import patch

from agent.execution_guard import (
    ExecutionGuard,
    MAX_TOOL_CALLS
)


class TestExecutionGuard(unittest.TestCase):
    """
    Verify safe tool execution, caching, execution limits,
    argument validation and failure recovery.
    """

    def setUp(self):
        """
        Create a fresh execution guard before every test.
        """

        self.guard = ExecutionGuard()

        self.tool_name = "get_quiz_performance_summary"

        self.mock_result = {
            "total_quizzes": 6,
            "correct_answers": 3,
            "incorrect_answers": 3,
            "accuracy": 50.0
        }

    # -----------------------------------------------------
    # Initialization Tests
    # -----------------------------------------------------

    def test_initial_tool_call_count(self):
        self.assertEqual(
            self.guard.tool_call_count,
            0
        )

    def test_initial_cache_is_empty(self):
        self.assertEqual(
            self.guard.cached_results,
            {}
        )

    def test_initial_limit_not_reached(self):
        self.assertFalse(
            self.guard.limit_reached()
        )

    # -----------------------------------------------------
    # Successful Execution Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_successful_tool_execution(self, mock_execute):

        mock_execute.return_value = self.mock_result

        result = self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertEqual(result, self.mock_result)

        mock_execute.assert_called_once_with(
            self.tool_name,
            {}
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_tool_call_count_increment(self, mock_execute):

        mock_execute.return_value = self.mock_result

        self.guard.execute(self.tool_name, {})

        self.assertEqual(
            self.guard.tool_call_count,
            1
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_successful_result_is_cached(self, mock_execute):

        mock_execute.return_value = self.mock_result

        self.guard.execute(self.tool_name, {})

        self.assertEqual(
            len(self.guard.cached_results),
            1
        )

    # -----------------------------------------------------
    # Duplicate Execution and Caching Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_duplicate_tool_execution_prevention(
        self,
        mock_execute
    ):

        mock_execute.return_value = self.mock_result

        first_result = self.guard.execute(
            self.tool_name,
            {}
        )

        second_result = self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertEqual(first_result, second_result)

        mock_execute.assert_called_once()

        self.assertEqual(
            len(self.guard.cached_results),
            1
        )

        self.assertEqual(
            self.guard.tool_call_count,
            2
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_different_arguments_execute_separately(
        self,
        mock_execute
    ):

        mock_execute.return_value = {"success": True}

        self.guard.execute(
            "get_personalized_study_plan",
            {"total_minutes": 60}
        )

        self.guard.execute(
            "get_personalized_study_plan",
            {"total_minutes": 90}
        )

        self.assertEqual(mock_execute.call_count, 2)

        self.assertEqual(
            len(self.guard.cached_results),
            2
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_argument_order_does_not_affect_cache(
        self,
        mock_execute
    ):

        mock_execute.return_value = {"success": True}

        self.guard.execute(
            "get_daily_study_schedule",
            {
                "minutes_per_day": 60,
                "number_of_days": 7
            }
        )

        self.guard.execute(
            "get_daily_study_schedule",
            {
                "number_of_days": 7,
                "minutes_per_day": 60
            }
        )

        mock_execute.assert_called_once()

        self.assertEqual(
            len(self.guard.cached_results),
            1
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_cross_format_duplicate_prevention(
        self,
        mock_execute
    ):

        mock_execute.return_value = self.mock_result

        first_result = self.guard.execute(
            self.tool_name,
            "{}"
        )

        second_result = self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertEqual(first_result, second_result)

        mock_execute.assert_called_once()

    # -----------------------------------------------------
    # Execution Limit Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_execution_limit_reached(self, mock_execute):

        mock_execute.return_value = self.mock_result

        for _ in range(MAX_TOOL_CALLS):

            self.guard.execute(
                self.tool_name,
                {}
            )

        self.assertTrue(
            self.guard.limit_reached()
        )

        self.assertEqual(
            self.guard.tool_call_count,
            MAX_TOOL_CALLS
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_execution_beyond_limit_is_rejected(
        self,
        mock_execute
    ):

        mock_execute.return_value = {"success": True}

        for minutes in range(1, MAX_TOOL_CALLS + 1):

            self.guard.execute(
                "get_personalized_study_plan",
                {"total_minutes": minutes}
            )

        result = self.guard.execute(
            "get_personalized_study_plan",
            {"total_minutes": MAX_TOOL_CALLS + 1}
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "execution_limit"
        )

        self.assertEqual(
            mock_execute.call_count,
            MAX_TOOL_CALLS
        )

        self.assertEqual(
            self.guard.tool_call_count,
            MAX_TOOL_CALLS
        )

    # -----------------------------------------------------
    # Argument Validation Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_valid_json_arguments(self, mock_execute):

        mock_execute.return_value = self.mock_result

        result = self.guard.execute(
            self.tool_name,
            "{}"
        )

        self.assertEqual(result, self.mock_result)

        mock_execute.assert_called_once_with(
            self.tool_name,
            {}
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_malformed_json_rejection(self, mock_execute):

        result = self.guard.execute(
            self.tool_name,
            "{invalid_json}"
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "invalid_json"
        )

        mock_execute.assert_not_called()

        self.assertEqual(
            len(self.guard.cached_results),
            0
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_invalid_json_structure(self, mock_execute):

        result = self.guard.execute(
            self.tool_name,
            "[1, 2, 3]"
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "validation_error"
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_invalid_tool_arguments(self, mock_execute):

        result = self.guard.execute(
            "get_personalized_study_plan",
            {"total_minutes": 0}
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "validation_error"
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_unknown_tool_rejection(self, mock_execute):

        result = self.guard.execute(
            "unknown_tool",
            {}
        )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "validation_error"
        )

        mock_execute.assert_not_called()

    # -----------------------------------------------------
    # Error Handling and Recovery Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_unexpected_execution_failure(
        self,
        mock_execute
    ):

        mock_execute.side_effect = RuntimeError(
            "Simulated execution failure"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = self.guard.execute(
                self.tool_name,
                {}
            )

        self.assertFalse(result["success"])

        self.assertEqual(
            result["error_type"],
            "execution_error"
        )

        self.assertEqual(
            len(self.guard.cached_results),
            0
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_failed_request_consumes_execution_budget(
        self,
        mock_execute
    ):

        self.guard.execute(
            self.tool_name,
            "{invalid_json}"
        )

        self.assertEqual(
            self.guard.tool_call_count,
            1
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_recovery_after_invalid_json(self, mock_execute):

        mock_execute.return_value = self.mock_result

        failed_result = self.guard.execute(
            self.tool_name,
            "{invalid_json}"
        )

        successful_result = self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertFalse(failed_result["success"])

        self.assertEqual(
            successful_result,
            self.mock_result
        )

        mock_execute.assert_called_once()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_recovery_after_execution_failure(
        self,
        mock_execute
    ):

        mock_execute.side_effect = [
            RuntimeError("Simulated failure"),
            self.mock_result
        ]

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            failed_result = self.guard.execute(
                self.tool_name,
                {}
            )

        successful_result = self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertFalse(failed_result["success"])

        self.assertEqual(
            successful_result,
            self.mock_result
        )

        self.assertEqual(
            mock_execute.call_count,
            2
        )

        self.assertEqual(
            len(self.guard.cached_results),
            1
        )

    # -----------------------------------------------------
    # Independent Execution Guard Tests
    # -----------------------------------------------------

    @patch("agent.execution_guard.execute_agent_tool")
    def test_independent_guard_instances(self, mock_execute):

        mock_execute.return_value = self.mock_result

        second_guard = ExecutionGuard()

        self.guard.execute(
            self.tool_name,
            {}
        )

        self.assertEqual(
            second_guard.tool_call_count,
            0
        )

        self.assertEqual(
            second_guard.cached_results,
            {}
        )

        second_guard.execute(
            self.tool_name,
            {}
        )

        self.assertEqual(
            mock_execute.call_count,
            2
        )


# Run the tests when executed directly.
if __name__ == "__main__":
    unittest.main()
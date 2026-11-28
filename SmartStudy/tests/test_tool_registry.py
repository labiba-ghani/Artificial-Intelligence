# ---------------------------------------------------------
# SmartStudy - Automated Tool Registry Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from unittest.mock import patch, MagicMock

from tools.tool_registry import (
    TOOL_FUNCTIONS,
    get_registered_tools,
    execute_tool,
    execute_agent_tool
)

from tools.tool_schemas import TOOL_SCHEMAS


class TestToolRegistry(unittest.TestCase):
    """
    Verify centralized tool registration, execution
    and AI-generated argument validation.
    """

    # -----------------------------------------------------
    # Tool Registration Tests
    # -----------------------------------------------------

    def test_registered_tool_count(self):

        self.assertEqual(
            len(get_registered_tools()),
            11
        )

    def test_expected_tools_are_registered(self):

        expected_tools = {
            "get_student_progress",
            "get_study_tips",
            "get_quiz_performance_summary",
            "get_learning_activity_summary",
            "get_quiz_performance_trend",
            "get_personalized_recommendations",
            "get_learning_topic_assessment",
            "get_adaptive_quiz_plans",
            "get_topic_quiz_difficulty",
            "get_personalized_study_plan",
            "get_daily_study_schedule"
        }

        self.assertEqual(
            set(get_registered_tools()),
            expected_tools
        )

    def test_all_registered_tools_are_callable(self):

        for name, function in TOOL_FUNCTIONS.items():

            with self.subTest(tool=name):

                self.assertTrue(callable(function))

    def test_registry_matches_tool_schemas(self):

        schema_names = [
            schema["function"]["name"]
            for schema in TOOL_SCHEMAS
        ]

        self.assertEqual(
            set(get_registered_tools()),
            set(schema_names)
        )

        self.assertEqual(
            len(schema_names),
            len(set(schema_names))
        )

    def test_registered_tool_list_is_independent(self):

        registered_tools = get_registered_tools()

        registered_tools.clear()

        self.assertEqual(
            len(get_registered_tools()),
            11
        )

    # -----------------------------------------------------
    # Tool Execution Tests
    # -----------------------------------------------------

    def test_execute_tool_without_arguments(self):

        mock_tool = MagicMock(
            return_value={"accuracy": 75.0}
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_quiz_performance_summary": mock_tool}
        ):

            result = execute_tool(
                "get_quiz_performance_summary"
            )

        self.assertEqual(
            result,
            {"accuracy": 75.0}
        )

        mock_tool.assert_called_once_with()

    def test_execute_tool_with_empty_arguments(self):

        mock_tool = MagicMock(
            return_value={"total_interactions": 10}
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_learning_activity_summary": mock_tool}
        ):

            result = execute_tool(
                "get_learning_activity_summary",
                {}
            )

        self.assertEqual(
            result,
            {"total_interactions": 10}
        )

        mock_tool.assert_called_once_with()

    def test_execute_tool_with_arguments(self):

        mock_tool = MagicMock(
            return_value="Practise graph traversal."
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_study_tips": mock_tool}
        ):

            result = execute_tool(
                "get_study_tips",
                {"topic": "BFS"}
            )

        self.assertEqual(
            result,
            "Practise graph traversal."
        )

        mock_tool.assert_called_once_with(
            topic="BFS"
        )

    def test_execute_tool_with_multiple_arguments(self):

        mock_tool = MagicMock(return_value=[])

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_daily_study_schedule": mock_tool}
        ):

            result = execute_tool(
                "get_daily_study_schedule",
                {
                    "minutes_per_day": 60,
                    "number_of_days": 7
                }
            )

        self.assertEqual(result, [])

        mock_tool.assert_called_once_with(
            minutes_per_day=60,
            number_of_days=7
        )

    # -----------------------------------------------------
    # Invalid Tool Execution Tests
    # -----------------------------------------------------

    def test_unknown_tool_rejection(self):

        with self.assertRaisesRegex(
            ValueError,
            "Unknown tool"
        ):

            execute_tool("unknown_tool")

    def test_invalid_argument_structure(self):

        invalid_arguments = [
            [],
            "invalid arguments",
            123,
            True
        ]

        for arguments in invalid_arguments:

            with self.subTest(arguments=arguments):

                with self.assertRaisesRegex(
                    ValueError,
                    "Tool arguments must be a dictionary"
                ):

                    execute_tool(
                        "get_student_progress",
                        arguments
                    )

    def test_tool_execution_exception_propagates(self):

        mock_tool = MagicMock(
            side_effect=RuntimeError(
                "Simulated service failure"
            )
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_student_progress": mock_tool}
        ):

            with self.assertRaisesRegex(
                RuntimeError,
                "Simulated service failure"
            ):

                execute_tool("get_student_progress")

    # -----------------------------------------------------
    # Validated Agent Tool Execution Tests
    # -----------------------------------------------------

    def test_execute_agent_tool_without_arguments(self):

        mock_tool = MagicMock(
            return_value={"accuracy": 80.0}
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_quiz_performance_summary": mock_tool}
        ):

            result = execute_agent_tool(
                "get_quiz_performance_summary"
            )

        self.assertEqual(
            result,
            {"accuracy": 80.0}
        )

        mock_tool.assert_called_once_with()

    def test_execute_agent_tool_with_valid_arguments(self):

        mock_tool = MagicMock(
            return_value=[
                {
                    "topic": "Primary Keys",
                    "minutes": 60
                }
            ]
        )

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_personalized_study_plan": mock_tool}
        ):

            result = execute_agent_tool(
                "get_personalized_study_plan",
                {"total_minutes": 60}
            )

        self.assertEqual(
            result,
            [
                {
                    "topic": "Primary Keys",
                    "minutes": 60
                }
            ]
        )

        mock_tool.assert_called_once_with(
            total_minutes=60
        )

    def test_execute_agent_tool_rejects_invalid_values(self):

        mock_tool = MagicMock()

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_personalized_study_plan": mock_tool}
        ):

            with self.assertRaises(ValueError):

                execute_agent_tool(
                    "get_personalized_study_plan",
                    {"total_minutes": 0}
                )

        mock_tool.assert_not_called()

    def test_execute_agent_tool_rejects_missing_arguments(self):

        mock_tool = MagicMock()

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_study_tips": mock_tool}
        ):

            with self.assertRaises(ValueError):

                execute_agent_tool(
                    "get_study_tips",
                    {}
                )

        mock_tool.assert_not_called()

    def test_execute_agent_tool_rejects_unexpected_arguments(self):

        mock_tool = MagicMock()

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_personalized_study_plan": mock_tool}
        ):

            with self.assertRaises(ValueError):

                execute_agent_tool(
                    "get_personalized_study_plan",
                    {
                        "total_minutes": 60,
                        "min_attempts": 1
                    }
                )

        mock_tool.assert_not_called()

    def test_execute_agent_tool_rejects_unknown_tool(self):

        with self.assertRaisesRegex(
            ValueError,
            "Unknown tool"
        ):

            execute_agent_tool("unknown_tool")

    # -----------------------------------------------------
    # Internal and AI Tool Access Tests
    # -----------------------------------------------------

    def test_internal_tool_accepts_service_arguments(self):

        mock_tool = MagicMock(return_value=[])

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_personalized_study_plan": mock_tool}
        ):

            result = execute_tool(
                "get_personalized_study_plan",
                {
                    "total_minutes": 60,
                    "min_attempts": 3
                }
            )

        self.assertEqual(result, [])

        mock_tool.assert_called_once_with(
            total_minutes=60,
            min_attempts=3
        )

    def test_agent_arguments_remain_unchanged(self):

        mock_tool = MagicMock(return_value=[])

        arguments = {"total_minutes": 60}

        with patch.dict(
            TOOL_FUNCTIONS,
            {"get_personalized_study_plan": mock_tool}
        ):

            execute_agent_tool(
                "get_personalized_study_plan",
                arguments
            )

        self.assertEqual(
            arguments,
            {"total_minutes": 60}
        )


if __name__ == "__main__":
    unittest.main()
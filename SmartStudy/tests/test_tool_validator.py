# ---------------------------------------------------------
# SmartStudy - Automated Tool Validator Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from tools.tool_validator import validate_tool_arguments


class TestToolValidator(unittest.TestCase):
    """
    Verify tool argument validation and schema constraints.
    """

    def test_valid_tool_without_arguments(self):
        result = validate_tool_arguments(
            "get_quiz_performance_summary",
            {}
        )

        self.assertEqual(result, {})

    def test_valid_topic_argument(self):
        arguments = {"topic": "Primary Keys"}

        result = validate_tool_arguments(
            "get_study_tips",
            arguments
        )

        self.assertEqual(result, arguments)

    def test_valid_study_schedule_arguments(self):
        arguments = {
            "minutes_per_day": 60,
            "number_of_days": 7
        }

        result = validate_tool_arguments(
            "get_daily_study_schedule",
            arguments
        )

        self.assertEqual(result, arguments)

    def test_missing_required_argument(self):
        with self.assertRaisesRegex(
            ValueError,
            "Missing required argument"
        ):
            validate_tool_arguments(
                "get_study_tips",
                {}
            )

    def test_unexpected_argument(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unexpected argument"
        ):
            validate_tool_arguments(
                "get_daily_study_schedule",
                {"min_attempts": 1}
            )

    def test_invalid_integer_type(self):
        with self.assertRaisesRegex(
            ValueError,
            "must be an integer"
        ):
            validate_tool_arguments(
                "get_personalized_study_plan",
                {"total_minutes": "60"}
            )

    def test_boolean_integer_rejection(self):
        with self.assertRaisesRegex(
            ValueError,
            "must be an integer"
        ):
            validate_tool_arguments(
                "get_personalized_study_plan",
                {"total_minutes": True}
            )

    def test_invalid_string_type(self):
        with self.assertRaisesRegex(
            ValueError,
            "must be a string"
        ):
            validate_tool_arguments(
                "get_study_tips",
                {"topic": 123}
            )

    def test_empty_topic_rejection(self):
        with self.assertRaisesRegex(
            ValueError,
            "cannot be empty"
        ):
            validate_tool_arguments(
                "get_study_tips",
                {"topic": "   "}
            )

    def test_minimum_value_constraint(self):
        with self.assertRaisesRegex(
            ValueError,
            "must be at least"
        ):
            validate_tool_arguments(
                "get_personalized_study_plan",
                {"total_minutes": 0}
            )

    def test_maximum_value_constraint(self):
        with self.assertRaisesRegex(
            ValueError,
            "must not exceed"
        ):
            validate_tool_arguments(
                "get_personalized_study_plan",
                {"total_minutes": 1441}
            )

    def test_maximum_schedule_days(self):
        with self.assertRaisesRegex(
            ValueError,
            "must not exceed"
        ):
            validate_tool_arguments(
                "get_daily_study_schedule",
                {"number_of_days": 31}
            )

    def test_valid_boundary_values(self):
        arguments = {
            "minutes_per_day": 1440,
            "number_of_days": 30
        }

        result = validate_tool_arguments(
            "get_daily_study_schedule",
            arguments
        )

        self.assertEqual(result, arguments)

    def test_unknown_tool_rejection(self):
        with self.assertRaisesRegex(
            ValueError,
            "Unknown tool"
        ):
            validate_tool_arguments(
                "unknown_tool",
                {}
            )

    def test_invalid_argument_structure(self):
        with self.assertRaisesRegex(
            ValueError,
            "must be a dictionary"
        ):
            validate_tool_arguments(
                "get_quiz_performance_summary",
                [1, 2, 3]
            )

    def test_default_arguments(self):
        result = validate_tool_arguments(
            "get_personalized_study_plan"
        )

        self.assertEqual(result, {})

    def test_original_arguments_remain_unchanged(self):
        arguments = {"total_minutes": 60}

        result = validate_tool_arguments(
            "get_personalized_study_plan",
            arguments
        )

        self.assertEqual(arguments, {"total_minutes": 60})
        self.assertIsNot(result, arguments)


# Run the tests when executed directly.
if __name__ == "__main__":
    unittest.main()
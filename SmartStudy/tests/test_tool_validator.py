# ---------------------------------------------------------
# SmartStudy - Automated Tool Validator Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from unittest.mock import patch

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

    # -----------------------------------------------------
    # Additional Schema Constraint Edge-Case Tests
    # -----------------------------------------------------

    def test_integer_with_minimum_only(self):
        """
        Verify that an integer parameter can have a
        minimum constraint without a maximum constraint.
        """

        mock_schema = {
            "test_minimum_only": {
                "properties": {
                    "value": {
                        "type": "integer",
                        "minimum": 1
                    }
                },
                "required": ["value"]
            }
        }

        with patch.dict(
            "tools.tool_validator.TOOL_PARAMETER_SCHEMAS",
            mock_schema
        ):
            arguments = {"value": 10000}

            result = validate_tool_arguments(
                "test_minimum_only",
                arguments
            )

            self.assertEqual(result, arguments)

            with self.assertRaisesRegex(
                ValueError,
                "must be at least"
            ):
                validate_tool_arguments(
                    "test_minimum_only",
                    {"value": 0}
                )

    def test_integer_with_maximum_only(self):
        """
        Verify that an integer parameter can have a
        maximum constraint without a minimum constraint.
        """

        mock_schema = {
            "test_maximum_only": {
                "properties": {
                    "value": {
                        "type": "integer",
                        "maximum": 100
                    }
                },
                "required": ["value"]
            }
        }

        with patch.dict(
            "tools.tool_validator.TOOL_PARAMETER_SCHEMAS",
            mock_schema
        ):
            arguments = {"value": -50}

            result = validate_tool_arguments(
                "test_maximum_only",
                arguments
            )

            self.assertEqual(result, arguments)

            with self.assertRaisesRegex(
                ValueError,
                "must not exceed"
            ):
                validate_tool_arguments(
                    "test_maximum_only",
                    {"value": 101}
                )

    def test_integer_without_range_constraints(self):
        """
        Verify integer type validation when neither
        minimum nor maximum constraints are defined.
        """

        mock_schema = {
            "test_unbounded_integer": {
                "properties": {
                    "value": {
                        "type": "integer"
                    }
                },
                "required": ["value"]
            }
        }

        with patch.dict(
            "tools.tool_validator.TOOL_PARAMETER_SCHEMAS",
            mock_schema
        ):
            for value in (-1000, 0, 1000):

                with self.subTest(value=value):

                    arguments = {"value": value}

                    result = validate_tool_arguments(
                        "test_unbounded_integer",
                        arguments
                    )

                    self.assertEqual(result, arguments)

            with self.assertRaisesRegex(
                ValueError,
                "must be an integer"
            ):
                validate_tool_arguments(
                    "test_unbounded_integer",
                    {"value": 1.5}
                )

    def test_valid_minimum_boundary_values(self):
        """
        Verify that actual study schedule parameters
        accept their exact minimum allowed values.
        """

        arguments = {
            "minutes_per_day": 1,
            "number_of_days": 1
        }

        result = validate_tool_arguments(
            "get_daily_study_schedule",
            arguments
        )

        self.assertEqual(result, arguments)

    def test_optional_schedule_arguments(self):
        """
        Verify that optional schedule parameters
        can be omitted independently.
        """

        test_cases = [
            {},
            {"minutes_per_day": 45},
            {"number_of_days": 3}
        ]

        for arguments in test_cases:

            with self.subTest(arguments=arguments):

                result = validate_tool_arguments(
                    "get_daily_study_schedule",
                    arguments
                )

                self.assertEqual(result, arguments)
        # -----------------------------------------------------
    # Unsupported Schema Type Tests
    # -----------------------------------------------------

    def test_unsupported_parameter_type_rejection(self):
        """
        Verify that unsupported parameter types cannot
        silently bypass argument validation.
        """

        for unsupported_type in (
            "boolean",
            "number",
            "array",
            "object",
            "null"
        ):

            with self.subTest(
                unsupported_type=unsupported_type
            ):

                mock_schema = {
                    "test_unsupported_type": {
                        "properties": {
                            "value": {
                                "type": unsupported_type
                            }
                        },
                        "required": ["value"]
                    }
                }

                with patch.dict(
                    "tools.tool_validator.TOOL_PARAMETER_SCHEMAS",
                    mock_schema
                ):

                    with self.assertRaisesRegex(
                        ValueError,
                        "Unsupported parameter type"
                    ):

                        validate_tool_arguments(
                            "test_unsupported_type",
                            {"value": 123}
                        )

    def test_missing_parameter_type_rejection(self):
        """
        Verify that a malformed parameter schema
        without a type is explicitly rejected.
        """

        mock_schema = {
            "test_missing_type": {
                "properties": {
                    "value": {}
                },
                "required": ["value"]
            }
        }

        with patch.dict(
            "tools.tool_validator.TOOL_PARAMETER_SCHEMAS",
            mock_schema
        ):

            with self.assertRaisesRegex(
                ValueError,
                "Unsupported parameter type"
            ):

                validate_tool_arguments(
                    "test_missing_type",
                    {"value": "Example"}
                )


# Run the tests when executed directly.
if __name__ == "__main__":
    unittest.main()
# ---------------------------------------------------------
# SmartStudy - Tool Logger Unit Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import os
import unittest

from unittest.mock import patch

from agent.tool_logger import (
    sanitize_tool_name,
    sanitize_arguments,
    summarize_result,
    start_execution_timer,
    get_execution_duration,
    log_tool_execution,
    MAX_LOG_VALUE_LENGTH
)


class TestToolLogger(unittest.TestCase):

    # -----------------------------------------------------
    # Tool Name Sanitization Tests
    # -----------------------------------------------------

    def test_registered_tool_name(self):

        result = sanitize_tool_name(
            "get_student_progress"
        )

        self.assertEqual(
            result,
            "get_student_progress"
        )

    def test_unknown_tool_name(self):

        result = sanitize_tool_name(
            "private-tool-name"
        )

        self.assertEqual(
            result,
            "[UNKNOWN_TOOL]"
        )

    def test_invalid_tool_name_types(self):

        for value in (None, 123, [], {}, True):

            with self.subTest(value=value):

                self.assertEqual(
                    sanitize_tool_name(value),
                    "[UNKNOWN_TOOL]"
                )

    # -----------------------------------------------------
    # Argument Sanitization Tests
    # -----------------------------------------------------

    def test_default_topic_redaction(self):

        with patch.dict(os.environ, {}, clear=True):

            result = sanitize_arguments({
                "topic": "primary keys"
            })

        self.assertEqual(
            result,
            {"topic": "[REDACTED]"}
        )

    def test_enabled_topic_logging(self):

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "true"}
        ):

            result = sanitize_arguments({
                "topic": "primary keys"
            })

        self.assertEqual(
            result,
            {"topic": "primary keys"}
        )

    def test_unknown_arguments_excluded(self):

        result = sanitize_arguments({
            "total_minutes": 60,
            "api_key": "secret-value",
            "private_argument": "private-value"
        })

        self.assertEqual(
            result,
            {"total_minutes": 60}
        )

    def test_numeric_arguments_preserved(self):

        result = sanitize_arguments({
            "total_minutes": 60,
            "minutes_per_day": 45,
            "number_of_days": 3
        })

        self.assertEqual(
            result,
            {
                "total_minutes": 60,
                "minutes_per_day": 45,
                "number_of_days": 3
            }
        )

    def test_boolean_argument_redaction(self):

        result = sanitize_arguments({
            "number_of_days": True
        })

        self.assertEqual(
            result,
            {"number_of_days": "[REDACTED]"}
        )

    def test_non_finite_numeric_redaction(self):

        for value in (
            float("nan"),
            float("inf"),
            float("-inf")
        ):

            with self.subTest(value=value):

                result = sanitize_arguments({
                    "total_minutes": value
                })

                self.assertEqual(
                    result,
                    {"total_minutes": "[REDACTED]"}
                )

    def test_finite_float_preserved(self):

        result = sanitize_arguments({
            "total_minutes": 45.5
        })

        self.assertEqual(
            result,
            {"total_minutes": 45.5}
        )

    def test_invalid_numeric_types(self):

        for value in ("60", None, [], {}):

            with self.subTest(value=value):

                result = sanitize_arguments({
                    "total_minutes": value
                })

                self.assertEqual(
                    result,
                    {"total_minutes": "[REDACTED]"}
                )

    def test_invalid_argument_container(self):

        for value in (None, [], "invalid", 123):

            with self.subTest(value=value):

                self.assertEqual(
                    sanitize_arguments(value),
                    {}
                )

    def test_invalid_topic_type(self):

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "true"}
        ):

            result = sanitize_arguments({
                "topic": ["private", "data"]
            })

        self.assertEqual(
            result,
            {"topic": "[REDACTED]"}
        )

    def test_topic_length_restriction(self):

        long_topic = "A" * 500

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "true"}
        ):

            result = sanitize_arguments({
                "topic": long_topic
            })

        self.assertEqual(
            len(result["topic"]),
            MAX_LOG_VALUE_LENGTH
        )

    def test_control_character_removal(self):

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "true"}
        ):

            result = sanitize_arguments({
                "topic": "primary\nkeys\tSQL"
            })

        self.assertEqual(
            result["topic"],
            "primary keys SQL"
        )

    def test_original_arguments_unchanged(self):

        arguments = {
            "topic": "primary keys",
            "total_minutes": 60,
            "api_key": "secret-value"
        }

        original_arguments = arguments.copy()

        sanitize_arguments(arguments)

        self.assertEqual(
            arguments,
            original_arguments
        )

    # -----------------------------------------------------
    # Result Summarization Tests
    # -----------------------------------------------------

    def test_dictionary_summary(self):

        result = summarize_result({
            "accuracy": 50,
            "total_quizzes": 6
        })

        self.assertEqual(
            result,
            {
                "type": "dictionary",
                "field_count": 2
            }
        )

    def test_list_summary(self):

        result = summarize_result([
            "BFS",
            "DFS",
            "A*"
        ])

        self.assertEqual(
            result,
            {
                "type": "list",
                "item_count": 3
            }
        )

    def test_string_summary(self):

        result = summarize_result("medium")

        self.assertEqual(
            result,
            {
                "type": "string",
                "character_count": 6
            }
        )

    def test_none_summary(self):

        self.assertEqual(
            summarize_result(None),
            {"type": "none"}
        )

    def test_other_result_type(self):

        self.assertEqual(
            summarize_result(100),
            {"type": "int"}
        )

    # -----------------------------------------------------
    # Execution Timing Tests
    # -----------------------------------------------------

    @patch(
        "agent.tool_logger.perf_counter",
        side_effect=[10.0, 10.25]
    )
    def test_execution_duration(self, mock_counter):

        start_time = start_execution_timer()

        duration = get_execution_duration(
            start_time
        )

        self.assertAlmostEqual(
            duration,
            0.25
        )

        self.assertEqual(
            mock_counter.call_count,
            2
        )

    # -----------------------------------------------------
    # Structured Logging Tests
    # -----------------------------------------------------

    def test_successful_execution_log(self):

        with self.assertLogs(
            "agent.tool_logger",
            level="INFO"
        ) as captured:

            log_tool_execution(
                tool_name="get_student_progress",
                arguments={},
                status="SUCCESS",
                duration=0.123456789,
                result={"accuracy": 50}
            )

        message = captured.records[0].getMessage()

        event = json.loads(
            message.removeprefix("[Agent Tool] ")
        )

        self.assertEqual(
            event["tool"],
            "get_student_progress"
        )

        self.assertEqual(
            event["status"],
            "SUCCESS"
        )

        self.assertEqual(
            event["duration_seconds"],
            0.123457
        )

        self.assertEqual(
            event["result_summary"],
            {
                "type": "dictionary",
                "field_count": 1
            }
        )

    def test_warning_execution_statuses(self):

        statuses = (
            "ERROR",
            "VALIDATION_ERROR",
            "INVALID_JSON",
            "EXECUTION_LIMIT"
        )

        for status in statuses:

            with self.subTest(status=status):

                with self.assertLogs(
                    "agent.tool_logger",
                    level="WARNING"
                ) as captured:

                    log_tool_execution(
                        tool_name="get_student_progress",
                        arguments={},
                        status=status
                    )

                self.assertEqual(
                    captured.records[0].levelname,
                    "WARNING"
                )

                self.assertIn(
                    status,
                    captured.output[0]
                )

    def test_cache_hit_logging(self):

        with self.assertLogs(
            "agent.tool_logger",
            level="INFO"
        ) as captured:

            log_tool_execution(
                tool_name="get_student_progress",
                arguments={},
                status="CACHE_HIT"
            )

        self.assertIn(
            "CACHE_HIT",
            captured.output[0]
        )

    def test_optional_logging_fields(self):

        with self.assertLogs(
            "agent.tool_logger",
            level="INFO"
        ) as captured:

            log_tool_execution(
                tool_name="get_student_progress",
                arguments={},
                status="SUCCESS"
            )

        message = captured.records[0].getMessage()

        event = json.loads(
            message.removeprefix("[Agent Tool] ")
        )

        self.assertNotIn(
            "duration_seconds",
            event
        )

        self.assertNotIn(
            "result_summary",
            event
        )

    def test_sensitive_information_not_logged(self):

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "false"}
        ):

            with self.assertLogs(
                "agent.tool_logger",
                level="INFO"
            ) as captured:

                log_tool_execution(
                    tool_name="private-tool-name",
                    arguments={
                        "topic": "private-topic",
                        "api_key": "secret-api-key"
                    },
                    status="SUCCESS",
                    result={
                        "private_result": "confidential-data"
                    }
                )

        output = captured.output[0]

        for sensitive_value in (
            "private-tool-name",
            "private-topic",
            "api_key",
            "secret-api-key",
            "private_result",
            "confidential-data"
        ):

            with self.subTest(value=sensitive_value):

                self.assertNotIn(
                    sensitive_value,
                    output
                )

        self.assertIn(
            "[UNKNOWN_TOOL]",
            output
        )

        self.assertIn(
            "[REDACTED]",
            output
        )


if __name__ == "__main__":
    unittest.main()
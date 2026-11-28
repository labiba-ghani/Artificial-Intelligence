# ---------------------------------------------------------
# SmartStudy - Logging Integration Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import logging
import os
import unittest

from unittest.mock import patch

from agent.logging_config import configure_agent_logging

from agent.execution_guard import (
    ExecutionGuard,
    MAX_TOOL_CALLS
)

from agent.error_handler import (
    handle_tool_exception,
    handle_provider_exception,
    ensure_valid_response
)


# ---------------------------------------------------------
# Logging Configuration Tests
# ---------------------------------------------------------

class TestLoggingConfiguration(unittest.TestCase):

    def setUp(self):

        self.logger = logging.getLogger("agent")

        # Preserve the original logging configuration.
        self.original_handlers = self.logger.handlers[:]
        self.original_level = self.logger.level
        self.original_propagate = self.logger.propagate

        self.logger.handlers.clear()

    def tearDown(self):

        # Remove handlers created during testing.
        for handler in self.logger.handlers[:]:

            self.logger.removeHandler(handler)
            handler.close()

        # Restore the original configuration.
        self.logger.handlers = self.original_handlers
        self.logger.setLevel(self.original_level)
        self.logger.propagate = self.original_propagate

    def test_logging_level(self):

        configure_agent_logging()

        self.assertEqual(
            self.logger.level,
            logging.INFO
        )

    def test_handler_created(self):

        configure_agent_logging()

        self.assertEqual(
            len(self.logger.handlers),
            1
        )

        self.assertIsInstance(
            self.logger.handlers[0],
            logging.StreamHandler
        )

    def test_duplicate_handler_prevention(self):

        configure_agent_logging()
        configure_agent_logging()
        configure_agent_logging()

        self.assertEqual(
            len(self.logger.handlers),
            1
        )

    def test_propagation_disabled(self):

        configure_agent_logging()

        self.assertFalse(
            self.logger.propagate
        )

    def test_root_logger_unchanged(self):

        root_logger = logging.getLogger()

        original_level = root_logger.level
        original_handlers = root_logger.handlers[:]

        configure_agent_logging()

        self.assertEqual(
            root_logger.level,
            original_level
        )

        self.assertEqual(
            root_logger.handlers,
            original_handlers
        )

    def test_handler_formatting(self):

        configure_agent_logging()

        handler = self.logger.handlers[0]

        self.assertEqual(
            handler.level,
            logging.INFO
        )

        self.assertEqual(
            handler.formatter.datefmt,
            "%Y-%m-%d %H:%M:%S"
        )


# ---------------------------------------------------------
# Execution Guard Logging Tests
# ---------------------------------------------------------

class TestExecutionGuardLogging(unittest.TestCase):

    def setUp(self):

        self.guard = ExecutionGuard()

    def extract_event(self, captured):

        message = captured.records[-1].getMessage()

        return json.loads(
            message.removeprefix("[Agent Tool] ")
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_successful_tool_execution(self, mock_execute):

        mock_execute.return_value = {
            "accuracy": 50.0
        }

        with self.assertLogs(
            "agent.tool_logger",
            level="INFO"
        ) as captured:

            result = self.guard.execute(
                "get_student_progress"
            )

        event = self.extract_event(captured)

        self.assertEqual(
            event["status"],
            "SUCCESS"
        )

        self.assertEqual(
            event["tool"],
            "get_student_progress"
        )

        self.assertEqual(
            result,
            {"accuracy": 50.0}
        )

        self.assertGreaterEqual(
            event["duration_seconds"],
            0
        )

        mock_execute.assert_called_once()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_cache_hit_logging(self, mock_execute):

        mock_execute.return_value = {
            "accuracy": 50.0
        }

        with self.assertLogs(
            "agent.tool_logger",
            level="INFO"
        ) as captured:

            self.guard.execute("get_student_progress")
            self.guard.execute("get_student_progress")

        event = self.extract_event(captured)

        self.assertEqual(
            event["status"],
            "CACHE_HIT"
        )

        self.assertEqual(
            len(captured.records),
            2
        )

        self.assertEqual(
            self.guard.tool_call_count,
            2
        )

        mock_execute.assert_called_once()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_invalid_json_logging(self, mock_execute):

        with self.assertLogs(
            "agent.tool_logger",
            level="WARNING"
        ) as captured:

            result = self.guard.execute(
                "get_topic_quiz_difficulty",
                '{"topic": "private-value"'
            )

        event = self.extract_event(captured)

        self.assertEqual(
            event["status"],
            "INVALID_JSON"
        )

        self.assertEqual(
            event["arguments"],
            {}
        )

        self.assertEqual(
            result["error_type"],
            "invalid_json"
        )

        self.assertNotIn(
            "private-value",
            captured.output[0]
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_validation_error_logging(self, mock_execute):

        with self.assertLogs(
            "agent.tool_logger",
            level="WARNING"
        ) as captured:

            result = self.guard.execute(
                "get_personalized_study_plan",
                {"total_minutes": 0}
            )

        event = self.extract_event(captured)

        self.assertEqual(
            event["status"],
            "VALIDATION_ERROR"
        )

        self.assertEqual(
            event["arguments"],
            {}
        )

        self.assertEqual(
            result["error_type"],
            "validation_error"
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_execution_limit_logging(self, mock_execute):

        self.guard.tool_call_count = MAX_TOOL_CALLS

        with self.assertLogs(
            "agent.tool_logger",
            level="WARNING"
        ) as captured:

            result = self.guard.execute(
                "get_student_progress"
            )

        event = self.extract_event(captured)

        self.assertEqual(
            event["status"],
            "EXECUTION_LIMIT"
        )

        self.assertEqual(
            result["error_type"],
            "execution_limit"
        )

        self.assertEqual(
            self.guard.tool_call_count,
            MAX_TOOL_CALLS
        )

        mock_execute.assert_not_called()

    @patch("agent.execution_guard.execute_agent_tool")
    def test_unexpected_exception_logging(self, mock_execute):

        mock_execute.side_effect = RuntimeError(
            "private-exception-message"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ) as error_logs:

            with self.assertLogs(
                "agent.tool_logger",
                level="WARNING"
            ) as tool_logs:

                result = self.guard.execute(
                    "get_student_progress"
                )

        event = self.extract_event(tool_logs)

        self.assertEqual(
            event["status"],
            "ERROR"
        )

        self.assertEqual(
            result["error_type"],
            "execution_error"
        )

        self.assertNotIn(
            "private-exception-message",
            str(error_logs.output)
        )

        self.assertNotIn(
            "private-exception-message",
            str(tool_logs.output)
        )

        self.assertEqual(
            len(self.guard.cached_results),
            0
        )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_failed_result_not_cached(self, mock_execute):

        mock_execute.return_value = {
            "success": False,
            "error": "Simulated failure"
        }

        with self.assertLogs(
            "agent.tool_logger",
            level="WARNING"
        ) as captured:

            self.guard.execute("get_student_progress")
            self.guard.execute("get_student_progress")

        self.assertEqual(
            mock_execute.call_count,
            2
        )

        self.assertEqual(
            len(self.guard.cached_results),
            0
        )

        self.assertEqual(
            len(captured.records),
            2
        )

        for record in captured.records:

            event = json.loads(
                record.getMessage().removeprefix(
                    "[Agent Tool] "
                )
            )

            self.assertEqual(
                event["status"],
                "ERROR"
            )

    @patch("agent.execution_guard.execute_agent_tool")
    def test_topic_privacy_preserves_tool_arguments(
        self,
        mock_execute
    ):

        mock_execute.return_value = "medium"

        with patch.dict(
            os.environ,
            {"SMARTSTUDY_LOG_TOPICS": "false"}
        ):

            with self.assertLogs(
                "agent.tool_logger",
                level="INFO"
            ) as captured:

                result = self.guard.execute(
                    "get_topic_quiz_difficulty",
                    {"topic": "primary keys"}
                )

        event = self.extract_event(captured)

        self.assertEqual(
            event["arguments"],
            {"topic": "[REDACTED]"}
        )

        mock_execute.assert_called_once_with(
            "get_topic_quiz_difficulty",
            {"topic": "primary keys"}
        )

        self.assertEqual(
            result,
            "medium"
        )

    def test_unknown_tool_name_protection(self):

        with self.assertLogs(
            "agent.tool_logger",
            level="WARNING"
        ) as captured:

            self.guard.execute(
                "private-unregistered-tool"
            )

        event = self.extract_event(captured)

        self.assertEqual(
            event["tool"],
            "[UNKNOWN_TOOL]"
        )

        self.assertNotIn(
            "private-unregistered-tool",
            str(captured.output)
        )


# ---------------------------------------------------------
# Error Logging Privacy Tests
# ---------------------------------------------------------

class TestErrorLoggingPrivacy(unittest.TestCase):

    def test_provider_exception_privacy(self):

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ) as captured:

            handle_provider_exception(
                "groq",
                RuntimeError("private-api-information")
            )

        output = str(captured.output)

        self.assertIn("RuntimeError", output)
        self.assertNotIn("private-api-information", output)
        self.assertIsNone(captured.records[0].exc_info)

    def test_tool_exception_privacy(self):

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ) as captured:

            handle_tool_exception(
                "private-tool-name",
                RuntimeError("private-error-details")
            )

        output = str(captured.output)

        self.assertIn("[UNKNOWN_TOOL]", output)
        self.assertIn("RuntimeError", output)
        self.assertNotIn("private-tool-name", output)
        self.assertNotIn("private-error-details", output)
        self.assertIsNone(captured.records[0].exc_info)

    def test_unknown_provider_privacy(self):

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ) as captured:

            handle_provider_exception(
                "private-provider-name",
                RuntimeError("private-error-details")
            )

        output = str(captured.output)

        self.assertIn("unknown", output)
        self.assertNotIn("private-provider-name", output)
        self.assertNotIn("private-error-details", output)

    def test_invalid_response_logging_privacy(self):

        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ) as captured:

            ensure_valid_response(
                None,
                "private-provider-name"
            )

        output = str(captured.output)

        self.assertIn("unknown", output)
        self.assertNotIn("private-provider-name", output)


if __name__ == "__main__":
    unittest.main()
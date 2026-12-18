# ---------------------------------------------------------
# SmartStudy - Automated Error Handler Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from agent.error_handler import (
    create_tool_error,
    handle_tool_exception,
    handle_provider_exception,
    ensure_valid_response
)


class TestErrorHandler(unittest.TestCase):
    """
    Verify centralized error handling and fallback behavior.
    """

    # -----------------------------------------------------
    # Structured Tool Error Tests
    # -----------------------------------------------------

    def test_default_tool_error(self):
        result = create_tool_error(
            "get_student_progress",
            "Tool failed."
        )

        self.assertEqual(result, {
            "success": False,
            "tool": "get_student_progress",
            "error_type": "tool_error",
            "error": "Tool failed."
        })

    def test_custom_tool_error_type(self):
        result = create_tool_error(
            "get_study_tips",
            "Invalid arguments.",
            "validation_error"
        )

        self.assertFalse(result["success"])
        self.assertEqual(
            result["error_type"],
            "validation_error"
        )

    # -----------------------------------------------------
    # Tool Exception Tests
    # -----------------------------------------------------

    def test_validation_exception(self):
        result = handle_tool_exception(
            "get_study_tips",
            ValueError("Missing topic.")
        )

        self.assertFalse(result["success"])
        self.assertEqual(
            result["error_type"],
            "validation_error"
        )
        self.assertEqual(
            result["error"],
            "The requested tool failed validation."
        )

    def test_unexpected_tool_exception(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_tool_exception(
                "get_student_progress",
                RuntimeError("Simulated internal failure.")
            )

        self.assertFalse(result["success"])
        self.assertEqual(
            result["error_type"],
            "execution_error"
        )
        self.assertEqual(
            result["error"],
            "The requested tool could not complete its operation."
        )

    def test_internal_error_details_not_exposed(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_tool_exception(
                "get_student_progress",
                RuntimeError("Sensitive internal information")
            )

        self.assertNotIn(
            "Sensitive internal information",
            result["error"]
        )

    # -----------------------------------------------------
    # Provider Exception Tests
    # -----------------------------------------------------

    def test_groq_connection_failure(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_provider_exception(
                "groq",
                ConnectionError("Simulated connection failure")
            )

        self.assertIn("Groq", result)
        self.assertIn("API configuration", result)
        self.assertIn("Ollama", result)

    def test_ollama_connection_failure(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_provider_exception(
                "ollama",
                ConnectionError("Simulated connection failure")
            )

        self.assertIn("Ollama", result)
        self.assertIn("running", result)
        self.assertIn("Groq", result)

    def test_groq_timeout_failure(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_provider_exception(
                "groq",
                TimeoutError("Simulated Groq timeout")
            )

        self.assertIn("Groq", result)
        self.assertIn("try again", result)

    def test_ollama_timeout_failure(self):
            with self.assertLogs(
                "agent.error_handler",
                level="ERROR"
            ):
                result = handle_provider_exception(
                    "ollama",
                    TimeoutError("Simulated Ollama timeout")
                )

            self.assertIn("Ollama", result)
            self.assertIn("too long to respond", result)
            self.assertIn("shorter request", result)
            self.assertIn("select Groq", result)

    def test_unknown_provider_fallback(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_provider_exception(
                "unknown",
                RuntimeError("Unexpected failure")
            )

        self.assertEqual(
            result,
            "SmartStudy encountered an unexpected error. "
            "Please try again."
        )

    def test_provider_error_details_not_exposed(self):
        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):
            result = handle_provider_exception(
                "groq",
                RuntimeError("Sensitive internal information")
            )

        self.assertNotIn(
            "Sensitive internal information",
            result
        )

    # -----------------------------------------------------
    # Response Validation Tests
    # -----------------------------------------------------

    def test_valid_response(self):
        result = ensure_valid_response(
            "BFS is a graph traversal algorithm.",
            "groq"
        )

        self.assertEqual(
            result,
            "BFS is a graph traversal algorithm."
        )

    def test_response_whitespace_removal(self):
        result = ensure_valid_response(
            "   SmartStudy response   ",
            "ollama"
        )

        self.assertEqual(
            result,
            "SmartStudy response"
        )

    def test_empty_response(self):
        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):
            result = ensure_valid_response("", "groq")

        self.assertIn("empty or invalid response", result)
        self.assertIn("Groq", result)

    def test_whitespace_only_response(self):
        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):
            result = ensure_valid_response("   ", "ollama")

        self.assertIn("empty or invalid response", result)
        self.assertIn("Ollama", result)

    def test_none_response(self):
        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):
            result = ensure_valid_response(None, "groq")

        self.assertIn("empty or invalid response", result)

    def test_invalid_response_type(self):
        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):
            result = ensure_valid_response(123, "ollama")

        self.assertIn("empty or invalid response", result)

    def test_multiple_invalid_response_types(self):
        invalid_responses = [
            [],
            {},
            True,
            12.5
        ]

        for response in invalid_responses:

            with self.subTest(response=response):

                with self.assertLogs(
                    "agent.error_handler",
                    level="WARNING"
                ):
                    result = ensure_valid_response(
                        response,
                        "groq"
                    )

                self.assertIn(
                    "empty or invalid response",
                    result
                )


# Run the tests when executed directly.
if __name__ == "__main__":
    unittest.main()
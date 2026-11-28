# ---------------------------------------------------------
# SmartStudy - Automated Provider Failure and Fallback Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from unittest.mock import patch

from agent.smartstudy_agent import run_agent


class TestAgentFallback(unittest.TestCase):
    """
    Verify user-facing fallback behavior and provider
    failure recovery through the public agent interface.
    """

    def setUp(self):

        self.question = "Explain database primary keys."

    # -----------------------------------------------------
    # Groq Provider Failure Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_groq_connection_failure(self, mock_agent):

        mock_agent.side_effect = ConnectionError(
            "Simulated Groq connection failure"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIsInstance(result, str)
        self.assertIn("Groq", result)
        self.assertIn("API configuration", result)
        self.assertIn("Ollama", result)

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_groq_timeout_failure(self, mock_agent):

        mock_agent.side_effect = TimeoutError(
            "Simulated Groq timeout"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIn("Groq", result)
        self.assertIn("try again", result)

    @patch("agent.smartstudy_agent.os.getenv")
    @patch("agent.smartstudy_agent.Groq")
    def test_missing_groq_api_key(
        self,
        mock_groq,
        mock_getenv
    ):

        mock_getenv.return_value = None

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIn("Groq", result)
        self.assertIn("API configuration", result)

        mock_groq.assert_not_called()

    # -----------------------------------------------------
    # Ollama Provider Failure Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_ollama_connection_failure(self, mock_agent):

        mock_agent.side_effect = ConnectionError(
            "Simulated Ollama connection failure"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertIsInstance(result, str)
        self.assertIn("Ollama", result)
        self.assertIn("running", result)
        self.assertIn("Groq", result)

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_ollama_timeout_failure(self, mock_agent):

        mock_agent.side_effect = TimeoutError(
            "Simulated Ollama timeout"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertIn("Ollama", result)
        self.assertIn("running", result)
        self.assertIn(
            "required AI model is installed",
            result
        )

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_ollama_model_unavailable(self, mock_agent):

        mock_agent.side_effect = RuntimeError(
            "Simulated model unavailable error"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertIn("Ollama", result)
        self.assertIn(
            "required AI model is installed",
            result
        )

    # -----------------------------------------------------
    # Invalid Provider Response Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_empty_groq_response(self, mock_agent):

        mock_agent.return_value = ""

        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIn(
            "empty or invalid response",
            result
        )

        self.assertIn("Groq", result)

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_empty_ollama_response(self, mock_agent):

        mock_agent.return_value = ""

        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertIn(
            "empty or invalid response",
            result
        )

        self.assertIn("Ollama", result)

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_whitespace_response(self, mock_agent):

        mock_agent.return_value = "   "

        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIn(
            "empty or invalid response",
            result
        )

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_none_response(self, mock_agent):

        mock_agent.return_value = None

        with self.assertLogs(
            "agent.error_handler",
            level="WARNING"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertIn(
            "empty or invalid response",
            result
        )

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_invalid_response_types(self, mock_agent):

        invalid_responses = [
            123,
            [],
            {},
            True,
            12.5
        ]

        for response in invalid_responses:

            with self.subTest(response=response):

                mock_agent.return_value = response

                with self.assertLogs(
                    "agent.error_handler",
                    level="WARNING"
                ):

                    result = run_agent(
                        self.question,
                        provider="groq"
                    )

                self.assertIsInstance(result, str)

                self.assertIn(
                    "empty or invalid response",
                    result
                )

    # -----------------------------------------------------
    # Unexpected Error Handling Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_unexpected_provider_exception(self, mock_agent):

        mock_agent.side_effect = RuntimeError(
            "Unexpected internal failure"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="groq"
            )

        self.assertIsInstance(result, str)
        self.assertIn("Groq", result)

        self.assertNotIn(
            "Unexpected internal failure",
            result
        )

    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_sensitive_error_details_not_exposed(
        self,
        mock_agent
    ):

        mock_agent.side_effect = RuntimeError(
            "Sensitive internal information"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            result = run_agent(
                self.question,
                provider="ollama"
            )

        self.assertNotIn(
            "Sensitive internal information",
            result
        )

    # -----------------------------------------------------
    # Provider Selection Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_invalid_provider_rejection(
        self,
        mock_ollama,
        mock_groq
    ):

        with self.assertRaises(ValueError):

            run_agent(
                self.question,
                provider="unknown"
            )

        mock_groq.assert_not_called()
        mock_ollama.assert_not_called()

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_default_provider_is_groq(self, mock_agent):

        mock_agent.return_value = "Groq response"

        result = run_agent(self.question)

        self.assertEqual(result, "Groq response")

        mock_agent.assert_called_once()

    # -----------------------------------------------------
    # Provider Recovery Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_recovery_after_provider_failure(
        self,
        mock_agent
    ):

        mock_agent.side_effect = [
            ConnectionError("Simulated failure"),
            "Primary keys uniquely identify records."
        ]

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            failed_result = run_agent(
                self.question,
                provider="groq"
            )

        successful_result = run_agent(
            self.question,
            provider="groq"
        )

        self.assertIn(
            "could not complete",
            failed_result
        )

        self.assertEqual(
            successful_result,
            "Primary keys uniquely identify records."
        )

        self.assertEqual(mock_agent.call_count, 2)

    @patch("agent.smartstudy_agent.run_groq_agent")
    @patch("agent.smartstudy_agent.run_ollama_agent")
    def test_manual_provider_switch_after_failure(
        self,
        mock_ollama,
        mock_groq
    ):

        mock_groq.side_effect = ConnectionError(
            "Simulated Groq failure"
        )

        mock_ollama.return_value = (
            "Successful Ollama response"
        )

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ):

            failed_result = run_agent(
                self.question,
                provider="groq"
            )

        # Verify that no automatic provider switch occurred.
        mock_ollama.assert_not_called()

        successful_result = run_agent(
            self.question,
            provider="ollama"
        )

        self.assertIn("Ollama", failed_result)

        self.assertEqual(
            successful_result,
            "Successful Ollama response"
        )

        mock_groq.assert_called_once()
        mock_ollama.assert_called_once()

    # -----------------------------------------------------
    # Successful Response Validation Tests
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.run_groq_agent")
    def test_valid_response_whitespace_removal(
        self,
        mock_agent
    ):

        mock_agent.return_value = (
            "   Primary keys uniquely identify records.   "
        )

        result = run_agent(
            self.question,
            provider="groq"
        )

        self.assertEqual(
            result,
            "Primary keys uniquely identify records."
        )


if __name__ == "__main__":
    unittest.main()
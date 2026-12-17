# ---------------------------------------------------------
# SmartStudy - Agent Retry Integration Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import unittest
import httpx

from unittest.mock import Mock, patch
from groq import RateLimitError

from agent.smartstudy_agent import run_agent
from agent.error_handler import handle_provider_exception




# These tests exercise the AI-driven agent execution path.
# Hybrid execution is independently covered by its own tests.
import pytest as legacy_pytest
from unittest.mock import patch as legacy_patch


@legacy_pytest.fixture(autouse=True)
def isolate_legacy_agent_execution():
    """Prevent hybrid routing from bypassing legacy provider mocks."""

    with legacy_patch(
        "agent.smartstudy_agent.build_hybrid_plan",
        return_value=None,
    ):
        yield


class TestAgentRetryIntegration(unittest.TestCase):
    """
    Verify retry recovery within the actual Groq agent
    workflow using simulated API responses.
    """


    def create_progress_result(self):
        """Return realistic student progress tool data."""

        return {
            "overall_performance": {
                "total_quizzes": 6,
                "correct_answers": 3,
                "incorrect_answers": 3,
                "accuracy": 50.0
            },
            "scores": {
                "primary keys": 66.67,
                "foreign key": 0.0
            },
            "topic_assessments": [
                {
                    "topic": "primary keys",
                    "total_quizzes": 3,
                    "correct_answers": 2,
                    "accuracy": 66.67,
                    "classification": "Developing"
                },
                {
                    "topic": "foreign key",
                    "total_quizzes": 1,
                    "correct_answers": 0,
                    "accuracy": 0.0,
                    "classification": "Insufficient Data"
                }
            ],
            "weakest_topic": "primary keys",
            "weakest_score": 66.67
        }

    def create_rate_limit_error(self, delay=5):

        request = httpx.Request(
            "POST",
            "https://example.com"
        )

        response = httpx.Response(
            429,
            headers={"retry-after": str(delay)},
            request=request
        )

        return RateLimitError(
            "Simulated sensitive provider information",
            response=response,
            body=None
        )

    def create_response(self, content=None, tool_calls=None):

        message = Mock()

        message.content = content
        message.tool_calls = tool_calls or []

        message.model_dump.return_value = {
            "role": "assistant",
            "content": content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in message.tool_calls
            ]
        }

        response = Mock()
        response.choices = [Mock(message=message)]

        return response

    def create_tool_call(self):

        tool_call = Mock()

        tool_call.id = "call_progress_1"
        tool_call.function.name = "get_student_progress"
        tool_call.function.arguments = "{}"

        return tool_call

    # -----------------------------------------------------
    # Initial Request Recovery
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_initial_request_recovery(
        self,
        mock_getenv,
        mock_groq,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = [
            self.create_rate_limit_error(),
            self.create_response("Recovered successfully.")
        ]

        result = run_agent("Explain BFS.", provider="groq")

        self.assertEqual(result, "Recovered successfully.")
        self.assertEqual(create.call_count, 2)

        mock_sleep.assert_called_once_with(5.0)

    # -----------------------------------------------------
    # Multi-Step Workflow Recovery
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_multi_step_recovery_preserves_tool_results(
        self,
        mock_getenv,
        mock_groq,
        mock_tool,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"

        tool_result = self.create_progress_result()

        mock_tool.return_value = tool_result

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = [
            self.create_response(
                tool_calls=[self.create_tool_call()]
            ),
            self.create_rate_limit_error(),
            self.create_response(
                "Your overall quiz accuracy is 50%."
            )
        ]

        result = run_agent(
            "Analyze my learning progress.",
            provider="groq"
        )

        self.assertIn("Verified Learning Results", result)
        self.assertIn("Overall accuracy: 50.00%", result)
        self.assertIn("Total quizzes: 6", result)
        self.assertNotIn("Workflow Limitations", result)

        self.assertEqual(create.call_count, 3)

        # Previously executed tools must not run again.
        mock_tool.assert_called_once_with(
            "get_student_progress",
            {}
        )

        mock_sleep.assert_called_once_with(5.0)

        # Verify that the retried request contains tool results.
        messages = create.call_args.kwargs["messages"]

        tool_messages = [
            message
            for message in messages
            if message["role"] == "tool"
        ]

        self.assertEqual(len(tool_messages), 1)

        self.assertEqual(
            json.loads(tool_messages[0]["content"]),
            tool_result
        )

        self.assertEqual(
            tool_messages[0]["tool_call_id"],
            "call_progress_1"
        )

    # -----------------------------------------------------
    # Final Response Recovery
    # -----------------------------------------------------

    @patch("agent.smartstudy_agent.MAX_TOOL_ROUNDS", 1)
    @patch("agent.retry_handler.time.sleep")
    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_final_response_request_recovery(
        self,
        mock_getenv,
        mock_groq,
        mock_tool,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"

        mock_tool.return_value = self.create_progress_result()

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = [
            self.create_response(
                tool_calls=[self.create_tool_call()]
            ),
            self.create_rate_limit_error(),
            self.create_response("Final answer recovered.")
        ]

        result = run_agent(
            "Analyze my progress.",
            provider="groq"
        )

        self.assertIn("Verified Learning Results", result)
        self.assertIn("Overall accuracy: 50.00%", result)
        self.assertIn("Classification: Insufficient Data", result)
        self.assertNotIn("Workflow Limitations", result)
        self.assertEqual(create.call_count, 3)

        mock_tool.assert_called_once()
        mock_sleep.assert_called_once_with(5.0)

        # Final response requests must not offer more tools.
        self.assertNotIn(
            "tools",
            create.call_args.kwargs
        )

    # -----------------------------------------------------
    # Shared Workflow Retry Budget
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    @patch("agent.execution_guard.execute_agent_tool")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_retry_budget_shared_across_agent_requests(
        self,
        mock_getenv,
        mock_groq,
        mock_tool,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"
        mock_tool.return_value = self.create_progress_result()

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = [
            self.create_rate_limit_error(),
            self.create_response(
                tool_calls=[self.create_tool_call()]
            ),
            self.create_rate_limit_error(),
            self.create_rate_limit_error()
        ]

        result = run_agent(
            "Analyze my learning progress.",
            provider="groq"
        )

        self.assertIn("rate limit", result)
        self.assertIn("Ollama", result)

        self.assertIn("Overall accuracy: 50.00%", result)
        self.assertIn("verified learning results", result)
        self.assertNotIn("Simulated sensitive provider information", result)

        self.assertEqual(create.call_count, 4)
        self.assertEqual(mock_sleep.call_count, 2)

        mock_tool.assert_called_once()

    # -----------------------------------------------------
    # Persistent Rate-Limit Failure
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_persistent_rate_limit_fallback(
        self,
        mock_getenv,
        mock_groq,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = self.create_rate_limit_error()

        result = run_agent(
            "Explain BFS.",
            provider="groq"
        )

        self.assertIn("rate limit", result)
        self.assertIn("try again", result)
        self.assertIn("Ollama", result)

        self.assertNotIn("API configuration", result)

        self.assertEqual(create.call_count, 3)
        self.assertEqual(mock_sleep.call_count, 2)

    # -----------------------------------------------------
    # Excessive Provider Waiting Period
    # -----------------------------------------------------

    @patch("agent.retry_handler.time.sleep")
    @patch("agent.smartstudy_agent.Groq")
    @patch("agent.smartstudy_agent.os.getenv")
    def test_excessive_wait_returns_fallback(
        self,
        mock_getenv,
        mock_groq,
        mock_sleep
    ):

        mock_getenv.return_value = "test-api-key"

        create = (
            mock_groq.return_value.chat.completions.create
        )

        create.side_effect = self.create_rate_limit_error(
            delay=120
        )

        result = run_agent(
            "Explain BFS.",
            provider="groq"
        )

        self.assertIn("rate limit", result)

        create.assert_called_once()
        mock_sleep.assert_not_called()

    # -----------------------------------------------------
    # Safe Rate-Limit Logging
    # -----------------------------------------------------

    def test_rate_limit_details_not_exposed(self):

        error = self.create_rate_limit_error()

        with self.assertLogs(
            "agent.error_handler",
            level="ERROR"
        ) as captured_logs:

            result = handle_provider_exception(
                "groq",
                error
            )

        self.assertIn("rate limit", result)

        self.assertNotIn(
            "Simulated sensitive provider information",
            result
        )

        self.assertNotIn(
            "Simulated sensitive provider information",
            "\n".join(captured_logs.output)
        )

        self.assertIn(
            "HTTP 429",
            "\n".join(captured_logs.output)
        )


if __name__ == "__main__":
    unittest.main()
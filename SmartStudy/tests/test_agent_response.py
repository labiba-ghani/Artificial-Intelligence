import unittest
from unittest.mock import patch

from agent.agent_response import AgentResponse
from agent.smartstudy_agent import (
    run_agent,
    run_agent_with_status,
)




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


class TestAgentResponse(unittest.TestCase):

    def setUp(self):

        self.quiz_summary = {
            "total_quizzes": 6,
            "correct_answers": 3,
            "incorrect_answers": 3,
            "accuracy": 50.0,
        }

    def add_verified_result(self, guard):

        guard.cached_results[
            ("get_quiz_performance_summary", "{}")
        ] = self.quiz_summary

    def test_successful_response_can_save_history(self):

        response = AgentResponse(
            answer="A primary key uniquely identifies a row.",
            provider="groq",
            status="success",
        )

        self.assertTrue(response.can_save_history)

    def test_partial_response_can_save_history(self):

        response = AgentResponse(
            answer="Verified accuracy: 50%",
            provider="ollama",
            status="partial",
        )

        self.assertTrue(response.can_save_history)

    def test_failed_response_cannot_save_history(self):

        response = AgentResponse(
            answer="Provider unavailable.",
            provider="groq",
            status="failed",
        )

        self.assertFalse(response.can_save_history)

    def test_blank_response_cannot_save_history(self):

        response = AgentResponse(
            answer="   ",
            provider="groq",
            status="success",
        )

        self.assertFalse(response.can_save_history)

    def test_direct_response_for_both_providers(self):

        for provider in ("groq", "ollama"):

            with self.subTest(provider=provider):

                with patch(
                    f"agent.smartstudy_agent.run_{provider}_agent",
                    return_value="A primary key identifies a row.",
                ):

                    result = run_agent_with_status(
                        "Explain primary keys.",
                        provider=provider,
                    )

                self.assertEqual(result.status, "success")
                self.assertEqual(result.provider, provider)
                self.assertTrue(result.can_save_history)

    def test_successful_grounded_response(self):

        def provider_response(messages, guard):

            self.add_verified_result(guard)

            return "Your accuracy is 99%."

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=provider_response,
        ):

            result = run_agent_with_status(
                "Show my quiz performance."
            )

        self.assertEqual(result.status, "success")
        self.assertIn("50.00%", result.answer)
        self.assertNotIn("99%", result.answer)

    def test_empty_provider_response_without_results(self):

        for value in ("", "   ", None, 123):

            with self.subTest(value=value):

                with patch(
                    "agent.smartstudy_agent.run_groq_agent",
                    return_value=value,
                ):

                    result = run_agent_with_status("Explain BFS.")

                self.assertEqual(result.status, "failed")
                self.assertFalse(result.can_save_history)

    def test_empty_provider_response_with_results(self):

        def provider_response(messages, guard):

            self.add_verified_result(guard)

            return ""

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=provider_response,
        ):

            result = run_agent_with_status(
                "Show my quiz performance."
            )

        self.assertEqual(result.status, "partial")
        self.assertIn("50.00%", result.answer)
        self.assertTrue(result.can_save_history)

    def test_failed_tool_without_verified_results(self):

        def provider_response(messages, guard):

            guard.failed_attempts.append({
                "tool": "get_student_progress"
            })

            return "Your accuracy is 99%."

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=provider_response,
        ):

            result = run_agent_with_status(
                "Show my progress."
            )

        self.assertEqual(result.status, "failed")
        self.assertNotIn("99%", result.answer)
        self.assertFalse(result.can_save_history)

    def test_partial_workflow_with_failed_tool(self):

        def provider_response(messages, guard):

            self.add_verified_result(guard)

            guard.failed_attempts.append({
                "tool": "get_daily_study_schedule"
            })

            return "Workflow completed."

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=provider_response,
        ):

            result = run_agent_with_status(
                "Show my performance and study schedule."
            )

        self.assertEqual(result.status, "partial")
        self.assertIn("50.00%", result.answer)
        self.assertIn("Workflow Limitations", result.answer)

    def test_malformed_cached_result(self):

        def provider_response(messages, guard):

            guard.cached_results[
                ("get_quiz_performance_summary", "{}")
            ] = {"invalid": True}

            return "Your accuracy is 100%."

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=provider_response,
        ):

            result = run_agent_with_status(
                "Show my performance."
            )

        self.assertEqual(result.status, "failed")
        self.assertNotIn("100%", result.answer)

    def test_provider_exception_without_results(self):

        for provider in ("groq", "ollama"):

            with self.subTest(provider=provider):

                with patch(
                    f"agent.smartstudy_agent.run_{provider}_agent",
                    side_effect=TimeoutError("Sensitive details"),
                ):

                    result = run_agent_with_status(
                        "Explain BFS.",
                        provider=provider,
                    )

                self.assertEqual(result.status, "failed")
                self.assertFalse(result.can_save_history)
                self.assertNotIn(
                    "Sensitive details",
                    result.answer,
                )

    def test_provider_exception_with_verified_results(self):

        def provider_response(messages, guard):

            self.add_verified_result(guard)

            raise TimeoutError("Sensitive details")

        for provider in ("groq", "ollama"):

            with self.subTest(provider=provider):

                with patch(
                    f"agent.smartstudy_agent.run_{provider}_agent",
                    side_effect=provider_response,
                ):

                    result = run_agent_with_status(
                        "Show my performance.",
                        provider=provider,
                    )

                self.assertEqual(result.status, "partial")
                self.assertTrue(result.can_save_history)
                self.assertIn("50.00%", result.answer)
                self.assertNotIn(
                    "Sensitive details",
                    result.answer,
                )

    def test_invalid_provider(self):

        with self.assertRaises(ValueError):

            run_agent_with_status(
                "Explain BFS.",
                provider="invalid",
            )

    def test_backward_compatible_entry_point(self):

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            return_value="Educational answer.",
        ):

            result = run_agent("Explain BFS.")

        self.assertIsInstance(result, str)
        self.assertEqual(result, "Educational answer.")


if __name__ == "__main__":
    unittest.main()
# ---------------------------------------------------------
# SmartStudy - Workflow Reliability Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import unittest

from unittest.mock import patch

from agent.execution_guard import ExecutionGuard
from agent.response_formatter import (
    build_grounded_response,
    describe_workflow_limitations
)
from agent.smartstudy_agent import run_agent


class TestWorkflowReliability(unittest.TestCase):

    def setUp(self):

        self.progress = {
            "overall_performance": {
                "total_quizzes": 6,
                "correct_answers": 3,
                "incorrect_answers": 3,
                "accuracy": 50.0
            },
            "topic_assessments": [
                {
                    "topic": "primary keys",
                    "total_quizzes": 3,
                    "correct_answers": 2,
                    "accuracy": 66.67,
                    "classification": "Developing"
                }
            ],
            "weakest_topic": "primary keys"
        }

    def create_cache(self, name, result, arguments=None):

        return {
            (
                name,
                json.dumps(arguments or {}, sort_keys=True)
            ): result
        }

    def test_direct_educational_response(self):

        response = build_grounded_response(
            {},
            "A primary key uniquely identifies a record."
        )

        self.assertEqual(
            response,
            "A primary key uniquely identifies a record."
        )

    def test_successful_tool_has_no_failed_attempts(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.execute_agent_tool",
            return_value=self.progress
        ):
            guard.execute("get_student_progress", {})

        self.assertEqual(guard.failed_attempts, [])
        self.assertEqual(len(guard.cached_results), 1)

    def test_failed_attempt_is_recorded(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.execute_agent_tool",
            side_effect=RuntimeError("Sensitive failure")
        ):
            guard.execute("get_student_progress", {})

        self.assertEqual(
            guard.failed_attempts,
            [{"tool": "get_student_progress"}]
        )

        self.assertEqual(guard.cached_results, {})

    def test_sensitive_error_not_retained(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.execute_agent_tool",
            side_effect=RuntimeError("Sensitive private data")
        ):
            guard.execute("get_student_progress", {})

        self.assertNotIn(
            "Sensitive private data",
            str(guard.failed_attempts)
        )

    def test_invalid_json_attempt_is_recorded(self):

        guard = ExecutionGuard()

        guard.execute("get_student_progress", "{invalid")

        self.assertEqual(len(guard.failed_attempts), 1)

    def test_invalid_arguments_attempt_is_recorded(self):

        guard = ExecutionGuard()

        guard.execute(
            "get_personalized_study_plan",
            {"total_minutes": -10}
        )

        self.assertEqual(len(guard.failed_attempts), 1)

    def test_execution_limit_attempt_is_recorded(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.MAX_TOOL_CALLS",
            0
        ):
            guard.execute("get_student_progress", {})

        self.assertEqual(len(guard.failed_attempts), 1)
        self.assertEqual(guard.tool_call_count, 0)

    def test_explicit_tool_failure_is_recorded(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.execute_agent_tool",
            return_value={"success": False}
        ):
            guard.execute("get_student_progress", {})

        self.assertEqual(len(guard.failed_attempts), 1)
        self.assertEqual(guard.cached_results, {})

    def test_failed_workflow_rejects_invented_statistics(self):

        response = build_grounded_response(
            {},
            "Your accuracy is 99%.",
            [{"tool": "get_student_progress"}]
        )

        self.assertNotIn("99%", response)
        self.assertIn("Workflow Limitations", response)
        self.assertIn("Student progress", response)

    def test_malformed_result_rejects_unverified_response(self):

        response = build_grounded_response(
            self.create_cache(
                "get_student_progress",
                {"invalid": "data"}
            ),
            "Your accuracy is 100%."
        )

        self.assertNotIn("100%", response)

        self.assertIn(
            "could not retrieve usable verified",
            response
        )

        self.assertIn("Workflow Limitations", response)

    def test_partial_workflow_preserves_verified_results(self):

        response = build_grounded_response(
            self.create_cache(
                "get_student_progress",
                self.progress
            ),
            "Your schedule is complete.",
            [{"tool": "get_daily_study_schedule"}]
        )

        self.assertIn("Overall accuracy: 50.00%", response)
        self.assertIn("Daily study schedule", response)
        self.assertNotIn("Your schedule is complete.", response)

    def test_unsupported_result_is_reported(self):

        limitations = describe_workflow_limitations(
            self.create_cache("unknown_tool", {})
        )

        self.assertIn(
            "Unsupported learning tool",
            limitations
        )

    def test_recovered_attempt_is_reported_transparently(self):

        guard = ExecutionGuard()

        with patch(
            "agent.execution_guard.execute_agent_tool",
            side_effect=[
                RuntimeError("Temporary failure"),
                self.progress
            ]
        ):
            guard.execute("get_student_progress", {})
            guard.execute("get_student_progress", {})

        response = build_grounded_response(
            guard.cached_results,
            "Recovered successfully.",
            guard.failed_attempts
        )

        self.assertIn("Overall accuracy: 50.00%", response)

        self.assertIn(
            "Later attempts may have recovered successfully.",
            response
        )

    def test_provider_exception_preserves_partial_results(self):

        def simulated_failure(messages, guard):

            guard.cached_results.update(
                self.create_cache(
                    "get_student_progress",
                    self.progress
                )
            )

            guard.failed_attempts.append({
                "tool": "get_daily_study_schedule"
            })

            raise RuntimeError("Sensitive provider failure")

        for provider in ("groq", "ollama"):

            with self.subTest(provider=provider):

                with patch(
                    f"agent.smartstudy_agent.run_{provider}_agent",
                    side_effect=simulated_failure
                ):

                    response = run_agent(
                        "Analyze my progress and create a schedule.",
                        provider=provider
                    )

                self.assertIn(
                    "Overall accuracy: 50.00%",
                    response
                )

                self.assertIn(
                    "Workflow Limitations",
                    response
                )

                self.assertIn(
                    "Daily study schedule",
                    response
                )

                self.assertNotIn(
                    "Sensitive provider failure",
                    response
                )


if __name__ == "__main__":
    unittest.main()
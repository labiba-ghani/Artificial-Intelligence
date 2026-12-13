# ---------------------------------------------------------
# SmartStudy - Verified Response Formatter Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import unittest

from unittest.mock import patch

from agent.response_formatter import (
    format_verified_results,
    build_verified_fallback,
    build_grounded_response
)

from agent.smartstudy_agent import run_agent


class TestResponseFormatter(unittest.TestCase):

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
                },
                {
                    "topic": "foreign key",
                    "total_quizzes": 1,
                    "correct_answers": 0,
                    "accuracy": 0.0,
                    "classification": "Insufficient Data"
                }
            ],
            "weakest_topic": "primary keys"
        }

        self.schedule = [
            {
                "day": day,
                "total_minutes": 45,
                "sessions": [
                    {
                        "topic": "primary keys",
                        "duration_minutes": 27,
                        "activity": "Attempt medium quizzes"
                    },
                    {
                        "topic": "foreign key",
                        "duration_minutes": 18,
                        "activity": "Review core concepts"
                    }
                ]
            }
            for day in range(1, 4)
        ]

        self.recommendations = [
            {
                "topic": "foreign key",
                "priority": "High",
                "accuracy": 0.0,
                "recommendation": "Review core concepts."
            }
        ]

        self.adaptive_plans = [
            {
                "topic": "primary keys",
                "classification": "Developing",
                "difficulty": "medium"
            },
            {
                "topic": "foreign key",
                "classification": "Insufficient Data",
                "difficulty": "easy"
            }
        ]

    def create_cache(self, name, result, arguments=None):

        return {
            (
                name,
                json.dumps(arguments or {}, sort_keys=True)
            ): result
        }

    def test_verified_overall_performance(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                self.progress
            )
        )

        self.assertIn("Total quizzes: 6", response)
        self.assertIn("Correct answers: 3", response)
        self.assertIn("Incorrect answers: 3", response)
        self.assertIn("Overall accuracy: 50.00%", response)

    def test_exact_topic_attempts_and_classifications(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                self.progress
            )
        )

        self.assertIn("Quiz attempts: 1", response)
        self.assertIn("Quiz attempts: 3", response)
        self.assertIn("Classification: Developing", response)
        self.assertIn(
            "Classification: Insufficient Data",
            response
        )

    def test_weakest_adequately_assessed_topic(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                self.progress
            )
        )

        self.assertIn(
            "**Lowest adequately assessed topic:** Primary Keys",
            response
        )

    def test_personalized_recommendations(self):

        response = format_verified_results(
            self.create_cache(
                "get_personalized_recommendations",
                self.recommendations
            )
        )

        self.assertIn("Foreign Key", response)
        self.assertIn("Priority: High", response)
        self.assertIn("Review core concepts.", response)

    def test_adaptive_quiz_difficulties(self):

        response = format_verified_results(
            self.create_cache(
                "get_adaptive_quiz_plans",
                self.adaptive_plans
            )
        )

        self.assertIn("Recommended difficulty: Medium", response)
        self.assertIn("Recommended difficulty: Easy", response)

    def test_exact_daily_schedule_allocations(self):

        response = format_verified_results(
            self.create_cache(
                "get_daily_study_schedule",
                self.schedule
            )
        )

        self.assertEqual(response.count("27 minutes"), 3)
        self.assertEqual(response.count("18 minutes"), 3)
        self.assertEqual(
            response.count("Daily total: 45 minutes"),
            3
        )

        self.assertIn(
            "Total study duration: 135 minutes",
            response
        )

    def test_specific_topic_difficulty(self):

        response = format_verified_results(
            self.create_cache(
                "get_topic_quiz_difficulty",
                "medium",
                {"topic": "primary keys"}
            )
        )

        self.assertIn("Topic: Primary Keys", response)
        self.assertIn("Recommended difficulty: Medium", response)

    def test_empty_cache(self):

        self.assertEqual(format_verified_results({}), "")

    def test_failed_tool_result_is_excluded(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                {
                    "success": False,
                    "error": "Simulated failure"
                }
            )
        )

        self.assertEqual(response, "")

    def test_malformed_result_is_excluded(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                {"invalid": "data"}
            )
        )

        self.assertEqual(response, "")

    def test_unsupported_tool_is_excluded(self):

        response = format_verified_results(
            self.create_cache(
                "unknown_tool",
                {"data": "unsupported"}
            )
        )

        self.assertEqual(response, "")

    def test_none_result_is_excluded(self):

        response = format_verified_results(
            self.create_cache(
                "get_student_progress",
                None
            )
        )

        self.assertEqual(response, "")

    def test_empty_schedule_is_not_completed_plan(self):

        response = format_verified_results(
            self.create_cache(
                "get_daily_study_schedule",
                []
            )
        )

        self.assertIn(
            "A usable personalized schedule is unavailable",
            response
        )

        self.assertNotIn("Total study duration:", response)

    def test_fallback_without_verified_results(self):

        response = build_verified_fallback(
            {},
            "Provider unavailable."
        )

        self.assertEqual(response, "Provider unavailable.")

    def test_fallback_preserves_verified_results(self):

        response = build_verified_fallback(
            self.create_cache(
                "get_student_progress",
                self.progress
            ),
            "Provider unavailable."
        )

        self.assertIn("Provider unavailable.", response)
        self.assertIn("Overall accuracy: 50.00%", response)
        self.assertIn("remain incomplete", response)

    def test_multiple_verified_results(self):

        cache = {}

        cache.update(self.create_cache(
            "get_student_progress",
            self.progress
        ))

        cache.update(self.create_cache(
            "get_daily_study_schedule",
            self.schedule
        ))

        response = format_verified_results(cache)

        self.assertIn("Overall accuracy: 50.00%", response)
        self.assertIn(
            "Total study duration: 135 minutes",
            response
        )

    def test_groq_failure_preserves_cached_results(self):

        def simulated_failure(messages, guard):

            guard.cached_results.update(
                self.create_cache(
                    "get_student_progress",
                    self.progress
                )
            )

            raise RuntimeError("Simulated provider failure")

        with patch(
            "agent.smartstudy_agent.run_groq_agent",
            side_effect=simulated_failure
        ):

            response = run_agent(
                "Show my learning progress.",
                provider="groq"
            )

        self.assertIn("Overall accuracy: 50.00%", response)
        self.assertIn("verified learning results", response)
        self.assertNotIn("Simulated provider failure", response)

    def test_ollama_failure_preserves_cached_schedule(self):

        def simulated_failure(messages, guard):

            guard.cached_results.update(
                self.create_cache(
                    "get_daily_study_schedule",
                    self.schedule
                )
            )

            raise TimeoutError("Simulated timeout")

        with patch(
            "agent.smartstudy_agent.run_ollama_agent",
            side_effect=simulated_failure
        ):

            response = run_agent(
                "Create my three-day study schedule.",
                provider="ollama"
            )

        self.assertIn(
            "Total study duration: 135 minutes",
            response
        )

        self.assertEqual(response.count("18 minutes"), 3)
        self.assertEqual(response.count("27 minutes"), 3)
        self.assertNotIn("Simulated timeout", response)


    def test_direct_response_remains_unchanged(self):

        response = build_grounded_response(
            {},
            "A primary key uniquely identifies a record."
        )

        self.assertEqual(
            response,
            "A primary key uniquely identifies a record."
        )

    def test_incorrect_ai_statistics_are_replaced(self):

        cache = self.create_cache(
            "get_student_progress",
            self.progress
        )

        response = build_grounded_response(
            cache,
            "Your overall accuracy is 95%."
        )

        self.assertIn("Overall accuracy: 50.00%", response)
        self.assertNotIn("95%", response)

    def test_incorrect_ai_classification_is_replaced(self):

        cache = self.create_cache(
            "get_student_progress",
            self.progress
        )

        response = build_grounded_response(
            cache,
            "Foreign key is classified as Strong."
        )

        self.assertIn(
            "Classification: Insufficient Data",
            response
        )

        self.assertNotIn("Strong", response)

    def test_incomplete_ai_schedule_is_replaced(self):

        cache = self.create_cache(
            "get_daily_study_schedule",
            self.schedule
        )

        response = build_grounded_response(
            cache,
            "Study primary keys for 30 minutes daily."
        )

        self.assertEqual(response.count("27 minutes"), 3)
        self.assertEqual(response.count("18 minutes"), 3)

        self.assertIn(
            "Total study duration: 135 minutes",
            response
        )

        self.assertNotIn("30 minutes", response)

    def test_empty_ai_response_preserves_verified_results(self):

        cache = self.create_cache(
            "get_student_progress",
            self.progress
        )

        for invalid_response in ("", "   ", None, 123):

            with self.subTest(response=invalid_response):

                response = build_grounded_response(
                    cache,
                    invalid_response
                )

                self.assertIn(
                    "Overall accuracy: 50.00%",
                    response
                )

                self.assertIn(
                    "empty or invalid response",
                    response
                )

    def test_grounded_response_for_both_providers(self):

        def simulated_response(messages, guard):

            guard.cached_results.update(
                self.create_cache(
                    "get_student_progress",
                    self.progress
                )
            )

            return "Your accuracy is 99%."

        for provider in ("groq", "ollama"):

            with self.subTest(provider=provider):

                with patch(
                    f"agent.smartstudy_agent.run_{provider}_agent",
                    side_effect=simulated_response
                ):

                    response = run_agent(
                        "Analyze my learning progress.",
                        provider=provider
                    )

                self.assertIn(
                    "Overall accuracy: 50.00%",
                    response
                )

                self.assertNotIn("99%", response)


    def test_study_tips(self):

        response = format_verified_results(
            self.create_cache(
                "get_study_tips",
                {
                    "topic": "primary keys",
                    "tips": ["Review the fundamentals."]
                },
                {"topic": "primary keys"}
            )
        )

        self.assertIn("Primary Keys", response)
        self.assertIn("Review the fundamentals.", response)

    def test_empty_study_tips(self):

        response = format_verified_results(
            self.create_cache(
                "get_study_tips",
                {"topic": "primary keys", "tips": []}
            )
        )

        self.assertIn("No study tips are available.", response)

    def test_quiz_performance_summary(self):

        response = format_verified_results(
            self.create_cache(
                "get_quiz_performance_summary",
                self.progress["overall_performance"]
            )
        )

        self.assertIn("Total quizzes: 6", response)
        self.assertIn("Correct answers: 3", response)
        self.assertIn("Incorrect answers: 3", response)
        self.assertIn("Overall accuracy: 50.00%", response)

    def test_learning_activity_summary(self):

        response = format_verified_results(
            self.create_cache(
                "get_learning_activity_summary",
                {
                    "general_questions": 2,
                    "document_questions": 3,
                    "quizzes": 6,
                    "total_interactions": 11
                }
            )
        )

        self.assertIn("General questions: 2", response)
        self.assertIn("Document questions: 3", response)
        self.assertIn("Quizzes: 6", response)
        self.assertIn("Total interactions: 11", response)

    def test_quiz_performance_trend(self):

        response = format_verified_results(
            self.create_cache(
                "get_quiz_performance_trend",
                [
                    {"quiz_number": 1, "accuracy": 100.0},
                    {"quiz_number": 2, "accuracy": 50.0},
                    {"quiz_number": 3, "accuracy": 66.67}
                ]
            )
        )

        self.assertIn("Cumulative accuracy", response)
        self.assertIn("| 1 | 100.00% |", response)
        self.assertIn("| 2 | 50.00% |", response)
        self.assertIn("| 3 | 66.67% |", response)

    def test_empty_quiz_performance_trend(self):

        response = format_verified_results(
            self.create_cache(
                "get_quiz_performance_trend",
                []
            )
        )

        self.assertIn(
            "No quiz performance history is available.",
            response
        )

    def test_learning_topic_assessment(self):

        response = format_verified_results(
            self.create_cache(
                "get_learning_topic_assessment",
                self.progress["topic_assessments"]
            )
        )

        self.assertIn("Quiz attempts: 1", response)
        self.assertIn("Classification: Developing", response)
        self.assertIn(
            "Classification: Insufficient Data",
            response
        )

    def test_empty_learning_topic_assessment(self):

        response = format_verified_results(
            self.create_cache(
                "get_learning_topic_assessment",
                []
            )
        )

        self.assertIn(
            "No topic assessments are available.",
            response
        )

    def test_personalized_study_plan(self):

        response = format_verified_results(
            self.create_cache(
                "get_personalized_study_plan",
                [
                    {
                        "topic": "primary keys",
                        "classification": "Developing",
                        "duration_minutes": 36,
                        "activity": "Attempt medium quizzes"
                    },
                    {
                        "topic": "foreign key",
                        "classification": "Insufficient Data",
                        "duration_minutes": 24,
                        "activity": "Review core concepts"
                    }
                ],
                {"total_minutes": 60}
            )
        )

        self.assertIn("Duration: 36 minutes", response)
        self.assertIn("Duration: 24 minutes", response)
        self.assertIn(
            "Total study duration: 60 minutes",
            response
        )

    def test_empty_personalized_study_plan(self):

        response = format_verified_results(
            self.create_cache(
                "get_personalized_study_plan",
                []
            )
        )

        self.assertIn(
            "A usable personalized study plan is unavailable",
            response
        )

        self.assertNotIn("Total study duration:", response)

    def test_malformed_additional_tool_results(self):

        tools = [
            "get_study_tips",
            "get_quiz_performance_summary",
            "get_learning_activity_summary",
            "get_quiz_performance_trend",
            "get_learning_topic_assessment",
            "get_personalized_study_plan"
        ]

        for name in tools:

            with self.subTest(tool=name):

                response = format_verified_results(
                    self.create_cache(name, 123)
                )

                self.assertEqual(response, "")

    def test_all_registered_tools_have_formatters(self):

        from agent.response_formatter import FORMATTERS
        from tools.tool_schemas import TOOL_SCHEMAS

        registered_names = {
            schema["function"]["name"]
            for schema in TOOL_SCHEMAS
        }

        supported_names = set(FORMATTERS) | {
            "get_topic_quiz_difficulty"
        }

        self.assertEqual(len(registered_names), 11)

        self.assertEqual(
            registered_names,
            supported_names
        )


if __name__ == "__main__":
    unittest.main()
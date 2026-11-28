# ---------------------------------------------------------
# SmartStudy - Automated Study Tools Tests
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import unittest

from unittest.mock import patch

from tools.study_tools import (
    get_student_progress,
    get_study_tips
)


class TestStudyTools(unittest.TestCase):
    """
    Verify student progress retrieval, topic assessment
    handling and study tip generation.
    """

    def setUp(self):

        self.overall_performance = {
            "total_quizzes": 6,
            "correct_answers": 3,
            "incorrect_answers": 3,
            "accuracy": 50.0
        }

        self.topic_assessments = [
            {
                "topic": "primary keys",
                "correct_answers": 2,
                "total_quizzes": 3,
                "accuracy": 66.67,
                "classification": "Developing"
            },
            {
                "topic": "foreign key",
                "correct_answers": 0,
                "total_quizzes": 1,
                "accuracy": 0.0,
                "classification": "Insufficient Data"
            }
        ]

    # -----------------------------------------------------
    # Student Progress Tests
    # -----------------------------------------------------

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_student_progress_structure(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        expected_keys = {
            "scores",
            "weakest_topic",
            "weakest_score",
            "overall_performance",
            "topic_assessments"
        }

        self.assertEqual(
            set(result.keys()),
            expected_keys
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_topic_accuracy_scores(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(
            result["scores"],
            {
                "primary keys": 66.67,
                "foreign key": 0.0
            }
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_insufficient_data_excluded_from_weakest_topic(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(
            result["weakest_topic"],
            "primary keys"
        )

        self.assertEqual(
            result["weakest_score"],
            66.67
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_weakest_topic_selection(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = [
            {
                "topic": "BFS",
                "accuracy": 90.0,
                "classification": "Strong"
            },
            {
                "topic": "DFS",
                "accuracy": 40.0,
                "classification": "Weak"
            },
            {
                "topic": "A* Search",
                "accuracy": 70.0,
                "classification": "Developing"
            }
        ]

        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(result["weakest_topic"], "DFS")
        self.assertEqual(result["weakest_score"], 40.0)

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_overall_performance_preserved(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(
            result["overall_performance"],
            self.overall_performance
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_topic_assessments_preserved(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(
            result["topic_assessments"],
            self.topic_assessments
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_empty_learning_history(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = []

        mock_summary.return_value = {
            "total_quizzes": 0,
            "correct_answers": 0,
            "incorrect_answers": 0,
            "accuracy": 0.0
        }

        result = get_student_progress()

        self.assertEqual(result["scores"], {})
        self.assertIsNone(result["weakest_topic"])
        self.assertIsNone(result["weakest_score"])
        self.assertEqual(result["topic_assessments"], [])

        self.assertEqual(
            result["overall_performance"]["total_quizzes"],
            0
        )

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_all_topics_have_insufficient_data(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = [
            {
                "topic": "BFS",
                "accuracy": 0.0,
                "classification": "Insufficient Data"
            },
            {
                "topic": "DFS",
                "accuracy": 100.0,
                "classification": "Insufficient Data"
            }
        ]

        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(
            result["scores"],
            {"BFS": 0.0, "DFS": 100.0}
        )

        self.assertIsNone(result["weakest_topic"])
        self.assertIsNone(result["weakest_score"])

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_zero_accuracy_assessed_topic(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = [
            {
                "topic": "BFS",
                "accuracy": 0.0,
                "classification": "Weak"
            }
        ]

        mock_summary.return_value = self.overall_performance

        result = get_student_progress()

        self.assertEqual(result["weakest_topic"], "BFS")
        self.assertEqual(result["weakest_score"], 0.0)

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_learning_services_called_once(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments
        mock_summary.return_value = self.overall_performance

        get_student_progress()

        mock_assessment.assert_called_once_with()
        mock_summary.assert_called_once_with()

    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_assessment_service_failure(
        self,
        mock_assessment
    ):

        mock_assessment.side_effect = RuntimeError(
            "Simulated assessment failure"
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Simulated assessment failure"
        ):

            get_student_progress()

    @patch("tools.study_tools.get_quiz_performance_summary")
    @patch("tools.study_tools.get_learning_topic_assessment")
    def test_analytics_service_failure(
        self,
        mock_assessment,
        mock_summary
    ):

        mock_assessment.return_value = self.topic_assessments

        mock_summary.side_effect = RuntimeError(
            "Simulated analytics failure"
        )

        with self.assertRaisesRegex(
            RuntimeError,
            "Simulated analytics failure"
        ):

            get_student_progress()

    # -----------------------------------------------------
    # Study Tips Tests
    # -----------------------------------------------------

    def test_bfs_study_tips(self):

        result = get_study_tips("BFS")

        self.assertEqual(result["topic"], "BFS")

        self.assertEqual(
            result["tips"],
            [
                "Understand how a queue works.",
                "Practice graph traversal level by level.",
                "Trace BFS manually on a graph."
            ]
        )

    def test_dfs_study_tips(self):

        result = get_study_tips("DFS")

        self.assertEqual(result["topic"], "DFS")

        self.assertEqual(
            result["tips"],
            [
                "Understand recursion and stacks.",
                "Practice depth-first traversal.",
                "Compare DFS with BFS."
            ]
        )

    def test_a_star_study_tips(self):

        result = get_study_tips("A* Search")

        self.assertEqual(result["topic"], "A* Search")

        self.assertEqual(
            result["tips"],
            [
                "Understand heuristic functions.",
                "Learn f(n) = g(n) + h(n).",
                "Practice finding paths using A*."
            ]
        )

    def test_unknown_topic_generic_tips(self):

        result = get_study_tips("Database Normalization")

        self.assertEqual(
            result["topic"],
            "Database Normalization"
        )

        self.assertEqual(
            result["tips"],
            [
                "Review the fundamentals and practice questions."
            ]
        )

    def test_study_tips_response_structure(self):

        result = get_study_tips("BFS")

        self.assertEqual(
            set(result.keys()),
            {"topic", "tips"}
        )

        self.assertIsInstance(result["tips"], list)

    def test_study_tips_are_non_empty_strings(self):

        topics = [
            "BFS",
            "DFS",
            "A* Search",
            "Unknown Topic"
        ]

        for topic in topics:

            with self.subTest(topic=topic):

                result = get_study_tips(topic)

                self.assertTrue(result["tips"])

                for tip in result["tips"]:

                    self.assertIsInstance(tip, str)
                    self.assertTrue(tip.strip())

    def test_study_tips_case_sensitive_lookup(self):

        result = get_study_tips("bfs")

        self.assertEqual(result["topic"], "bfs")

        self.assertEqual(
            result["tips"],
            [
                "Review the fundamentals and practice questions."
            ]
        )

    def test_study_tips_are_independent(self):

        first_result = get_study_tips("BFS")

        first_result["tips"].clear()

        second_result = get_study_tips("BFS")

        self.assertEqual(
            len(second_result["tips"]),
            3
        )


if __name__ == "__main__":
    unittest.main()
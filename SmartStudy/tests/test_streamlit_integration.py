import unittest

from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from agent.agent_response import AgentResponse


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


class TestStreamlitIntegration(unittest.TestCase):

    def setUp(self):

        self.mock_agent = self.start_patch(
            "agent.smartstudy_agent.run_agent_with_status"
        )

        self.mock_memory = self.start_patch(
            "services.memory_service.record_learning_activity"
        )

        self.start_patch(
            "services.memory_service.retrieve_learning_history",
            return_value=[],
        )

        self.start_patch(
            "services.analytics_service.get_quiz_performance_summary",
            return_value={
                "total_quizzes": 0,
                "correct_answers": 0,
                "incorrect_answers": 0,
                "accuracy": 0.0,
            },
        )

        self.start_patch(
            "services.analytics_service.get_learning_activity_summary",
            return_value={
                "general_questions": 0,
                "document_questions": 0,
                "quizzes": 0,
                "total_interactions": 0,
            },
        )

        self.start_patch(
            "services.analytics_service.get_quiz_performance_trend",
            return_value=[],
        )

        self.start_patch(
            "services.recommendation_service.get_display_recommendations",
            return_value=[],
        )

        self.start_patch(
            "services.study_plan_service.get_daily_study_schedule",
            return_value=[],
        )

        self.mock_agent.return_value = AgentResponse(
            answer="A primary key uniquely identifies a row.",
            provider="groq",
            status="success",
        )

        self.app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        ).run()

        self.assert_no_exceptions()

        self.navigate_to("assistant")

    def start_patch(self, target, **kwargs):

        patcher = patch(target, **kwargs)

        mocked = patcher.start()

        self.addCleanup(patcher.stop)

        return mocked

    def assert_no_exceptions(self):

        self.assertEqual(
            len(self.app.exception),
            0,
            [element.value for element in self.app.exception],
        )

    def find_button(self, label):

        return next(
            button
            for button in self.app.button
            if button.label == label
        )

    def navigate_to(self, page):
        """Navigate to a registered SmartStudy page."""

        page_path = f"ui/pages/{page}.py"

        self.app.switch_page(page_path).run()

        self.assert_no_exceptions()


    def change_provider(self, provider):

        self.navigate_to("settings")

        self.find_provider_selector().select(provider)

        self.app.run()

        self.assert_no_exceptions()

        self.navigate_to("assistant")

    def find_question_input(self):

        return next(
            element
            for element in self.app.text_area
            if element.label == "What would you like to learn?"
        )

    def find_provider_selector(self):

        return next(
            element
            for element in self.app.selectbox
            if element.label == "Choose your AI provider:"
        )

    def submit_question(self, question="Explain primary keys."):

        self.find_question_input().set_value(question)

        self.find_button("Ask SmartStudy").click()

        self.app.run()

        self.assert_no_exceptions()

    def markdown_text(self):

        return "\n".join(
            element.value
            for element in self.app.markdown
        )

    def caption_text(self):

        return "\n".join(
            element.value
            for element in self.app.caption
        )

    def warning_text(self):

        return "\n".join(
            element.value
            for element in self.app.warning
        )

    def error_text(self):

        return "\n".join(
            element.value
            for element in self.app.error
        )

    def test_application_loads(self):

        self.assert_no_exceptions()

        self.mock_agent.assert_not_called()
        self.mock_memory.assert_not_called()

    def test_empty_question_is_rejected(self):

        self.submit_question("   ")

        self.assertIn(
            "Please enter a question first.",
            self.warning_text(),
        )

        self.mock_agent.assert_not_called()
        self.mock_memory.assert_not_called()

    def test_successful_groq_response(self):

        self.submit_question()

        self.mock_agent.assert_called_once_with(
            question="Explain primary keys.",
            provider="groq",
        )

        self.assertIn(
            "A primary key uniquely identifies a row.",
            self.markdown_text(),
        )

        self.assertIn(
            "AI Provider: Groq",
            self.caption_text(),
        )

        self.mock_memory.assert_called_once_with(
            interaction_type="general_question",
            topic="Explain primary keys.",
            content="A primary key uniquely identifies a row.",
        )

    def test_successful_ollama_response(self):

        self.mock_agent.return_value = AgentResponse(
            answer="Ollama educational response.",
            provider="ollama",
            status="success",
        )

        self.change_provider("ollama")

        self.submit_question("Explain BFS.")

        self.mock_agent.assert_called_once_with(
            question="Explain BFS.",
            provider="ollama",
        )

        self.assertIn(
            "Ollama educational response.",
            self.markdown_text(),
        )

        self.assertIn(
            "AI Provider: Ollama",
            self.caption_text(),
        )

        self.mock_memory.assert_called_once()

    def test_partial_response_is_displayed_and_saved(self):

        self.mock_agent.return_value = AgentResponse(
            answer="Verified quiz accuracy: 50.00%",
            provider="groq",
            status="partial",
        )

        self.submit_question("Show my progress.")

        self.assertIn(
            "The workflow was partially completed.",
            self.warning_text(),
        )

        self.assertIn(
            "50.00%",
            self.markdown_text(),
        )

        self.mock_memory.assert_called_once()

    def test_failed_response_is_not_saved(self):

        self.mock_agent.return_value = AgentResponse(
            answer="AI provider unavailable.",
            provider="groq",
            status="failed",
        )

        self.submit_question()

        self.assertIn(
            "AI provider unavailable.",
            self.error_text(),
        )

        self.mock_memory.assert_not_called()

    def test_answer_persists_without_duplicate_history(self):

        self.submit_question()

        self.app.run()

        self.assert_no_exceptions()

        self.assertIn(
            "A primary key uniquely identifies a row.",
            self.markdown_text(),
        )

        self.mock_agent.assert_called_once()
        self.mock_memory.assert_called_once()

    def test_provider_label_preserves_original_provider(self):

        self.submit_question()

        self.change_provider("ollama")

        self.app.run()

        self.assert_no_exceptions()

        self.assertIn(
            "AI Provider: Groq",
            self.caption_text(),
        )

        self.mock_agent.assert_called_once()
        self.mock_memory.assert_called_once()

    def test_memory_failure_preserves_answer(self):

        self.mock_memory.side_effect = RuntimeError(
            "Database unavailable"
        )

        self.submit_question()

        self.assertIn(
            "could not be saved to learning history.",
            self.warning_text(),
        )

        self.assertIn(
            "A primary key uniquely identifies a row.",
            self.markdown_text(),
        )

    def test_unexpected_exception_clears_previous_answer(self):

        self.submit_question()

        self.mock_agent.side_effect = RuntimeError(
            "Sensitive technical information"
        )

        self.submit_question("Explain foreign keys.")

        self.assertIn(
            "Something went wrong",
            self.error_text(),
        )

        self.assertNotIn(
            "A primary key uniquely identifies a row.",
            self.markdown_text(),
        )

        self.assertNotIn(
            "Sensitive technical information",
            self.error_text(),
        )

        self.mock_memory.assert_called_once()

    def test_new_answer_replaces_previous_answer(self):

        self.submit_question()

        self.mock_agent.return_value = AgentResponse(
            answer="Foreign keys reference related records.",
            provider="groq",
            status="success",
        )

        self.submit_question("Explain foreign keys.")

        self.assertIn(
            "Foreign keys reference related records.",
            self.markdown_text(),
        )

        self.assertNotIn(
            "A primary key uniquely identifies a row.",
            self.markdown_text(),
        )

        self.assertEqual(self.mock_memory.call_count, 2)

    def test_question_whitespace_is_removed(self):

        self.submit_question("  Explain BFS.  ")

        self.mock_agent.assert_called_once_with(
            question="Explain BFS.",
            provider="groq",
        )

        self.mock_memory.assert_called_once_with(
            interaction_type="general_question",
            topic="Explain BFS.",
            content="A primary key uniquely identifies a row.",
        )


if __name__ == "__main__":
    unittest.main()
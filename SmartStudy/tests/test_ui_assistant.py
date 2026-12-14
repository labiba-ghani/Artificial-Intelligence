"""Regression tests for the redesigned assistant interface."""

from pathlib import Path
from unittest.mock import patch

import pytest

from streamlit.testing.v1 import AppTest

from agent.agent_response import AgentResponse
from ui.components.chat import SUGGESTED_PROMPTS


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"


@pytest.fixture
def assistant():

    with (
        patch(
            "agent.smartstudy_agent.run_agent_with_status"
        ) as agent,
        patch(
            "services.memory_service.record_learning_activity"
        ) as memory,
        patch(
            "services.memory_service.retrieve_learning_history",
            return_value=[],
        ),
        patch(
            "services.analytics_service.get_quiz_performance_summary",
            return_value={
                "total_quizzes": 0,
                "correct_answers": 0,
                "incorrect_answers": 0,
                "accuracy": 0.0,
            },
        ),
        patch(
            "services.analytics_service.get_learning_activity_summary",
            return_value={
                "general_questions": 0,
                "document_questions": 0,
                "quizzes": 0,
                "total_interactions": 0,
            },
        ),
        patch(
            "services.recommendation_service.get_display_recommendations",
            return_value=[],
        ),
    ):

        agent.return_value = AgentResponse(
            answer="A primary key uniquely identifies a row.",
            provider="groq",
            status="success",
        )

        app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=30,
        ).run()

        app.switch_page("ui/pages/assistant.py").run()

        assert not app.exception

        yield app, agent, memory


def submit_question(app, question):

    app.chat_input(
        key="assistant_question"
    ).set_value(question).run()

    assert not app.exception


def test_four_suggested_prompts_exist():

    assert len(SUGGESTED_PROMPTS) == 4


def test_suggested_prompt_titles_are_unique():

    titles = [
        prompt[0] for prompt in SUGGESTED_PROMPTS
    ]

    assert len(titles) == len(set(titles))


def test_suggested_questions_are_not_empty():

    assert all(
        prompt[2].strip()
        for prompt in SUGGESTED_PROMPTS
    )


def test_initial_page_does_not_call_agent(assistant):

    app, agent, memory = assistant

    assert not app.exception

    agent.assert_not_called()
    memory.assert_not_called()


@pytest.mark.parametrize("index", range(4))
def test_prompt_populates_composer(assistant, index):

    app, agent, memory = assistant

    app.button(
        key=f"assistant_prompt_{index}"
    ).click().run()

    assert not app.exception

    assert app.session_state[
        "assistant_last_prefilled_prompt"
    ] == SUGGESTED_PROMPTS[index][2]

    agent.assert_not_called()
    memory.assert_not_called()


def test_submitted_question_is_preserved(assistant):

    app, agent, memory = assistant

    submit_question(app, "  Explain primary keys.  ")

    assert (
        app.session_state["assistant_submitted_question"]
        == "Explain primary keys."
    )

    agent.assert_called_once()
    memory.assert_called_once()


def test_question_persists_after_rerun(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain primary keys.")

    app.run()

    assert (
        app.session_state["assistant_submitted_question"]
        == "Explain primary keys."
    )

    agent.assert_called_once()
    memory.assert_called_once()


def test_blank_question_does_not_call_agent(assistant):

    app, agent, memory = assistant

    submit_question(app, "   ")

    assert any(
        "Please enter a question first." in warning.value
        for warning in app.warning
    )

    agent.assert_not_called()
    memory.assert_not_called()


def test_memory_warning_persists_after_rerun(assistant):

    app, agent, memory = assistant

    memory.side_effect = RuntimeError("Database unavailable")

    submit_question(app, "Explain primary keys.")

    app.run()

    assert any(
        "could not be saved to learning history"
        in warning.value
        for warning in app.warning
    )

    assert app.session_state[
        "assistant_history_save_failed"
    ] is True

    memory.assert_called_once()


def test_new_question_preserves_previous_question(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain primary keys.")
    submit_question(app, "Explain foreign keys.")

    assert (
        app.session_state["assistant_submitted_question"]
        == "Explain foreign keys."
    )

    conversation = app.session_state["assistant_conversation"]

    assert len(conversation) == 2

    assert [entry["question"] for entry in conversation] == [
        "Explain primary keys.",
        "Explain foreign keys.",
    ]

    assert agent.call_count == 2
    assert memory.call_count == 2


def test_exception_preserves_previous_conversation(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain primary keys.")

    agent.side_effect = RuntimeError(
        "Sensitive internal details"
    )

    submit_question(app, "Explain foreign keys.")

    assert "general_response" not in app.session_state

    assert (
        "assistant_submitted_question"
        not in app.session_state
    )

    assert all(
        "Sensitive internal details" not in error.value
        for error in app.error
    )

    conversation = app.session_state["assistant_conversation"]

    assert len(conversation) == 2
    assert conversation[0]["response"] is not None
    assert conversation[1]["error"] is not None

    memory.assert_called_once()


def test_failed_response_is_not_saved(assistant):

    app, agent, memory = assistant

    agent.return_value = AgentResponse(
        answer="Provider unavailable.",
        provider="groq",
        status="failed",
    )

    submit_question(app, "Explain BFS.")

    assert any(
        "Provider unavailable." in error.value
        for error in app.error
    )

    memory.assert_not_called()


def test_partial_response_is_preserved(assistant):

    app, agent, memory = assistant

    agent.return_value = AgentResponse(
        answer="Verified quiz accuracy: 50.00%",
        provider="groq",
        status="partial",
    )

    submit_question(app, "Analyze my progress.")

    assert any(
        "partially completed" in warning.value
        for warning in app.warning
    )

    assert any(
        "50.00%" in markdown.value
        for markdown in app.markdown
    )

    memory.assert_called_once()


def test_new_request_preserves_previous_history_warning(assistant):

    app, agent, memory = assistant

    memory.side_effect = RuntimeError("Database unavailable")

    submit_question(app, "Explain primary keys.")

    memory.side_effect = None

    submit_question(app, "Explain foreign keys.")

    assert any(
        "could not be saved to learning history"
        in warning.value
        for warning in app.warning
    )

    conversation = app.session_state["assistant_conversation"]

    assert conversation[0]["history_save_failed"] is True
    assert conversation[1]["history_save_failed"] is False


def test_clear_chat_requires_confirmation(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain arrays.")

    app.button(
        key="assistant_clear_chat"
    ).click().run()

    assert not app.exception

    assert len(
        app.session_state["assistant_conversation"]
    ) == 1

    assert any(
        "Clear this conversation?" in warning.value
        for warning in app.warning
    )

    memory.assert_called_once()


def test_cancel_clear_preserves_conversation(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain arrays.")

    app.button(
        key="assistant_clear_chat"
    ).click().run()

    app.button(
        key="assistant_cancel_clear"
    ).click().run()

    assert not app.exception

    assert len(
        app.session_state["assistant_conversation"]
    ) == 1

    agent.assert_called_once()
    memory.assert_called_once()


def test_confirm_clear_removes_only_visible_chat(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain arrays.")
    submit_question(app, "Explain stacks.")

    app.button(
        key="assistant_clear_chat"
    ).click().run()

    app.button(
        key="assistant_confirm_clear"
    ).click().run()

    assert not app.exception

    assert app.session_state["assistant_conversation"] == []

    assert "general_response" not in app.session_state

    assert app.session_state["provider"] == "groq"

    assert agent.call_count == 2
    assert memory.call_count == 2


def test_conversation_survives_navigation(assistant):

    app, agent, memory = assistant

    submit_question(app, "Explain arrays.")
    submit_question(app, "Explain stacks.")

    app.switch_page("ui/pages/settings.py").run()
    app.switch_page("ui/pages/assistant.py").run()

    assert not app.exception

    assert len(
        app.session_state["assistant_conversation"]
    ) == 2

    assert agent.call_count == 2
    assert memory.call_count == 2


def test_multiple_messages_do_not_duplicate_history(assistant):

    app, agent, memory = assistant

    for question in [
        "Explain arrays.",
        "Explain stacks.",
        "Explain queues.",
    ]:
        submit_question(app, question)

    app.run()
    app.run()

    assert not app.exception

    assert len(
        app.session_state["assistant_conversation"]
    ) == 3

    assert agent.call_count == 3
    assert memory.call_count == 3

"""Regression tests for the SmartStudy settings workspace."""

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from ui.components.settings import (
    PROVIDER_DETAILS,
    render_provider_cards,
)


PAGE_PATH = (
    Path(__file__).resolve().parents[1]
    / "ui"
    / "pages"
    / "settings.py"
)


@pytest.fixture
def app():
    application = AppTest.from_file(
        str(PAGE_PATH),
        default_timeout=30,
    ).run()

    assert not application.exception

    return application


def get_selector(app):
    return app.selectbox(
        key="settings_provider_widget"
    )


def test_settings_loads(app):
    assert not app.exception


def test_default_provider(app):
    assert app.session_state["provider"] == "groq"
    assert get_selector(app).value == "groq"


def test_supported_provider_options(app):
    assert get_selector(app).options == [
        "Groq",
        "Ollama",
    ]


def test_select_ollama(app):
    get_selector(app).select("ollama").run()

    assert not app.exception
    assert app.session_state["provider"] == "ollama"


def test_switch_back_to_groq(app):
    get_selector(app).select("ollama").run()
    get_selector(app).select("groq").run()

    assert not app.exception
    assert app.session_state["provider"] == "groq"


def test_provider_survives_rerun(app):
    get_selector(app).select("ollama").run()

    app.run()

    assert get_selector(app).value == "ollama"
    assert app.session_state["provider"] == "ollama"


def test_existing_provider_is_restored():
    application = AppTest.from_file(
        str(PAGE_PATH),
        default_timeout=30,
    )

    application.session_state["provider"] = "ollama"

    application.run()

    assert not application.exception
    assert get_selector(application).value == "ollama"


def test_provider_change_preserves_learning_state(app):
    learning_state = {
        "general_answer": "Previous answer",
        "pdf_filename": "notes.pdf",
        "pdf_data": {"has_text": True},
        "current_quiz": {"question": "Example"},
        "quiz_result": {"score": 1},
        "quiz_history_save_failed": True,
        "quiz_database_session_id": 12,
        "study_schedule": [{"day": 1}],
    }

    for key, value in learning_state.items():
        app.session_state[key] = value

    get_selector(app).select("ollama").run()

    assert not app.exception

    for key, value in learning_state.items():
        assert app.session_state[key] == value


def test_provider_selection_does_not_call_ai(app):
    with patch(
        "agent.smartstudy_agent.run_agent_with_status"
    ) as agent:
        with patch(
            "services.ai_provider.ask_ai"
        ) as ask_ai:
            get_selector(app).select("ollama").run()

            agent.assert_not_called()
            ask_ai.assert_not_called()


def test_provider_selection_does_not_write_history(app):
    with patch(
        "services.memory_service.record_learning_activity"
    ) as save_history:
        get_selector(app).select("ollama").run()

        save_history.assert_not_called()


def test_appearance_instructions(app):
    markdown = "\n".join(
        element.value for element in app.markdown
    )

    assert "How to change your theme" in markdown
    assert "Light" in markdown
    assert "Dark" in markdown


def test_outdated_theme_message_removed(app):
    markdown = "\n".join(
        element.value for element in app.markdown
    )

    assert (
        "Custom theme switching will be available"
        not in markdown
    )


def test_appearance_preference_is_not_overwritten(app):
    app.session_state["appearance"] = "dark"

    app.run()

    assert app.session_state["appearance"] == "dark"


def test_privacy_information(app):
    markdown = "\n".join(
        element.value for element in app.markdown
    )

    assert "SQLite" in markdown
    assert "cloud provider" in markdown
    assert "Credentials" in markdown


def test_provider_status_is_not_connectivity_claim(app):
    captions = "\n".join(
        element.value for element in app.caption
    )

    assert "does not verify provider connectivity" in captions


def test_application_information(app):
    markdown = "\n".join(
        element.value for element in app.markdown
    )

    assert (
        "Agentic AI-Based Personalized Learning Assistant"
        in markdown
    )


def test_supported_provider_metadata():
    assert set(PROVIDER_DETAILS) == {
        "groq",
        "ollama",
    }


def test_invalid_provider_card_is_rejected():
    with pytest.raises(ValueError):
        render_provider_cards("unsupported")

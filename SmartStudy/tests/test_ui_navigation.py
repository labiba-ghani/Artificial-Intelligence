
"""Regression tests for SmartStudy multipage navigation."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from ui.session import (
    get_provider,
    has_active_document,
    is_quiz_answer_locked,
    set_provider,
)


APP_PATH = Path(__file__).resolve().parents[1] / "app.py"

PAGES = (
    "home",
    "assistant",
    "documents",
    "quizzes",
    "analytics",
    "recommendations",
    "planner",
    "history",
    "settings",
)


@pytest.fixture
def app():
    """Create an isolated Streamlit application session."""

    application = AppTest.from_file(
        str(APP_PATH),
        default_timeout=30,
    ).run()

    assert not application.exception

    return application


def navigate(app, page):
    """Navigate using Streamlit's public testing API."""

    app.switch_page(f"ui/pages/{page}.py").run()

    assert not app.exception, f"Page failed: {page}"

    return app


@pytest.fixture
def document_state():
    """Provide representative document session data."""

    return {
        "pdf_file_id": "test-document-fingerprint",
        "pdf_filename": "test-notes.pdf",
        "pdf_data": {
            "page_count": 1,
            "pages": [
                {
                    "page_number": 1,
                    "text": "Breadth-first search.",
                }
            ],
            "full_text": "Breadth-first search.",
            "has_text": True,
        },
        "pdf_chunks": [
            {
                "chunk_id": 0,
                "page_number": 1,
                "text": "Breadth-first search.",
            }
        ],
    }


@pytest.fixture
def quiz_state():
    """Provide a completed quiz session."""

    return {
        "current_quiz": {
            "question": "What does BFS stand for?",
            "options": [
                "Breadth-first search",
                "Binary-first search",
                "Best-first sorting",
                "Backward file search",
            ],
            "correct_answer": 0,
            "explanation": "BFS explores nodes level by level.",
        },
        "active_quiz_topic": "BFS",
        "quiz_difficulty": "medium",
        "quiz_selected_answer": 0,
        "quiz_result": {
            "is_correct": True,
            "score": 1,
            "selected_answer": 0,
            "correct_answer": 0,
            "explanation": "BFS explores nodes level by level.",
        },
    }


@pytest.mark.parametrize("page", PAGES)
def test_registered_page_loads(app, page):
    """Every registered page must load without exceptions."""

    navigate(app, page)


def test_navigation_preserves_provider(app):
    """Provider preference must survive page changes."""

    set_provider(app.session_state, "ollama")

    for page in ("assistant", "home", "settings", "history"):
        navigate(app, page)

        assert get_provider(app.session_state) == "ollama"


def test_provider_can_be_changed_from_settings(app):
    """Settings must update the shared provider preference."""

    navigate(app, "settings")

    selector = next(
        widget
        for widget in app.selectbox
        if widget.label == "Choose your AI provider:"
    )

    selector.select("ollama")
    app.run()

    assert not app.exception
    assert get_provider(app.session_state) == "ollama"

    navigate(app, "assistant")

    assert get_provider(app.session_state) == "ollama"


def test_document_survives_navigation(app, document_state):
    """Changing pages must not remove uploaded document state."""

    for key, value in document_state.items():
        app.session_state[key] = value

    for page in ("documents", "assistant", "home", "documents"):
        navigate(app, page)

        assert has_active_document(app.session_state)

        assert (
            app.session_state["pdf_file_id"]
            == document_state["pdf_file_id"]
        )

        assert (
            app.session_state["pdf_filename"]
            == document_state["pdf_filename"]
        )

        assert (
            app.session_state["pdf_data"]
            == document_state["pdf_data"]
        )

        assert (
            app.session_state["pdf_chunks"]
            == document_state["pdf_chunks"]
        )


def test_completed_quiz_survives_navigation(
    app,
    document_state,
    quiz_state,
):
    """Completed quiz state must survive page changes."""

    from services.rag_service import DocumentRetriever

    for key, value in document_state.items():
        app.session_state[key] = value

    app.session_state["pdf_retriever"] = DocumentRetriever(
        document_state["pdf_chunks"]
    )

    for key, value in quiz_state.items():
        app.session_state[key] = value

    for page in ("quizzes", "home", "assistant", "quizzes"):
        navigate(app, page)

        assert is_quiz_answer_locked(app.session_state)

        assert (
            app.session_state["quiz_result"]
            == quiz_state["quiz_result"]
        )

        assert (
            app.session_state["quiz_selected_answer"] == 0
        )

    answer_widget = app.radio(key="quiz_answer_widget")

    assert answer_widget.disabled
    assert answer_widget.value == 0

    submit_button = next(
        button
        for button in app.button
        if button.label == "Submit Answer"
    )

    assert submit_button.disabled


def test_navigation_does_not_duplicate_quiz_history(
    app,
    document_state,
    quiz_state,
    monkeypatch,
):
    """Rendering a completed quiz must not save it again."""

    from unittest.mock import Mock

    from services import memory_service
    from services.rag_service import DocumentRetriever

    save_history = Mock()

    monkeypatch.setattr(
        memory_service,
        "record_learning_activity",
        save_history,
    )

    for key, value in document_state.items():
        app.session_state[key] = value

    app.session_state["pdf_retriever"] = DocumentRetriever(
        document_state["pdf_chunks"]
    )

    for key, value in quiz_state.items():
        app.session_state[key] = value

    navigate(app, "quizzes")

    app.run()

    navigate(app, "home")
    navigate(app, "quizzes")

    app.run()

    assert not app.exception

    save_history.assert_not_called()


def test_appearance_preference_survives_navigation(app):
    """Appearance state must survive navigation."""

    from ui.session import get_appearance, set_appearance

    set_appearance(app.session_state, "dark")

    for page in ("assistant", "settings", "home"):
        navigate(app, page)

        assert get_appearance(app.session_state) == "dark"

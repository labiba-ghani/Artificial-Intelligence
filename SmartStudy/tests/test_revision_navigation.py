"""Tests for safe Learning Compass navigation."""

import pytest

from ui.revision_navigation import (
    REVISION_REQUEST_KEY,
    prepare_revision_request,
    get_revision_request,
    consume_revision_request,
    build_revision_prompt,
)


@pytest.mark.parametrize(
    "destination",
    ["assistant", "quizzes"],
)
def test_prepare_request(destination):
    state = {}

    prepare_revision_request(state, "CSP", destination)

    assert state[REVISION_REQUEST_KEY] == {
        "topic": "constraint satisfaction problem",
        "destination": destination,
    }


def test_existing_learning_state_preserved():
    state = {
        "current_quiz": {"question": "Existing question"},
        "quiz_result": {"score": 1},
        "quiz_practice_session": {"topic": "Python"},
        "quiz_history_save_failed": True,
        "quiz_database_session_id": 12,
        "general_answer": "Existing answer",
        "provider": "ollama",
    }

    original = state.copy()

    prepare_revision_request(state, "CSP", "assistant")

    for key, value in original.items():
        assert state[key] == value


def test_wrong_destination_does_not_consume():
    state = {}

    prepare_revision_request(state, "Python", "assistant")

    assert consume_revision_request(
        state, "quizzes"
    ) is None

    assert REVISION_REQUEST_KEY in state


def test_request_consumed_once():
    state = {}

    prepare_revision_request(state, "Python", "quizzes")

    request = consume_revision_request(state, "quizzes")

    assert request["topic"] == "python"
    assert REVISION_REQUEST_KEY not in state

    assert consume_revision_request(
        state, "quizzes"
    ) is None


def test_latest_request_replaces_previous_request():
    state = {}

    prepare_revision_request(state, "Python", "assistant")
    prepare_revision_request(state, "Java", "quizzes")

    assert get_revision_request(
        state, "assistant"
    ) is None

    assert get_revision_request(
        state, "quizzes"
    )["topic"] == "java"


def test_request_copy_protects_state():
    state = {}

    prepare_revision_request(state, "Python", "assistant")

    request = get_revision_request(state, "assistant")
    request["topic"] = "changed"

    assert state[REVISION_REQUEST_KEY]["topic"] == "python"


@pytest.mark.parametrize(
    "topic",
    [None, "", " ", 123, "What is Python?"],
)
def test_invalid_topic(topic):
    state = {}

    with pytest.raises(ValueError):
        prepare_revision_request(
            state, topic, "assistant"
        )

    assert state == {}


def test_invalid_destination():
    state = {}

    with pytest.raises(ValueError):
        prepare_revision_request(
            state, "Python", "unknown"
        )

    assert state == {}


def test_missing_request():
    assert get_revision_request({}, "assistant") is None


def test_revision_prompt():
    prompt = build_revision_prompt("CSP")

    assert "constraint satisfaction problem" in prompt
    assert "worked examples" in prompt
    assert "common mistakes" in prompt


def test_invalid_revision_prompt():
    with pytest.raises(ValueError):
        build_revision_prompt("")


def test_invalid_request_preserves_previous_request():
    state = {}

    prepare_revision_request(state, "Python", "assistant")

    original = state.copy()

    with pytest.raises(ValueError):
        prepare_revision_request(state, "", "quizzes")

    assert state == original


def test_assistant_receives_editable_revision_prompt(monkeypatch):

    import streamlit as st

    monkeypatch.setattr(
        st,
        "page_link",
        lambda *args, **kwargs: None,
    )

    from pathlib import Path
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]

    app = AppTest.from_file(
        str(root / "ui/pages/assistant.py"),
        default_timeout=30,
    )

    prepare_revision_request(
        app.session_state,
        "CSP",
        "assistant",
    )

    with patch(
        "agent.smartstudy_agent.run_agent_with_status"
    ) as agent:

        app.run()

        assert len(app.exception) == 0

        assert app.text_area(
            key="assistant_question"
        ).value == build_revision_prompt("CSP")

        assert get_revision_request(
            app.session_state,
            "assistant",
        ) is None

        agent.assert_not_called()

        app.text_area(
            key="assistant_question"
        ).set_value("My edited revision question").run()

        assert app.text_area(
            key="assistant_question"
        ).value == "My edited revision question"

        agent.assert_not_called()


def test_quiz_request_waits_for_document(monkeypatch):

    import streamlit as st

    monkeypatch.setattr(
        st,
        "page_link",
        lambda *args, **kwargs: None,
    )

    from pathlib import Path
    from unittest.mock import patch
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]

    app = AppTest.from_file(
        str(root / "ui/pages/quizzes.py"),
        default_timeout=30,
    )

    prepare_revision_request(
        app.session_state,
        "CSP",
        "quizzes",
    )

    with patch(
        "services.adaptive_quiz_service."
        "generate_adaptive_quiz_from_pdf"
    ) as generator:

        app.run()

        assert len(app.exception) == 0

        assert get_revision_request(
            app.session_state,
            "quizzes",
        )["topic"] == "constraint satisfaction problem"

        generator.assert_not_called()


def test_quiz_request_can_be_dismissed(monkeypatch):

    import streamlit as st

    monkeypatch.setattr(
        st,
        "page_link",
        lambda *args, **kwargs: None,
    )

    from pathlib import Path
    from streamlit.testing.v1 import AppTest

    root = Path(__file__).resolve().parents[1]

    app = AppTest.from_file(
        str(root / "ui/pages/quizzes.py"),
        default_timeout=30,
    )

    prepare_revision_request(
        app.session_state,
        "Python",
        "quizzes",
    )

    app.run()

    app.button(
        key="dismiss_compass_quiz_request"
    ).click().run()

    assert len(app.exception) == 0

    assert get_revision_request(
        app.session_state,
        "quizzes",
    ) is None


def test_navigation_does_not_change_provider():

    state = {"provider": "ollama"}

    prepare_revision_request(
        state,
        "CSP",
        "assistant",
    )

    consume_revision_request(
        state,
        "assistant",
    )

    assert state["provider"] == "ollama"

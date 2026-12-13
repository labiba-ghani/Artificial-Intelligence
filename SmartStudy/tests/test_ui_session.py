
"""Unit tests for SmartStudy's shared presentation state."""

import pytest

from ui.session import (
    initialize_session,
    get_provider,
    set_provider,
    get_appearance,
    set_appearance,
    clear_quiz_state,
    clear_document_state,
    clear_assistant_state,
    has_active_document,
    has_searchable_document,
    is_same_document,
    store_document,
    has_active_quiz,
    is_quiz_answer_locked,
)


@pytest.fixture
def document_state():
    return {
        "provider": "ollama",
        "appearance": "dark",
        "pdf_file_id": "document-001",
        "pdf_filename": "lecture.pdf",
        "pdf_data": {"has_text": True},
        "pdf_chunks": [{"text": "Lecture content"}],
        "pdf_retriever": object(),
        "document_result": {"answer": "Document answer"},
        "current_quiz": {"question": "Example question"},
        "quiz_result": {"correct": True},
        "quiz_selected_answer": "A",
        "active_quiz_topic": "Databases",
        "quiz_difficulty": "medium",
        "general_response": "Assistant response",
    }


def test_initialize_session_defaults():
    state = {}

    initialize_session(state)

    assert state["provider"] == "groq"
    assert state["appearance"] == "system"


def test_initialize_preserves_existing_preferences():
    state = {
        "provider": "ollama",
        "appearance": "dark",
    }

    initialize_session(state)

    assert state["provider"] == "ollama"
    assert state["appearance"] == "dark"


def test_initialize_preserves_learning_progress(document_state):
    original = document_state.copy()

    initialize_session(document_state)

    assert document_state == original


def test_initialize_repairs_invalid_preferences():
    state = {
        "provider": "invalid",
        "appearance": "invalid",
    }

    initialize_session(state)

    assert state["provider"] == "groq"
    assert state["appearance"] == "system"


def test_get_provider_default():
    assert get_provider({}) == "groq"


def test_get_provider_invalid():
    assert get_provider({"provider": "invalid"}) == "groq"


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_set_supported_provider(provider):
    state = {}

    set_provider(state, provider)

    assert get_provider(state) == provider


def test_reject_unsupported_provider():
    state = {"provider": "groq"}

    with pytest.raises(ValueError):
        set_provider(state, "invalid")

    assert state["provider"] == "groq"


def test_get_appearance_default():
    assert get_appearance({}) == "system"


def test_get_appearance_invalid():
    assert get_appearance({"appearance": "invalid"}) == "system"


@pytest.mark.parametrize(
    "appearance",
    ["system", "light", "dark"],
)
def test_set_supported_appearance(appearance):
    state = {}

    set_appearance(state, appearance)

    assert get_appearance(state) == appearance


def test_reject_unsupported_appearance():
    state = {"appearance": "dark"}

    with pytest.raises(ValueError):
        set_appearance(state, "invalid")

    assert state["appearance"] == "dark"


def test_clear_quiz_preserves_document(document_state):
    clear_quiz_state(document_state)

    assert "current_quiz" not in document_state
    assert "quiz_result" not in document_state
    assert "quiz_selected_answer" not in document_state
    assert "active_quiz_topic" not in document_state
    assert "quiz_difficulty" not in document_state

    assert "pdf_data" in document_state
    assert "pdf_retriever" in document_state
    assert "document_result" in document_state


def test_clear_document_removes_dependent_state(document_state):
    clear_document_state(document_state)

    assert "pdf_file_id" not in document_state
    assert "pdf_filename" not in document_state
    assert "pdf_data" not in document_state
    assert "pdf_chunks" not in document_state
    assert "pdf_retriever" not in document_state
    assert "document_result" not in document_state

    assert "current_quiz" not in document_state
    assert "quiz_result" not in document_state
    assert "quiz_selected_answer" not in document_state
    assert "active_quiz_topic" not in document_state
    assert "quiz_difficulty" not in document_state


def test_clear_document_preserves_unrelated_state(document_state):
    clear_document_state(document_state)

    assert document_state["provider"] == "ollama"
    assert document_state["appearance"] == "dark"
    assert document_state["general_response"] == "Assistant response"


def test_clear_assistant_preserves_document(document_state):
    document_state["general_answer"] = "Old answer"

    clear_assistant_state(document_state)

    assert "general_answer" not in document_state
    assert "general_response" not in document_state
    assert "pdf_data" in document_state
    assert "current_quiz" in document_state


def test_clear_functions_are_safe_on_empty_state():
    state = {}

    clear_quiz_state(state)
    clear_document_state(state)
    clear_assistant_state(state)

    assert state == {}


def test_has_active_document(document_state):
    assert has_active_document(document_state)


def test_no_active_document():
    assert not has_active_document({})


def test_has_searchable_document(document_state):
    assert has_searchable_document(document_state)


def test_document_without_text_is_not_searchable(document_state):
    document_state["pdf_data"]["has_text"] = False

    assert not has_searchable_document(document_state)


def test_document_without_retriever_is_not_searchable(document_state):
    document_state["pdf_retriever"] = None

    assert not has_searchable_document(document_state)


def test_document_without_chunks_is_not_searchable(document_state):
    document_state["pdf_chunks"] = []

    assert not has_searchable_document(document_state)


def test_same_document_detection(document_state):
    assert is_same_document(document_state, "document-001")
    assert not is_same_document(document_state, "document-002")


def test_store_first_document():
    state = {}
    retriever = object()

    store_document(
        state,
        file_id="document-001",
        filename="lecture.pdf",
        pdf_data={"has_text": True},
        chunks=[{"text": "Lecture notes"}],
        retriever=retriever,
    )

    assert has_active_document(state)
    assert has_searchable_document(state)
    assert state["pdf_retriever"] is retriever
    assert state["pdf_filename"] == "lecture.pdf"


def test_store_new_document_clears_previous_results(document_state):
    store_document(
        document_state,
        file_id="document-002",
        filename="new_lecture.pdf",
        pdf_data={"has_text": True},
        chunks=[{"text": "New lecture notes"}],
        retriever=object(),
    )

    assert document_state["pdf_file_id"] == "document-002"
    assert "document_result" not in document_state
    assert "current_quiz" not in document_state
    assert "quiz_result" not in document_state
    assert "quiz_selected_answer" not in document_state
    assert "active_quiz_topic" not in document_state
    assert "quiz_difficulty" not in document_state

    assert document_state["provider"] == "ollama"


def test_store_same_document_preserves_progress(document_state):
    store_document(
        document_state,
        file_id="document-001",
        filename="lecture.pdf",
        pdf_data=document_state["pdf_data"],
        chunks=document_state["pdf_chunks"],
        retriever=document_state["pdf_retriever"],
    )

    assert "current_quiz" in document_state
    assert "quiz_result" in document_state
    assert "document_result" in document_state


def test_store_document_rejects_empty_fingerprint(document_state):
    original = document_state.copy()

    with pytest.raises(ValueError):
        store_document(
            document_state,
            file_id="",
            filename="lecture.pdf",
            pdf_data={},
            chunks=[],
            retriever=None,
        )

    assert document_state == original


def test_store_document_rejects_invalid_pdf_data(document_state):
    original = document_state.copy()

    with pytest.raises(TypeError):
        store_document(
            document_state,
            file_id="document-002",
            filename="lecture.pdf",
            pdf_data=None,
            chunks=[],
            retriever=None,
        )

    assert document_state == original


def test_has_active_quiz(document_state):
    assert has_active_quiz(document_state)


def test_no_active_quiz():
    assert not has_active_quiz({})


def test_evaluated_quiz_is_locked(document_state):
    assert is_quiz_answer_locked(document_state)


def test_unevaluated_quiz_is_unlocked():
    state = {"current_quiz": {"question": "Example"}}

    assert not is_quiz_answer_locked(state)


def test_incorrect_answer_still_locks_quiz():
    state = {"quiz_result": {"correct": False}}

    assert is_quiz_answer_locked(state)


def test_provider_change_preserves_previous_response(document_state):
    set_provider(document_state, "groq")

    assert document_state["provider"] == "groq"
    assert document_state["general_response"] == "Assistant response"
    assert "current_quiz" in document_state


def test_appearance_change_preserves_learning_state(document_state):
    set_appearance(document_state, "light")

    assert document_state["appearance"] == "light"
    assert "current_quiz" in document_state
    assert "pdf_data" in document_state
    assert "general_response" in document_state


"""Shared presentation state for SmartStudy's multipage interface."""

from collections.abc import MutableMapping
from typing import Any


SUPPORTED_PROVIDERS = ("groq", "ollama")
SUPPORTED_APPEARANCES = ("system", "light", "dark")

DEFAULT_PROVIDER = "groq"
DEFAULT_APPEARANCE = "system"

QUIZ_STATE_KEYS = (
    "quiz_practice_session",
    "quiz_database_session_id",
    "quiz_attempt_id",
    "quiz_end_confirmation",
    "current_quiz",
    "quiz_result",
    "quiz_selected_answer",
    "active_quiz_topic",
    "quiz_difficulty",
    "quiz_history_save_failed",
    "quiz_answer_widget",
)

DOCUMENT_STATE_KEYS = (
    "pdf_file_id",
    "pdf_data",
    "pdf_chunks",
    "pdf_retriever",
    "pdf_filename",
    "document_result",
)

ASSISTANT_STATE_KEYS = (
    "general_answer",
    "general_response",
    "assistant_conversation",
    "assistant_submitted_question",
    "assistant_history_save_failed",
    "assistant_question",
    "assistant_clear_requested",
    "assistant_pending_prompt",
    "assistant_last_prefilled_prompt",
)


def initialize_session(
    state: MutableMapping[str, Any],
) -> None:
    """Initialize shared preferences without resetting learning progress."""

    if state.get("provider") not in SUPPORTED_PROVIDERS:
        state["provider"] = DEFAULT_PROVIDER

    if state.get("appearance") not in SUPPORTED_APPEARANCES:
        state["appearance"] = DEFAULT_APPEARANCE


def get_provider(
    state: MutableMapping[str, Any],
) -> str:
    """Return the current supported AI provider."""

    provider = state.get("provider")

    if provider not in SUPPORTED_PROVIDERS:
        return DEFAULT_PROVIDER

    return provider


def set_provider(
    state: MutableMapping[str, Any],
    provider: str,
) -> None:
    """Update the shared AI provider preference."""

    if provider not in SUPPORTED_PROVIDERS:
        raise ValueError("Unsupported AI provider.")

    state["provider"] = provider


def get_appearance(
    state: MutableMapping[str, Any],
) -> str:
    """Return the current appearance preference."""

    appearance = state.get("appearance")

    if appearance not in SUPPORTED_APPEARANCES:
        return DEFAULT_APPEARANCE

    return appearance


def set_appearance(
    state: MutableMapping[str, Any],
    appearance: str,
) -> None:
    """Update the shared appearance preference."""

    if appearance not in SUPPORTED_APPEARANCES:
        raise ValueError("Unsupported appearance preference.")

    state["appearance"] = appearance


def clear_quiz_state(
    state: MutableMapping[str, Any],
) -> None:
    """Remove the active quiz and its associated progress."""

    for key in QUIZ_STATE_KEYS:
        state.pop(key, None)


def clear_document_state(
    state: MutableMapping[str, Any],
) -> None:
    """Remove the active document and document-dependent quiz state."""

    for key in DOCUMENT_STATE_KEYS:
        state.pop(key, None)

    clear_quiz_state(state)


def clear_assistant_state(
    state: MutableMapping[str, Any],
) -> None:
    """Remove previous general assistant responses."""

    for key in ASSISTANT_STATE_KEYS:
        state.pop(key, None)


def has_active_document(
    state: MutableMapping[str, Any],
) -> bool:
    """Check whether a processed document is available."""

    return (
        bool(state.get("pdf_file_id"))
        and state.get("pdf_data") is not None
    )


def has_searchable_document(
    state: MutableMapping[str, Any],
) -> bool:
    """Check whether the active document supports text retrieval."""

    if not has_active_document(state):
        return False

    pdf_data = state.get("pdf_data")

    return (
        isinstance(pdf_data, dict)
        and bool(pdf_data.get("has_text"))
        and bool(state.get("pdf_chunks"))
        and state.get("pdf_retriever") is not None
    )


def is_same_document(
    state: MutableMapping[str, Any],
    file_id: str,
) -> bool:
    """Check whether a document has already been processed."""

    return (
        has_active_document(state)
        and state.get("pdf_file_id") == file_id
    )


def store_document(
    state: MutableMapping[str, Any],
    *,
    file_id: str,
    filename: str,
    pdf_data: dict[str, Any],
    chunks: list,
    retriever: Any,
) -> None:
    """Store processed document data and reset obsolete results."""

    if not file_id:
        raise ValueError("Document fingerprint is required.")

    if not isinstance(pdf_data, dict):
        raise TypeError("PDF data must be a dictionary.")

    if not is_same_document(state, file_id):
        clear_document_state(state)

    state["pdf_file_id"] = file_id
    state["pdf_filename"] = filename
    state["pdf_data"] = pdf_data
    state["pdf_chunks"] = chunks
    state["pdf_retriever"] = retriever


def has_active_quiz(
    state: MutableMapping[str, Any],
) -> bool:
    """Check whether an active quiz is available."""

    return bool(state.get("current_quiz"))


def is_quiz_answer_locked(
    state: MutableMapping[str, Any],
) -> bool:
    """Check whether the current quiz has been evaluated."""

    return state.get("quiz_result") is not None

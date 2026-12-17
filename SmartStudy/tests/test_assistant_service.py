"""Regression tests for Assistant study-mode routing."""

from unittest.mock import Mock

import pytest

from agent.agent_response import AgentResponse
from services import assistant_service


@pytest.fixture
def grounded_workflow(monkeypatch):

    retriever = Mock()
    retriever.missing_queries = []

    factory = Mock(return_value=retriever)

    answer = Mock(return_value={
        "answer": "A primary key uniquely identifies a row.",
        "sources": [
            {
                "file_id": "mysql",
                "filename": "MySQL Handbook.pdf",
                "page_number": 33,
                "chunk_id": 1,
                "score": 0.8,
            },
        ],
    })

    monkeypatch.setattr(
        assistant_service,
        "LibraryRetriever",
        factory,
    )

    monkeypatch.setattr(
        assistant_service.rag_answer_service,
        "answer_from_document",
        answer,
    )

    return retriever, factory, answer


def test_general_mode(monkeypatch):

    expected = AgentResponse(
        answer="General academic answer",
        provider="groq",
        status="success",
    )

    agent = Mock(return_value=expected)

    monkeypatch.setattr(
        assistant_service.smartstudy_agent,
        "run_agent_with_status",
        agent,
    )

    result = assistant_service.answer_question(
        "Explain binary search."
    )

    assert result == expected

    agent.assert_called_once_with(
        question="Explain binary search.",
        provider="groq",
    )


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_active_book_mode(grounded_workflow, provider):

    retriever, factory, answer = grounded_workflow

    result = assistant_service.answer_question(
        "What is a primary key?",
        provider=provider,
        mode="active_book",
        file_ids=["mysql"],
    )

    assert result.status == "success"
    assert result.study_mode == "active_book"
    assert result.sources

    factory.assert_called_once_with(["mysql"])

    answer.assert_called_once_with(
        question="What is a primary key?",
        retriever=retriever,
        provider=provider,
    )


def test_library_mode(grounded_workflow):

    _, factory, _ = grounded_workflow

    result = assistant_service.answer_question(
        "Explain both topics.",
        mode="library",
        file_ids=["mysql", "ai"],
    )

    assert result.status == "success"
    assert result.study_mode == "library"

    factory.assert_called_once_with(["mysql", "ai"])


def test_duplicate_book_selection(grounded_workflow):

    _, factory, _ = grounded_workflow

    assistant_service.answer_question(
        "Explain primary keys.",
        mode="library",
        file_ids=["mysql", "mysql"],
    )

    factory.assert_called_once_with(["mysql"])


def test_partial_evidence(grounded_workflow):

    retriever, _, _ = grounded_workflow

    retriever.missing_queries = ["quantum teleportation"]

    result = assistant_service.answer_question(
        "Explain primary keys and quantum teleportation.",
        mode="library",
        file_ids=["mysql"],
    )

    assert result.status == "partial"


def test_missing_evidence(grounded_workflow):

    _, _, answer = grounded_workflow

    answer.return_value = {
        "answer": "No relevant evidence found.",
        "sources": [],
    }

    result = assistant_service.answer_question(
        "Explain photosynthesis.",
        mode="library",
        file_ids=["mysql"],
    )

    assert result.status == "failed"
    assert not result.can_save_history


def test_no_selected_books():

    result = assistant_service.answer_question(
        "Explain primary keys.",
        mode="library",
        file_ids=[],
    )

    assert result.status == "failed"


def test_invalid_active_book_selection():

    with pytest.raises(ValueError):
        assistant_service.answer_question(
            "Explain primary keys.",
            mode="active_book",
            file_ids=["mysql", "ai"],
        )


def test_invalid_provider():

    with pytest.raises(ValueError):
        assistant_service.answer_question(
            "Explain primary keys.",
            provider="invalid",
        )


def test_invalid_mode():

    with pytest.raises(ValueError):
        assistant_service.answer_question(
            "Explain primary keys.",
            mode="invalid",
        )


def test_empty_question():

    with pytest.raises(ValueError):
        assistant_service.answer_question(" ")

"""Regression tests for defensive response validation."""

from unittest.mock import Mock

import pytest

from agent.agent_response import AgentResponse
from services import assistant_service

from services.response_validation_service import (
    validate_general_response,
    validate_document_response,
)


VALID_SOURCE = {
    "file_id": "mysql",
    "filename": "MySQL Handbook.pdf",
    "page_number": 33,
    "chunk_id": 1,
    "score": 0.8,
}


@pytest.mark.parametrize(
    "result",
    [
        None,
        "",
        [],
        123,
        {},
        {"answer": "Valid answer"},
        {"sources": [VALID_SOURCE]},
        {"answer": None, "sources": [VALID_SOURCE]},
        {"answer": "", "sources": [VALID_SOURCE]},
        {"answer": "   ", "sources": [VALID_SOURCE]},
        {
            "answer": "No answer was generated.",
            "sources": [VALID_SOURCE],
        },
        {"answer": "Valid answer", "sources": None},
        {"answer": "Valid answer", "sources": "invalid"},
        {"answer": "Valid answer", "sources": {}},
        {"answer": "Valid answer", "sources": []},
        {"answer": "Valid answer", "sources": [None]},
        {"answer": "Valid answer", "sources": [{}]},
        {
            "answer": "Valid answer",
            "sources": [VALID_SOURCE],
            "status": "unknown",
        },
        {
            "answer": "Valid answer",
            "sources": [VALID_SOURCE],
            "status": [],
        },
        {
            "answer": "Valid answer",
            "sources": [VALID_SOURCE],
            "status": None,
        },
    ],
)
def test_malformed_document_responses(result):

    response = validate_document_response(
        result,
        "groq",
        "library",
    )

    assert response.status == "failed"
    assert not response.can_save_history


@pytest.mark.parametrize(
    "field, value",
    [
        ("file_id", ""),
        ("file_id", None),
        ("filename", ""),
        ("filename", 123),
        ("page_number", 0),
        ("page_number", -1),
        ("page_number", True),
        ("page_number", "33"),
    ],
)
def test_invalid_citation_metadata(field, value):

    source = dict(VALID_SOURCE)
    source[field] = value

    response = validate_document_response(
        {
            "answer": "Valid answer.",
            "sources": [source],
            "status": "success",
        },
        "groq",
        "library",
    )

    assert response.status == "failed"
    assert not response.can_save_history


@pytest.mark.parametrize(
    "status, missing_queries, expected",
    [
        ("success", [], "success"),
        ("success", ["Missing topic"], "partial"),
        ("partial", [], "partial"),
        ("failed", [], "failed"),
    ],
)
def test_document_status_preservation(
    status,
    missing_queries,
    expected,
):

    response = validate_document_response(
        {
            "answer": "A primary key identifies a row.",
            "sources": [VALID_SOURCE],
            "status": status,
        },
        "groq",
        "library",
        missing_queries,
    )

    assert response.status == expected

    assert response.can_save_history == (
        expected != "failed"
    )


@pytest.mark.parametrize(
    "result",
    [
        None,
        "",
        {},
        [],
        AgentResponse("", "groq", "success"),
        AgentResponse("Answer", "groq", "unknown"),
        AgentResponse("Answer", "ollama", "success"),
        AgentResponse(
            "Answer",
            "groq",
            "success",
            study_mode="library",
        ),
    ],
)
def test_invalid_general_responses(result):

    response = validate_general_response(
        result,
        "groq",
    )

    assert response.status == "failed"
    assert not response.can_save_history


def test_valid_general_response_preserved():

    expected = AgentResponse(
        answer="BFS uses a queue.",
        provider="groq",
        status="success",
    )

    assert validate_general_response(
        expected,
        "groq",
    ) == expected


def test_document_initialization_failure(monkeypatch):

    monkeypatch.setattr(
        assistant_service,
        "LibraryRetriever",
        Mock(
            side_effect=RuntimeError(
                "PRIVATE_DATABASE_INFORMATION"
            )
        ),
    )

    response = assistant_service.answer_question(
        "Explain primary keys.",
        mode="library",
        file_ids=["mysql"],
    )

    assert response.status == "failed"
    assert not response.can_save_history

    assert "PRIVATE_DATABASE_INFORMATION" not in (
        response.answer
    )


def test_document_provider_timeout(monkeypatch):

    retriever = Mock()
    retriever.missing_queries = []

    monkeypatch.setattr(
        assistant_service,
        "LibraryRetriever",
        Mock(return_value=retriever),
    )

    monkeypatch.setattr(
        assistant_service.rag_answer_service,
        "answer_from_document",
        Mock(side_effect=TimeoutError("PRIVATE_DETAILS")),
    )

    response = assistant_service.answer_question(
        "Explain primary keys.",
        provider="ollama",
        mode="library",
        file_ids=["mysql"],
    )

    assert response.status == "failed"
    assert "too long" in response.answer
    assert not response.can_save_history
    assert "PRIVATE_DETAILS" not in response.answer


def test_general_agent_unexpected_failure(monkeypatch):

    monkeypatch.setattr(
        assistant_service.smartstudy_agent,
        "run_agent_with_status",
        Mock(side_effect=RuntimeError("PRIVATE_DETAILS")),
    )

    response = assistant_service.answer_question(
        "Explain BFS."
    )

    assert response.status == "failed"
    assert not response.can_save_history
    assert "PRIVATE_DETAILS" not in response.answer


def test_missing_books_prevents_context_resolution(
    monkeypatch,
):

    resolver = Mock()

    monkeypatch.setattr(
        assistant_service,
        "resolve_contextual_question",
        resolver,
    )

    response = assistant_service.answer_question(
        "Explain it simply.",
        mode="library",
        file_ids=[],
    )

    assert response.status == "failed"

    resolver.assert_not_called()
"""Security regression tests for document-grounded responses."""

from unittest.mock import patch

import pytest

from services.response_validation_service import (
    validate_document_response,
)

from services.assistant_service import answer_question


def make_source(file_id="book-1", page=1):

    return {
        "file_id": file_id,
        "filename": f"{file_id}.pdf",
        "page_number": page,
        "chunk_id": 1,
        "score": 0.9,
    }


def make_result(*sources):

    return {
        "answer": "An academic explanation [S1].",
        "sources": list(sources),
        "status": "success",
    }


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_selected_document_citation_allowed(provider):

    response = validate_document_response(
        result=make_result(make_source()),
        provider=provider,
        mode="active_book",
        allowed_file_ids=["book-1"],
    )

    assert response.status == "success"
    assert response.can_save_history
    assert len(response.sources) == 1


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_unselected_document_citation_rejected(provider):

    response = validate_document_response(
        result=make_result(make_source("private-book")),
        provider=provider,
        mode="active_book",
        allowed_file_ids=["book-1"],
    )

    assert response.status == "failed"
    assert not response.can_save_history
    assert not response.sources
    assert "private-book" not in response.answer


def test_mixed_authorized_and_unauthorized_sources_rejected():

    response = validate_document_response(
        result=make_result(
            make_source("book-1"),
            make_source("private-book"),
        ),
        provider="groq",
        mode="library",
        allowed_file_ids=["book-1", "book-2"],
    )

    assert response.status == "failed"
    assert not response.sources
    assert not response.can_save_history


def test_multiple_selected_documents_allowed():

    response = validate_document_response(
        result=make_result(
            make_source("book-1"),
            make_source("book-2"),
        ),
        provider="groq",
        mode="library",
        allowed_file_ids=["book-1", "book-2"],
    )

    assert response.status == "success"
    assert len(response.sources) == 2


def test_empty_authorization_scope_rejected():

    response = validate_document_response(
        result=make_result(make_source()),
        provider="groq",
        mode="library",
        allowed_file_ids=[],
    )

    assert response.status == "failed"
    assert not response.can_save_history


@pytest.mark.parametrize("page", [0, -1, True, "1", None])
def test_invalid_page_metadata_rejected(page):

    response = validate_document_response(
        result=make_result(make_source(page=page)),
        provider="groq",
        mode="active_book",
        allowed_file_ids=["book-1"],
    )

    assert response.status == "failed"
    assert not response.sources


@pytest.mark.parametrize("provider", ["groq", "ollama"])
@patch("services.assistant_service.LibraryRetriever")
@patch(
    "services.assistant_service."
    "rag_answer_service.answer_from_document"
)
def test_assistant_enforces_document_scope(
    mock_answer,
    mock_retriever,
    provider,
):

    mock_retriever.return_value.missing_queries = []

    mock_answer.return_value = make_result(
        make_source("unauthorized-book")
    )

    response = answer_question(
        question="Explain breadth-first search.",
        provider=provider,
        mode="active_book",
        file_ids=["book-1"],
    )

    assert response.status == "failed"
    assert not response.can_save_history
    assert not response.sources

    mock_retriever.assert_called_once_with(["book-1"])


@patch("services.assistant_service.LibraryRetriever")
@patch(
    "services.assistant_service."
    "rag_answer_service.answer_from_document"
)
def test_assistant_preserves_authorized_document_answer(
    mock_answer,
    mock_retriever,
):

    mock_retriever.return_value.missing_queries = []

    mock_answer.return_value = make_result(
        make_source("book-1")
    )

    response = answer_question(
        question="Explain breadth-first search.",
        provider="groq",
        mode="active_book",
        file_ids=["book-1"],
    )

    assert response.status == "success"
    assert response.can_save_history
    assert response.sources[0]["file_id"] == "book-1"
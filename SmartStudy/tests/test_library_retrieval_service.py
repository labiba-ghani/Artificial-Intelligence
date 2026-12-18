"""Regression tests for persistent multi-book retrieval."""

import pytest

from services import document_storage_service
from services.library_retrieval_service import LibraryRetriever


@pytest.fixture
def retriever(monkeypatch):

    documents = {
        "mysql": {
            "filename": "MySQL Handbook.pdf",
            "chunks": [
                {
                    "chunk_id": 1,
                    "page_number": 33,
                    "text": (
                        "A primary key uniquely identifies "
                        "each row in a database table."
                    ),
                },
            ],
        },
        "ai": {
            "filename": "Artificial Intelligence.pdf",
            "chunks": [
                {
                    "chunk_id": 1,
                    "page_number": 222,
                    "text": (
                        "A constraint satisfaction problem "
                        "contains variables, domains and constraints."
                    ),
                },
            ],
        },
    }

    monkeypatch.setattr(
        document_storage_service,
        "load_document_for_retrieval",
        lambda file_id: documents[file_id],
    )

    return LibraryRetriever(["mysql", "ai"])


def test_primary_key_retrieval(retriever):

    results = retriever.search("What is a primary key?")

    assert results
    assert results[0]["file_id"] == "mysql"


def test_csp_retrieval(retriever):

    results = retriever.search(
        "Explain constraint satisfaction problems."
    )

    assert results
    assert results[0]["file_id"] == "ai"


def test_multiple_books(retriever):

    results = retriever.search(
        "Explain primary keys and constraint satisfaction problems."
    )

    assert {item["file_id"] for item in results} == {
        "mysql", "ai"
    }

    assert retriever.missing_queries == []


def test_partial_evidence(retriever):

    results = retriever.search(
        "Explain primary keys and quantum teleportation."
    )

    assert results
    assert "quantum teleportation" in retriever.missing_queries


def test_no_evidence(retriever):

    assert retriever.search("Explain photosynthesis.") == []
    assert retriever.missing_queries == ["photosynthesis"]


def test_empty_question(retriever):
    assert retriever.search("") == []


def test_result_limit(retriever):

    results = retriever.search(
        "Explain primary keys and constraint satisfaction problems.",
        top_k=1,
    )

    assert len(results) <= 1


def test_source_metadata(retriever):

    result = retriever.search("primary key")[0]

    assert result["filename"] == "MySQL Handbook.pdf"
    assert result["page_number"] == 33
    assert result["chunk_id"] == 1


def test_missing_queries_reset(retriever):

    retriever.search("photosynthesis")
    retriever.search("primary key")

    assert retriever.missing_queries == []


def test_empty_library():

    retriever = LibraryRetriever([])

    assert retriever.search("primary key") == []


def test_contents_ranking_penalty():

    contents = {
        "score": 0.5,
        "text": "Contents\n6.1 Constraint satisfaction problems",
    }

    passage = {
        "score": 0.4,
        "text": "A constraint satisfaction problem contains variables.",
    }

    assert (
        LibraryRetriever._ranking_score(passage)
        > LibraryRetriever._ranking_score(contents)
    )

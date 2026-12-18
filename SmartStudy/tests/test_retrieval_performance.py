"""Regression tests for efficient document retrieval."""

from unittest.mock import patch

import pytest

from services import document_storage_service
from services.library_retrieval_service import LibraryRetriever
from services.rag_service import DocumentRetriever


def make_document(file_id="book-1"):

    return {
        "file_id": file_id,
        "filename": f"{file_id}.pdf",
        "has_text": True,
        "chunks": [
            {
                "chunk_id": 1,
                "page_number": 1,
                "text": (
                    "Breadth-first search explores nodes "
                    "level by level using a FIFO queue."
                ),
            },
            {
                "chunk_id": 2,
                "page_number": 2,
                "text": (
                    "Depth-first search explores branches "
                    "using a stack or recursion."
                ),
            },
        ],
    }


@patch(
    "services.document_storage_service."
    "document_repository.get_document_chunks"
)
def test_lightweight_loader(mock_chunks):

    document = make_document()
    mock_chunks.return_value = document

    with patch(
        "services.document_storage_service."
        "rag_service.DocumentRetriever"
    ) as mock_index:

        result = (
            document_storage_service
            .load_document_for_retrieval("book-1")
        )

    assert result == document
    mock_index.assert_not_called()
    mock_chunks.assert_called_once_with("book-1")


@patch(
    "services.document_storage_service."
    "document_repository.get_document_chunks"
)
def test_missing_document_rejected(mock_chunks):

    mock_chunks.return_value = None

    with pytest.raises(ValueError, match="Document not found"):

        document_storage_service.load_document_for_retrieval(
            "missing"
        )


@patch(
    "services.document_storage_service."
    "load_document_for_retrieval"
)
def test_library_builds_only_one_index(mock_load):

    mock_load.side_effect = make_document

    with patch(
        "services.library_retrieval_service.DocumentRetriever",
        wraps=DocumentRetriever,
    ) as mock_index:

        retriever = LibraryRetriever(
            ["book-1", "book-2"]
        )

    assert mock_index.call_count == 1
    assert mock_load.call_count == 2
    assert len(retriever.sources) == 4


@patch(
    "services.document_storage_service."
    "load_document_for_retrieval"
)
def test_duplicate_document_ids_loaded_once(mock_load):

    mock_load.side_effect = make_document

    retriever = LibraryRetriever(
        ["book-1", "book-1"]
    )

    mock_load.assert_called_once_with("book-1")
    assert len(retriever.sources) == 2


@patch(
    "services.document_storage_service."
    "load_document_for_retrieval"
)
def test_optimized_retrieval_preserves_citations(mock_load):

    mock_load.side_effect = make_document

    retriever = LibraryRetriever(["book-1"])

    results = retriever.search(
        "Breadth-first search FIFO queue",
        top_k=1,
    )

    assert len(results) == 1
    assert results[0]["file_id"] == "book-1"
    assert results[0]["filename"] == "book-1.pdf"
    assert results[0]["page_number"] == 1
    assert results[0]["chunk_id"] == 1


def test_low_similarity_chunks_excluded():

    retriever = DocumentRetriever(
        make_document()["chunks"]
    )

    results = retriever.search(
        "quantum mechanics",
        top_k=3,
    )

    assert results == []


def test_exact_astar_notation_preserved():

    retriever = DocumentRetriever([
        {
            "chunk_id": 1,
            "page_number": 1,
            "text": (
                "A* search uses path costs and heuristic "
                "estimates to select promising nodes."
            ),
        },
    ])

    results = retriever.search(
        "A*",
        min_score=1.0,
    )

    assert len(results) == 1
    assert results[0]["chunk_id"] == 1
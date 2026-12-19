"""Deterministic regression tests for document retrieval."""

import pytest

from services.rag_service import DocumentRetriever


SAMPLE_CHUNKS = [
    {
        "chunk_id": 1,
        "page_number": 2,
        "text": (
            "A primary key uniquely identifies "
            "each record in a database table."
        ),
    },
    {
        "chunk_id": 2,
        "page_number": 5,
        "text": (
            "A foreign key establishes a relationship "
            "between two database tables."
        ),
    },
    {
        "chunk_id": 3,
        "page_number": 8,
        "text": (
            "Database normalization reduces "
            "data redundancy."
        ),
    },
]


@pytest.fixture
def retriever():
    return DocumentRetriever(SAMPLE_CHUNKS)


@pytest.mark.parametrize(
    "question, expected_chunk, expected_page",
    [
        ("What is a primary key?", 1, 2),
        ("What is a foreign key?", 2, 5),
        ("What is database normalization?", 3, 8),
    ],
)
def test_retrieve_relevant_document_chunk(
    retriever,
    question,
    expected_chunk,
    expected_page,
):
    results = retriever.search(
        question=question,
        top_k=2,
        min_score=0.15,
    )

    assert results
    assert results[0]["chunk_id"] == expected_chunk
    assert results[0]["page_number"] == expected_page
    assert results[0]["score"] > 0


def test_retrieval_respects_result_limit(retriever):
    results = retriever.search(
        question="database",
        top_k=1,
        min_score=0.15,
    )

    assert len(results) == 1


def test_unrelated_question_returns_no_results(retriever):
    results = retriever.search(
        question="What is the capital of France?",
        top_k=3,
        min_score=0.15,
    )

    assert results == []


def test_retrieval_preserves_source_metadata(retriever):
    results = retriever.search(
        question="primary key",
        top_k=1,
        min_score=0.15,
    )

    assert results

    result = results[0]

    assert result["chunk_id"] == 1
    assert result["page_number"] == 2
    assert result["text"] == SAMPLE_CHUNKS[0]["text"]
    assert 0 < result["score"] <= 1.0
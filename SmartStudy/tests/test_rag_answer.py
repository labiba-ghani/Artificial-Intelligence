"""Opt-in live document-answering integration tests."""

import os

import pytest

from services.rag_service import DocumentRetriever
from services.rag_answer_service import answer_from_document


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


@pytest.mark.skipif(
    os.getenv("SMARTSTUDY_RUN_LIVE_TESTS") != "1",
    reason="Live RAG test; enable SMARTSTUDY_RUN_LIVE_TESTS=1",
)
@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_live_document_answer(provider):

    retriever = DocumentRetriever(SAMPLE_CHUNKS)

    result = answer_from_document(
        question="What is a primary key?",
        retriever=retriever,
        provider=provider,
    )

    print(f"\n========== {provider.upper()} ==========")
    print(result["answer"])
    print(result["sources"])

    assert isinstance(result, dict)

    assert result["status"] == "success"

    assert result["answer"].strip()

    assert result["sources"]

    assert any(
        source["page_number"] == 2
        for source in result["sources"]
    )

    assert "primary key" in result["answer"].lower()


if __name__ == "__main__":

    for provider in ["groq", "ollama"]:
        test_live_document_answer(provider)
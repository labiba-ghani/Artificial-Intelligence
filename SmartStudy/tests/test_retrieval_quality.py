"""Evidence coverage and academic retrieval regression tests."""

import pytest

from services import document_storage_service
from services.library_retrieval_service import LibraryRetriever


@pytest.fixture
def retriever(monkeypatch):

    documents = {
        "search": {
            "filename": "Search Algorithms.pdf",
            "chunks": [
                {
                    "chunk_id": 1,
                    "page_number": 10,
                    "text": (
                        "Breadth first search explores graph "
                        "vertices level by level using a queue."
                    ),
                },
                {
                    "chunk_id": 2,
                    "page_number": 20,
                    "text": (
                        "Depth first search explores a branch "
                        "before backtracking using a stack."
                    ),
                },
            ],
        },
        "constraints": {
            "filename": "Constraint Problems.pdf",
            "chunks": [
                {
                    "chunk_id": 1,
                    "page_number": 30,
                    "text": (
                        "A constraint satisfaction problem "
                        "consists of variables, domains "
                        "and constraints."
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

    return LibraryRetriever(["search", "constraints"])


@pytest.mark.parametrize(
    "question, expected_page",
    [
        ("Explain BFS.", 10),
        ("Explain DFS.", 20),
        ("Explain CSP.", 30),
    ],
)
def test_abbreviation_retrieval(
    retriever,
    question,
    expected_page,
):
    results = retriever.search(question)

    assert results
    assert results[0]["page_number"] == expected_page


def test_comparison_retrieves_both_topics(retriever):

    results = retriever.search(
        "Compare BFS and DFS."
    )

    pages = {item["page_number"] for item in results}

    assert {10, 20}.issubset(pages)
    assert retriever.missing_queries == []


def test_comparison_budget_limitation(retriever):

    results = retriever.search(
        "Compare BFS and DFS.",
        top_k=1,
    )

    assert len(results) == 1
    assert len(retriever.missing_queries) == 1


def test_multi_book_abbreviations(retriever):

    results = retriever.search(
        "Explain BFS and CSP."
    )

    assert {item["file_id"] for item in results} == {
        "search",
        "constraints",
    }


def test_unsupported_comparison_topic(retriever):

    results = retriever.search(
        "Compare BFS and photosynthesis."
    )

    assert results
    assert "photosynthesis" in retriever.missing_queries


def test_irrelevant_query_rejected(retriever):
    assert retriever.search("Explain quantum teleportation.") == []


def test_source_identity_preserved(retriever):

    result = retriever.search("Explain CSP.")[0]

    assert result["file_id"] == "constraints"
    assert result["filename"] == "Constraint Problems.pdf"
    assert result["page_number"] == 30
    assert result["chunk_id"] == 1


def test_no_duplicate_sources(retriever):

    results = retriever.search("Explain BFS.")

    identities = [
        (item["file_id"], item["chunk_id"])
        for item in results
    ]

    assert len(identities) == len(set(identities))

def test_retrieved_topic_coverage(retriever):

    results = retriever.search(
        "Compare BFS and DFS."
    )

    covered = {
        query
        for item in results
        for query in item["covered_queries"]
    }

    assert covered == {"BFS", "DFS"}


def test_ranking_metadata(retriever):

    results = retriever.search("Explain BFS.")

    assert results

    for item in results:

        assert 0 <= item["keyword_coverage"] <= 1

        expected = (
            0.75 * item["score"]
            + 0.25 * item["keyword_coverage"]
        )

        assert item["ranking_score"] == pytest.approx(
            expected
        )


def test_cached_document_keywords(retriever):

    document_retriever = retriever.retriever

    assert len(document_retriever.chunk_keywords) == len(
        document_retriever.chunks
    )

from services.rag_service import (
    DocumentRetriever,
    normalize_academic_notation,
)


@pytest.mark.parametrize(
    "text",
    [
        "A* Search",
        "A Star Search",
        "A-Star Search",
        "a* search",
    ],
)
def test_academic_notation_preserved(text):

    assert "astar" in (
        normalize_academic_notation(text).split()
    )


def test_astar_retrieval_precision():

    chunks = [
        {
            "chunk_id": 1,
            "page_number": 10,
            "text": (
                "Breadth-first search uses a queue."
            ),
        },
        {
            "chunk_id": 2,
            "page_number": 20,
            "text": (
                "Depth-first search uses a stack."
            ),
        },
        {
            "chunk_id": 3,
            "page_number": 30,
            "text": (
                "A* Search evaluates nodes using "
                "f(n) = g(n) + h(n)."
            ),
        },
    ]

    retriever = DocumentRetriever(chunks)

    results = retriever.search(
        "A* Search",
        top_k=3,
    )

    assert results

    assert {
        item["page_number"]
        for item in results
    } == {30}
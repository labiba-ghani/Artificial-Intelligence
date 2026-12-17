"""Provider-independent grounded RAG workflow tests."""

from unittest.mock import Mock

import pytest

from services import rag_answer_service


@pytest.fixture
def retriever():

    instance = Mock()

    instance.missing_queries = []

    instance.search.return_value = [
        {
            "chunk_id": 1,
            "page_number": 10,
            "text": "BFS uses a queue.",
            "score": 0.8,
        },
        {
            "chunk_id": 2,
            "page_number": 20,
            "text": "DFS uses a stack.",
            "score": 0.7,
        },
    ]

    return instance


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_grounded_answer(monkeypatch, retriever, provider):

    generate = Mock(
        return_value="BFS uses a queue. [S1]"
    )

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain BFS.",
        retriever,
        provider,
    )

    assert result["status"] == "success"
    assert len(result["sources"]) == 1
    assert result["sources"][0]["source_id"] == "S1"

    generate.assert_called_once()

    assert generate.call_args.kwargs["provider"] == provider


def test_no_evidence_skips_provider(monkeypatch, retriever):

    retriever.search.return_value = []

    generate = Mock()

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain photosynthesis.",
        retriever,
    )

    assert result["status"] == "failed"
    assert result["sources"] == []

    generate.assert_not_called()


def test_invalid_citation_recovery(monkeypatch, retriever):

    generate = Mock(
        side_effect=[
            "BFS uses a queue. [S9]",
            "BFS uses a queue. [S1]",
        ]
    )

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain BFS.",
        retriever,
    )

    assert result["status"] == "success"
    assert generate.call_count == 2


@pytest.mark.parametrize(
    "answer",
    [
        "BFS uses a queue.",
        "BFS uses a queue. [S9]",
        "",
    ],
)
def test_persistent_validation_failure(
    monkeypatch,
    retriever,
    answer,
):

    generate = Mock(return_value=answer)

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain BFS.",
        retriever,
    )

    assert result["status"] == "failed"
    assert result["sources"] == []
    assert generate.call_count == 2


def test_insufficient_evidence(monkeypatch, retriever):

    generate = Mock(
        return_value="INSUFFICIENT_EVIDENCE"
    )

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain photosynthesis.",
        retriever,
    )

    assert result["status"] == "failed"
    assert result["sources"] == []

    generate.assert_called_once()


def test_partial_evidence(monkeypatch, retriever):

    retriever.missing_queries = ["photosynthesis"]

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        Mock(return_value="BFS uses a queue. [S1]"),
    )

    result = rag_answer_service.answer_from_document(
        "Explain BFS and photosynthesis.",
        retriever,
    )

    assert result["status"] == "partial"
    assert "photosynthesis" in result["answer"]
    assert len(result["sources"]) == 1


def test_provider_failure(monkeypatch, retriever):

    generate = Mock(
        side_effect=TimeoutError("Internal provider error")
    )

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        generate,
    )

    result = rag_answer_service.answer_from_document(
        "Explain BFS.",
        retriever,
    )

    assert result["status"] == "failed"
    assert result["sources"] == []
    assert "Internal provider error" not in result["answer"]


def test_invalid_provider(retriever):

    with pytest.raises(ValueError):
        rag_answer_service.answer_from_document(
            "Explain BFS.",
            retriever,
            provider="invalid",
        )

    retriever.search.assert_not_called()


def test_empty_question(retriever):

    with pytest.raises(ValueError):
        rag_answer_service.answer_from_document(
            " ",
            retriever,
        )

    retriever.search.assert_not_called()

def test_uncited_topic_marks_answer_partial(
    monkeypatch,
    retriever,
):

    retriever.search.return_value[0][
        "covered_queries"
    ] = ["BFS"]

    retriever.search.return_value[1][
        "covered_queries"
    ] = ["DFS"]

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        Mock(return_value="BFS uses a queue. [S1]"),
    )

    result = rag_answer_service.answer_from_document(
        "Compare BFS and DFS.",
        retriever,
    )

    assert result["status"] == "partial"
    assert "DFS" in result["answer"]
    assert "Citation coverage limitations" in result["answer"]


def test_complete_comparison_citations(
    monkeypatch,
    retriever,
):

    retriever.search.return_value[0][
        "covered_queries"
    ] = ["BFS"]

    retriever.search.return_value[1][
        "covered_queries"
    ] = ["DFS"]

    monkeypatch.setattr(
        rag_answer_service,
        "_generate_response",
        Mock(
            return_value=(
                "BFS uses a queue. [S1] "
                "DFS uses a stack. [S2]"
            )
        ),
    )

    result = rag_answer_service.answer_from_document(
        "Compare BFS and DFS.",
        retriever,
    )

    assert result["status"] == "success"
    assert len(result["sources"]) == 2
"""Tests for citation validation and source provenance."""

import pytest

from services.grounding_service import (
    build_source_context,
    validate_grounded_answer,
    build_cited_sources,
)


@pytest.fixture
def sources():

    return [
        {
            "file_id": "ai",
            "filename": "AI.pdf",
            "page_number": 10,
            "chunk_id": 1,
            "score": 0.8,
            "text": "BFS uses a queue.",
        },
        {
            "file_id": "ai",
            "filename": "AI.pdf",
            "page_number": 20,
            "chunk_id": 2,
            "score": 0.7,
            "text": "DFS uses a stack.",
        },
    ]


@pytest.mark.parametrize(
    "answer, expected_ids",
    [
        ("BFS uses a queue. [S1]", (1,)),
        ("DFS uses a stack. [S2]", (2,)),
        ("BFS [S1] and DFS [S2].", (1, 2)),
        ("DFS [S2] and BFS [S1].", (2, 1)),
        ("BFS [S1] uses a queue. [S1]", (1,)),
    ],
)
def test_valid_citations(answer, expected_ids):

    result = validate_grounded_answer(answer, 2)

    assert result.valid
    assert result.cited_ids == expected_ids


@pytest.mark.parametrize(
    "answer",
    [
        "",
        " ",
        None,
        "BFS uses a queue.",
        "BFS uses a queue. [S3]",
        "BFS uses a queue. [S0]",
        "BFS uses a queue. [S01]",
        "BFS uses a queue. [s1]",
        "BFS uses a queue. [Source 1]",
        "BFS uses a queue. [S1, S2]",
        "BFS uses a queue. [S1] [S99]",
        "[S1]",
        "BFS [S999999999999999999999999999]",
    ],
)
def test_invalid_citations(answer):

    result = validate_grounded_answer(answer, 2)

    assert not result.valid
    assert result.reason


def test_no_retrieved_evidence():

    result = validate_grounded_answer(
        "BFS uses a queue. [S1]",
        0,
    )

    assert not result.valid


def test_source_context(sources):

    context = build_source_context(sources)

    assert "[S1]" in context
    assert "[S2]" in context
    assert "Page: 10" in context
    assert "Page: 20" in context
    assert "BFS uses a queue." in context


def test_only_cited_sources_returned(sources):

    result = build_cited_sources(sources, (2,))

    assert len(result) == 1
    assert result[0]["source_id"] == "S2"
    assert result[0]["page_number"] == 20


def test_source_identity_preserved(sources):

    result = build_cited_sources(sources, (1,))

    assert result[0]["file_id"] == "ai"
    assert result[0]["filename"] == "AI.pdf"
    assert result[0]["chunk_id"] == 1


def test_duplicate_sources_removed(sources):

    result = build_cited_sources(sources, (1, 1, 2))

    assert len(result) == 2


def test_unknown_source_rejected(sources):

    with pytest.raises(ValueError):
        build_cited_sources(sources, (3,))

from services.grounding_service import find_uncited_queries


def test_complete_citation_coverage():

    results = [
        {"covered_queries": ["BFS"]},
        {"covered_queries": ["DFS"]},
    ]

    assert find_uncited_queries(
        results, (1, 2)
    ) == []


def test_incomplete_citation_coverage():

    results = [
        {"covered_queries": ["BFS"]},
        {"covered_queries": ["DFS"]},
    ]

    assert find_uncited_queries(
        results, (1,)
    ) == ["DFS"]


def test_shared_passage_coverage():

    results = [
        {"covered_queries": ["BFS", "DFS"]},
        {"covered_queries": ["DFS"]},
    ]

    assert find_uncited_queries(
        results, (1,)
    ) == []


def test_legacy_source_compatibility():

    assert find_uncited_queries(
        [{"text": "BFS uses a queue."}],
        (1,),
    ) == []


def test_invalid_coverage_identifier():

    with pytest.raises(ValueError):
        find_uncited_queries(
            [{"covered_queries": ["BFS"]}],
            (2,),
        )
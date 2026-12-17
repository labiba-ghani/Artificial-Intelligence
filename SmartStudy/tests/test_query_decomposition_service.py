"""Regression tests for academic query decomposition."""

import pytest

from services.query_decomposition_service import (
    normalize_query,
    decompose_query,
    build_query_variants,
)


def test_single_topic():
    assert decompose_query(
        "Explain constraint satisfaction problems."
    ) == ["constraint satisfaction problems"]


def test_multiple_topics():
    assert decompose_query(
        "Explain primary keys and constraint satisfaction problems."
    ) == [
        "primary keys",
        "constraint satisfaction problems",
    ]


def test_remove_conversational_instruction():
    assert normalize_query(
        "Explain primary keys using my selected books."
    ) == "primary keys"


def test_multi_book_question():
    question = (
        "Explain primary keys in MySQL and constraint "
        "satisfaction problems in artificial intelligence. "
        "Explain both concepts separately using my selected books."
    )

    assert decompose_query(question) == [
        "primary keys in MySQL",
        "constraint satisfaction problems in artificial intelligence",
    ]


def test_comparison_is_preserved():
    assert len(
        decompose_query("Compare BFS and DFS.")
    ) == 1


def test_plural_normalization():
    assert "primary key" in build_query_variants(
        "primary keys"
    )


def test_subject_qualifier_normalization():
    assert "constraint satisfaction problem" in (
        build_query_variants(
            "constraint satisfaction problems in artificial intelligence"
        )
    )


def test_empty_question():
    assert decompose_query(" ") == []


def test_empty_variants():
    assert build_query_variants("") == []


def test_invalid_question():
    with pytest.raises(ValueError):
        decompose_query(None)


def test_query_limit():
    assert len(
        decompose_query("A and B and C and D and E")
    ) == 1

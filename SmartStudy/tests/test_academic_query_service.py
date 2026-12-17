"""Tests for academic terminology and comparison understanding."""

import pytest

from services.academic_query_service import (
    expand_academic_query,
    extract_comparison_topics,
)


@pytest.mark.parametrize(
    "query, expected",
    [
        ("BFS", "Breadth First Search"),
        ("DFS", "Depth First Search"),
        ("CSP", "Constraint Satisfaction Problem"),
        ("A* Search", "A Star Search"),
        ("DBMS", "Database Management System"),
        ("SVM", "Support Vector Machine"),
        ("Machine Learning", "ML"),
        ("Constraint Satisfaction Problems", "CSP"),
        ("Explain BFS", "Explain Breadth First Search"),
    ],
)
def test_academic_expansion(query, expected):
    assert expected in expand_academic_query(query)


def test_original_query_preserved():
    assert expand_academic_query("Explain BFS")[0] == "Explain BFS"


def test_unknown_topic_preserved():
    assert expand_academic_query("photosynthesis") == [
        "photosynthesis"
    ]


def test_word_boundary():
    assert expand_academic_query("chair") == ["chair"]


def test_empty_query():
    assert expand_academic_query(" ") == []


def test_invalid_query():
    with pytest.raises(ValueError):
        expand_academic_query(None)


def test_no_duplicate_variants():
    variants = expand_academic_query("BFS")

    assert len(variants) == len({
        item.casefold() for item in variants
    })


def test_bounded_expansion():
    variants = expand_academic_query(
        "AI ML NLP BFS DFS CSP DBMS SQL SVM CNN RNN"
    )

    assert len(variants) <= 16


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Compare BFS and DFS.", ["BFS", "DFS"]),
        ("Compare BFS with DFS.", ["BFS", "DFS"]),
        (
            "What is the difference between BFS and DFS?",
            ["BFS", "DFS"],
        ),
        ("BFS vs DFS", ["BFS", "DFS"]),
        ("BFS versus DFS", ["BFS", "DFS"]),
        ("Explain BFS.", []),
        ("", []),
    ],
)
def test_comparison_topics(question, expected):
    assert extract_comparison_topics(question) == expected
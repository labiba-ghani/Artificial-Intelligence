"""Regression tests for numerical context preservation."""

from unittest.mock import patch

import pytest

from services.conversation_context_service import (
    ConversationTurn,
)

from services.contextual_question_service import (
    resolve_contextual_question,
)

from services.numerical_context_service import (
    extract_numerical_assignments,
    is_simplification_request,
    resolve_numerical_followup,
)


ORIGINAL_QUESTION = (
    "In A* Search, node A has g=4 and h=6. "
    "Node B has g=7 and h=2. "
    "Which node has the lower f value?"
)

CONTEXT = (
    ConversationTurn(
        question=ORIGINAL_QUESTION,
        answer="Node A has f=10 and node B has f=9.",
    ),
)


@pytest.mark.parametrize(
    "text, expected",
    [
        ("g=4", (("g", "4"),)),
        ("x = -5", (("x", "-5"),)),
        ("a = 2.5", (("a", "2.5"),)),
        ("g(A)=4", (("g(A)", "4"),)),
        ("Explain BFS.", ()),
        ("x=2+3", ()),
        ("x=2/3", ()),
        (None, ()),
    ],
)
def test_extract_numerical_assignments(text, expected):

    assert extract_numerical_assignments(text) == expected


@pytest.mark.parametrize(
    "question",
    [
        "Explain it more simply.",
        "Explain it simply.",
        "Make it simpler.",
        "Simplify this.",
        "Simpler.",
        "Please explain it more simply.",
    ],
)
def test_simplification_recognition(question):

    assert is_simplification_request(question)


@pytest.mark.parametrize(
    "question",
    [
        "Give me another example.",
        "Compare it with DFS.",
        "What is a primary key?",
        "Explain A* Search.",
    ],
)
def test_unrelated_requests_not_simplification(question):

    assert not is_simplification_request(question)


def test_original_astar_problem_preserved():

    resolved = resolve_numerical_followup(
        "Explain it more simply.",
        CONTEXT,
    )

    assert ORIGINAL_QUESTION in resolved

    assert extract_numerical_assignments(resolved) == (
        ("g", "4"),
        ("h", "6"),
        ("g", "7"),
        ("h", "2"),
    )

    assert "Do not substitute different values" in resolved


@patch("services.contextual_question_service.ask_ai")
def test_numerical_resolution_bypasses_provider(mock_ai):

    result = resolve_contextual_question(
        "Explain it more simply.",
        context=CONTEXT,
        provider="ollama",
    )

    assert ORIGINAL_QUESTION in result

    mock_ai.assert_not_called()


def test_missing_context():

    assert resolve_numerical_followup(
        "Explain it more simply.",
        (),
    ) is None


def test_non_numerical_context():

    context = (
        ConversationTurn(
            question="Explain BFS.",
            answer="BFS explores nodes level by level.",
        ),
    )

    assert resolve_numerical_followup(
        "Explain it more simply.",
        context,
    ) is None


def test_new_example_not_replaced():

    assert resolve_numerical_followup(
        "Give me another example.",
        CONTEXT,
    ) is None


def test_personalized_request_not_rewritten():

    context = (
        ConversationTurn(
            question="Calculate my accuracy when correct=19.",
            answer="More information is required.",
        ),
    )

    assert resolve_numerical_followup(
        "Explain it more simply.",
        context,
    ) is None


def test_latest_topic_takes_priority():

    context = CONTEXT + (
        ConversationTurn(
            question="Explain primary keys.",
            answer="A primary key uniquely identifies a row.",
        ),
    )

    assert resolve_numerical_followup(
        "Explain it more simply.",
        context,
    ) is None

@pytest.mark.parametrize(
    "text, expected",
    [
        ("h=6.", (("h", "6"),)),
        ("h=2.", (("h", "2"),)),
        ("x=2.5.", (("x", "2.5"),)),
        ("x=-5.", (("x", "-5"),)),
        ("x=2.5+3", ()),
        ("x=2.5/3", ()),
        ("x=2.5.6", ()),
        ("g=4 and h=6.", (
            ("g", "4"),
            ("h", "6"),
        )),
    ],
)
def test_numerical_punctuation_handling(text, expected):

    assert extract_numerical_assignments(text) == expected
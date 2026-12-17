"""Regression tests for contextual conversation memory."""

import pytest

from agent.agent_response import AgentResponse

from services.conversation_context_service import (
    MAX_CONTEXT_TURNS,
    MAX_CONTEXT_CHARACTERS,
    MAX_QUESTION_CHARACTERS,
    MAX_ANSWER_CHARACTERS,
    ConversationTurn,
    normalize_scope,
    collect_recent_context,
    is_contextual_followup,
    build_conversation_messages,
)


def make_entry(
    question="Explain BFS.",
    answer="BFS explores nodes level by level.",
    status="success",
    mode="general",
    file_ids=None,
    error=None,
):

    return {
        "question": question,
        "response": AgentResponse(
            answer=answer,
            provider="groq",
            status=status,
            study_mode=mode,
        ),
        "mode": mode,
        "file_ids": file_ids or [],
        "error": error,
    }


def test_empty_conversation():

    assert collect_recent_context([]) == ()


def test_successful_turn_is_collected():

    context = collect_recent_context([
        make_entry()
    ])

    assert len(context) == 1
    assert context[0].question == "Explain BFS."
    assert "level by level" in context[0].answer


def test_chronological_order_preserved():

    context = collect_recent_context([
        make_entry(question="First question"),
        make_entry(question="Second question"),
        make_entry(question="Third question"),
    ])

    assert [turn.question for turn in context] == [
        "First question",
        "Second question",
        "Third question",
    ]


def test_context_turn_limit():

    conversation = [
        make_entry(question=f"Question {index}")
        for index in range(20)
    ]

    context = collect_recent_context(conversation)

    assert len(context) == MAX_CONTEXT_TURNS
    assert context[-1].question == "Question 19"


@pytest.mark.parametrize(
    "status",
    ["failed", "partial"],
)
def test_unreliable_responses_excluded(status):

    context = collect_recent_context([
        make_entry(status=status)
    ])

    assert context == ()


def test_error_entries_excluded():

    context = collect_recent_context([
        make_entry(error="Provider unavailable")
    ])

    assert context == ()


def test_missing_response_excluded():

    context = collect_recent_context([
        {
            "question": "Explain BFS.",
            "response": None,
        }
    ])

    assert context == ()


def test_empty_answer_excluded():

    assert collect_recent_context([
        make_entry(answer="   ")
    ]) == ()


def test_question_and_answer_limits():

    context = collect_recent_context([
        make_entry(
            question="Q" * 5000,
            answer="A" * 5000,
        )
    ])

    assert len(context[0].question) == (
        MAX_QUESTION_CHARACTERS
    )

    assert len(context[0].answer) == (
        MAX_ANSWER_CHARACTERS
    )


def test_total_context_budget():

    conversation = [
        make_entry(
            question="Q" * 5000,
            answer="A" * 5000,
        )
        for _ in range(20)
    ]

    context = collect_recent_context(conversation)

    total = sum(
        len(turn.question) + len(turn.answer)
        for turn in context
    )

    assert total <= MAX_CONTEXT_CHARACTERS


def test_general_mode_ignores_document_ids():

    assert normalize_scope(
        "general",
        ["book-a"],
    ) == ("general", ())


def test_document_scope_order_independent():

    assert normalize_scope(
        "library",
        ["book-a", "book-b"],
    ) == normalize_scope(
        "library",
        ["book-b", "book-a", "book-a"],
    )


def test_general_and_document_context_isolated():

    conversation = [
        make_entry(
            mode="active_book",
            file_ids=["book-a"],
        )
    ]

    assert collect_recent_context(
        conversation,
        mode="general",
    ) == ()


def test_different_books_are_isolated():

    conversation = [
        make_entry(
            mode="active_book",
            file_ids=["book-a"],
        )
    ]

    assert collect_recent_context(
        conversation,
        mode="active_book",
        file_ids=["book-b"],
    ) == ()


def test_same_book_context_preserved():

    conversation = [
        make_entry(
            mode="active_book",
            file_ids=["book-a"],
        )
    ]

    context = collect_recent_context(
        conversation,
        mode="active_book",
        file_ids=["book-a"],
    )

    assert len(context) == 1


def test_old_scope_not_reintroduced():

    conversation = [
        make_entry(question="Explain BFS."),
        make_entry(
            question="Explain primary keys.",
            mode="active_book",
            file_ids=["book-a"],
        ),
        make_entry(question="Explain CSP."),
    ]

    context = collect_recent_context(
        conversation,
        mode="general",
    )

    assert len(context) == 1
    assert context[0].question == "Explain CSP."


def test_response_mode_mismatch_excluded():

    entry = make_entry()

    entry["response"] = AgentResponse(
        answer="Document answer.",
        provider="groq",
        status="success",
        study_mode="active_book",
    )

    assert collect_recent_context([entry]) == ()


@pytest.mark.parametrize(
    "question",
    [
        "Explain it.",
        "Explain it more simply.",
        "Compare it with DFS.",
        "Give me an example.",
        "Show another example.",
        "Give me its advantages.",
        "Why does it work?",
        "Make it shorter.",
        "Continue",
        "Next",
        "Explain further.",
        "What about DFS?",
        "Explain the previous answer.",
        "Can you explain it again?",
        "What are the advantages?",
    ],
)
def test_contextual_followup_detection(question):

    assert is_contextual_followup(question)


@pytest.mark.parametrize(
    "question",
    [
        "Explain BFS.",
        "Define primary keys.",
        "What is normalization?",
        "Compare BFS and DFS.",
        "What is my overall accuracy?",
        "Create a 30-minute study plan.",
        "Explain the advantages of machine learning.",
        "What is a foreign key?",
        "",
        "   ",
    ],
)
def test_independent_question_detection(question):

    assert not is_contextual_followup(question)


def test_message_conversion():

    context = (
        ConversationTurn(
            question="Explain BFS.",
            answer="BFS explores nodes level by level.",
        ),
    )

    messages = build_conversation_messages(context)

    assert messages == [
        {
            "role": "user",
            "content": "Explain BFS.",
        },
        {
            "role": "assistant",
            "content": "BFS explores nodes level by level.",
        },
    ]


def test_empty_message_conversion():

    assert build_conversation_messages(()) == []

@pytest.mark.parametrize(
    "question",
    [
        "Give me an example of BFS.",
        "Show an example of DFS.",
        "Provide an example of CSP.",
        "Give me a numerical on A* Search.",
        "Show another example of primary keys.",
        "Provide an illustration of normalization.",
    ],
)
def test_explicit_example_topic_is_independent(question):

    assert not is_contextual_followup(question)


@pytest.mark.parametrize(
    "question",
    [
        "Give me an example.",
        "Show another example.",
        "Provide an illustration.",
        "Give me a numerical.",
        "Give me an example please.",
        "Show another example again.",
    ],
)
def test_unspecified_example_requires_context(question):

    assert is_contextual_followup(question)

@pytest.mark.parametrize(
    "question",
    [
        "Give me an example of BFS.",
        "Show an example of DFS.",
        "Provide an example of CSP.",
        "Give me a numerical on A* Search.",
        "Show another example of primary keys.",
        "Provide an illustration of normalization.",
    ],
)
def test_explicit_example_topic_is_independent(question):
    assert not is_contextual_followup(question)


@pytest.mark.parametrize(
    "question",
    [
        "Give me an example.",
        "Show another example.",
        "Provide an illustration.",
        "Give me a numerical.",
        "Give me an example please.",
        "Show another example again.",
    ],
)
def test_unspecified_example_requires_context(question):
    assert is_contextual_followup(question)
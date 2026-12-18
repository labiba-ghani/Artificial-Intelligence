"""Integration tests for contextual assistant routing."""

import json

from unittest.mock import patch

from agent.agent_response import AgentResponse

from services.assistant_service import answer_question

from services.conversation_context_service import (
    ConversationTurn,
    collect_recent_context,
)

from ui.session import clear_assistant_state


CONTEXT = (
    ConversationTurn(
        question="Explain BFS.",
        answer="BFS explores nodes level by level.",
    ),
)


@patch("services.assistant_service.smartstudy_agent.run_agent_with_status")
@patch("services.contextual_question_service.ask_ai")
def test_contextual_general_routing(mock_ai, mock_agent):

    mock_ai.return_value = json.dumps({
        "question": "Compare BFS with DFS."
    })

    mock_agent.return_value = AgentResponse(
        answer="BFS uses a queue while DFS uses a stack.",
        provider="groq",
        status="success",
    )

    response = answer_question(
        question="Compare it with DFS.",
        context=CONTEXT,
    )

    assert response.status == "success"

    mock_agent.assert_called_once_with(
        question="Compare BFS with DFS.",
        provider="groq",
    )


@patch("services.assistant_service.smartstudy_agent.run_agent_with_status")
@patch("services.contextual_question_service.ask_ai")
def test_topic_change_bypasses_context(mock_ai, mock_agent):

    mock_agent.return_value = AgentResponse(
        answer="A primary key uniquely identifies a row.",
        provider="groq",
        status="success",
    )

    answer_question(
        question="What is a primary key?",
        context=CONTEXT,
    )

    mock_ai.assert_not_called()

    mock_agent.assert_called_once_with(
        question="What is a primary key?",
        provider="groq",
    )


@patch("services.assistant_service.smartstudy_agent.run_agent_with_status")
@patch("services.contextual_question_service.ask_ai")
def test_missing_context_does_not_call_agent(
    mock_ai,
    mock_agent,
):

    response = answer_question(
        question="Explain it.",
        context=(),
    )

    assert response.status == "failed"

    mock_ai.assert_not_called()
    mock_agent.assert_not_called()


@patch("services.assistant_service.rag_answer_service.answer_from_document")
@patch("services.assistant_service.LibraryRetriever")
@patch("services.contextual_question_service.ask_ai")
def test_contextual_document_retrieval(
    mock_ai,
    mock_retriever,
    mock_rag,
):

    mock_ai.return_value = json.dumps({
        "question": "Give me an example of BFS."
    })

    mock_retriever.return_value.missing_queries = []

    mock_rag.return_value = {
        "answer": "The document illustrates BFS using a tree. [S1]",
        "sources": [
            {
                "source_id": "S1",
                "page_number": 5,
                "file_id": "book-a",
                "filename": "Artificial Intelligence.pdf",
                "chunk_id": 1,
                "score": 0.85,
            }
        ],
        "status": "success",
    }

    response = answer_question(
        question="Give me an example.",
        mode="active_book",
        file_ids=["book-a"],
        context=CONTEXT,
    )

    assert response.status == "success"
    assert response.study_mode == "active_book"
    assert len(response.sources) == 1

    mock_retriever.assert_called_once_with(["book-a"])

    mock_rag.assert_called_once_with(
        question="Give me an example of BFS.",
        retriever=mock_retriever.return_value,
        provider="groq",
    )


@patch("services.assistant_service.smartstudy_agent.run_agent_with_status")
@patch("services.contextual_question_service.ask_ai")
def test_invalid_rewrite_does_not_reach_agent(
    mock_ai,
    mock_agent,
):

    mock_ai.return_value = '{"question": "Explain it."}'

    response = answer_question(
        question="Explain it.",
        context=CONTEXT,
    )

    assert response.status == "failed"
    mock_agent.assert_not_called()


def test_clear_chat_removes_context():

    state = {
        "assistant_conversation": [
            {
                "question": "Explain BFS.",
                "response": AgentResponse(
                    answer="BFS explores nodes level by level.",
                    provider="groq",
                    status="success",
                ),
            }
        ],
        "provider": "groq",
        "appearance": "dark",
    }

    assert collect_recent_context(
        state["assistant_conversation"]
    )

    clear_assistant_state(state)

    assert collect_recent_context(
        state.get("assistant_conversation", [])
    ) == ()

    assert state["provider"] == "groq"
    assert state["appearance"] == "dark"
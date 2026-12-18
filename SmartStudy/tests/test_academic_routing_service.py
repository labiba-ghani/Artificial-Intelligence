"""Regression tests for direct academic routing."""

from unittest.mock import MagicMock, patch

import pytest

from agent.tool_policy import (
    LEARNING_TOOLS,
    validate_tool_authorization,
)
from agent.workflow_analyzer import analyze_workflow
from agent.smartstudy_agent import run_agent_with_status

from services.academic_routing_service import (
    should_answer_directly,
    build_terminology_instruction,
    build_direct_academic_messages,
)


@pytest.mark.parametrize(
    "question",
    [
        "Explain A* Search and its evaluation function.",
        "Explain the difference between BFS and DFS.",
        "What are the three components of a CSP?",
        "Does DFS always find the shortest path?",
        "Calculate f(n) for A* Search.",
        "Explain primary and foreign keys.",
        "Explain conflict serializability.",
        "Must a foreign key be unique?",
        "Explain overfitting and underfitting.",
        "Calculate precision and recall.",
        "Differentiate x squared.",
        "Evaluate the definite integral.",
        "Integrate x squared.",
        "Explain separation of concerns.",
        "List the four deadlock conditions.",
        "Can you explain CSP to me?",
        "Please calculate the result.",
        "Explain database transaction schedules.",
        "Explain algorithm performance.",
    ],
)
def test_academic_request_routing(question):

    assert should_answer_directly(question)


@pytest.mark.parametrize(
    "question",
    [
        "Show my quiz accuracy.",
        "What is my weakest topic?",
        "What should I revise?",
        "Create a study plan for me.",
        "Create a daily study schedule.",
        "Explain BFS and recommend what I should revise.",
        "Show my learning activity.",
        "What difficulty should I use for my weakest topic?",
        "Give me study tips.",
        "Am I improving?",
    ],
)
def test_personalized_requests_preserve_agent_routing(question):

    assert not should_answer_directly(question)


@pytest.mark.parametrize(
    "tool_name",
    sorted(LEARNING_TOOLS),
)
def test_academic_requests_block_learning_tools(tool_name):

    question = "Explain BFS and DFS."

    intent = analyze_workflow(question)

    with pytest.raises(
        ValueError,
        match="unnecessary",
    ):
        validate_tool_authorization(
            question,
            intent,
            tool_name,
        )


def test_personalized_tool_remains_authorized():

    question = "Show my quiz accuracy."

    validate_tool_authorization(
        question,
        analyze_workflow(question),
        "get_quiz_performance_summary",
    )


@pytest.mark.parametrize(
    "question, expected",
    [
        ("Explain CSP.", "Constraint Satisfaction Problem"),
        ("Compare BFS and DFS.", "Breadth-First Search"),
        ("Compare BFS and DFS.", "Depth-First Search"),
        ("Explain A* Search.", "A-star Search"),
        ("Explain A Star.", "A-star Search"),
        ("Explain DBMS.", "Database Management System"),
        ("Explain TF-IDF.", "Term Frequency"),
        ("Explain RAG.", "Retrieval-Augmented Generation"),
    ],
)
def test_academic_terminology(question, expected):

    instruction = build_terminology_instruction(question)

    assert expected in instruction


def test_abbreviation_boundary():

    assert build_terminology_instruction(
        "Explain storage."
    ) == ""


def test_original_messages_not_modified():

    messages = [
        {
            "role": "system",
            "content": "Original instructions.",
        },
        {
            "role": "user",
            "content": "Explain CSP.",
        },
    ]

    prepared = build_direct_academic_messages(messages)

    assert messages[0]["content"] == "Original instructions."

    assert prepared[1] == messages[1]

    assert "Constraint Satisfaction Problem" in (
        prepared[0]["content"]
    )


@patch("agent.execution_guard.execute_agent_tool")
@patch("agent.smartstudy_agent.Groq")
@patch("agent.smartstudy_agent.os.getenv")
def test_groq_academic_request_has_no_tools(
    mock_getenv,
    mock_groq,
    mock_execute,
):

    mock_getenv.return_value = "test-key"

    client = mock_groq.return_value

    response = MagicMock()

    response.choices[0].message.content = (
        "CSP consists of variables, domains and constraints."
    )

    client.chat.completions.create.return_value = response

    result = run_agent_with_status(
        "What are the three components of a CSP?",
        provider="groq",
    )

    assert result.status == "success"

    assert "variables" in result.answer

    client.chat.completions.create.assert_called_once()

    arguments = (
        client.chat.completions.create.call_args.kwargs
    )

    assert "tools" not in arguments
    assert "tool_choice" not in arguments

    assert "Constraint Satisfaction Problem" in (
        arguments["messages"][0]["content"]
    )

    mock_execute.assert_not_called()


@patch("agent.execution_guard.execute_agent_tool")
@patch("agent.smartstudy_agent.OllamaClient")
def test_ollama_academic_request_has_no_tools(
    mock_ollama,
    mock_execute,
):

    client = mock_ollama.return_value

    response = MagicMock()

    response.message.content = "The integral is 8/3."

    client.chat.return_value = response

    result = run_agent_with_status(
        "Evaluate the definite integral of x^2 from 0 to 2.",
        provider="ollama",
    )

    assert result.status == "success"

    assert "8/3" in result.answer

    client.chat.assert_called_once()

    arguments = client.chat.call_args.kwargs

    assert "tools" not in arguments

    mock_execute.assert_not_called()


@patch("agent.smartstudy_agent.OllamaClient")
def test_direct_academic_empty_response_is_not_success(
    mock_ollama,
):

    client = mock_ollama.return_value

    response = MagicMock()

    response.message.content = ""

    client.chat.return_value = response

    result = run_agent_with_status(
        "Explain CSP.",
        provider="ollama",
    )

    assert result.status == "failed"
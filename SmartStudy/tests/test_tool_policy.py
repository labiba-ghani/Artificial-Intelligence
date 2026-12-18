"""Tests for request-specific authorization and tool-result reuse."""

import pytest

from unittest.mock import patch

from agent.workflow_analyzer import analyze_workflow
from agent.tool_policy import (
    PERSONAL_TOOLS,
    is_clear_academic_request,
    validate_tool_authorization,
)
from agent.execution_guard import ExecutionGuard


@pytest.mark.parametrize(
    "question",
    [
        "Explain A* Search.",
        "Define recursion.",
        "What is a CSP?",
        "Calculate the derivative of x squared.",
        "Describe breadth-first search.",
    ],
)
def test_clear_academic_request(question):
    intent = analyze_workflow(question)

    assert is_clear_academic_request(question, intent)


@pytest.mark.parametrize("name", sorted(PERSONAL_TOOLS))
def test_academic_request_blocks_personal_tools(name):
    question = "Explain A* Search."
    intent = analyze_workflow(question)

    with pytest.raises(ValueError, match="unnecessary"):
        validate_tool_authorization(
            question,
            intent,
            name,
        )


@pytest.mark.parametrize(
    "question",
    [
        "What is my overall accuracy?",
        "Analyze my progress.",
        "Am I improving?",
        "What should I revise?",
        "Explain BFS and recommend what I should revise.",
    ],
)
def test_personalized_requests_remain_authorized(question):
    intent = analyze_workflow(question)

    assert not is_clear_academic_request(question, intent)

    for name in intent.required_tools:
        validate_tool_authorization(
            question,
            intent,
            name,
        )


def test_unsolicited_study_tips_are_blocked():
    question = "Explain BFS."
    intent = analyze_workflow(question)

    with pytest.raises(ValueError, match="unnecessary"):
        validate_tool_authorization(
            question,
            intent,
            "get_study_tips",
        )


def test_explicit_study_tips_are_allowed():
    question = "Give me study tips for BFS."
    intent = analyze_workflow(question)

    assert not is_clear_academic_request(question, intent)

    validate_tool_authorization(
        question,
        intent,
        "get_study_tips",
    )


def test_ambiguous_requests_are_not_hard_blocked():
    question = "Help me prepare for my exam."
    intent = analyze_workflow(question)

    assert not is_clear_academic_request(question, intent)


def test_compound_requests_are_not_hard_blocked():
    question = "Explain BFS and tell me what to study next."
    intent = analyze_workflow(question)

    assert not is_clear_academic_request(question, intent)


def test_guard_blocks_unnecessary_personal_tool():
    question = "Explain BFS."

    guard = ExecutionGuard(
        intent=analyze_workflow(question),
        question=question,
    )

    with patch(
        "agent.execution_guard.execute_agent_tool"
    ) as execute:

        result = guard.execute("get_student_progress", {})

        execute.assert_not_called()

    assert result["success"] is False


def test_guard_preserves_legacy_execution():
    guard = ExecutionGuard()

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value={"accuracy": 80.0},
    ) as execute:

        result = guard.execute(
            "get_quiz_performance_summary",
            {},
        )

        execute.assert_called_once()

    assert result["accuracy"] == 80.0


@pytest.mark.parametrize(
    "name, field, expected",
    [
        (
            "get_quiz_performance_summary",
            "overall_performance",
            {"accuracy": 80.0},
        ),
        (
            "get_learning_topic_assessment",
            "topic_assessments",
            [{"topic": "bfs"}],
        ),
    ],
)
def test_overlapping_tool_results_reused(name, field, expected):
    guard = ExecutionGuard()

    guard.cached_results[
        ("get_student_progress", "{}")
    ] = {field: expected}

    with patch(
        "agent.execution_guard.execute_agent_tool"
    ) as execute:

        result = guard.execute(name, {})

        execute.assert_not_called()

    assert result == expected

    # Avoid duplicate formatted sections.
    assert len(guard.cached_results) == 1


def test_missing_progress_field_executes_original_tool():
    guard = ExecutionGuard()

    guard.cached_results[
        ("get_student_progress", "{}")
    ] = {}

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value={"accuracy": 70.0},
    ) as execute:

        result = guard.execute(
            "get_quiz_performance_summary",
            {},
        )

        execute.assert_called_once()

    assert result["accuracy"] == 70.0

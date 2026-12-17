"""Regression tests for runtime workflow verification."""

import json

import pytest

from unittest.mock import patch

from agent.workflow_analyzer import analyze_workflow
from agent.workflow_verifier import (
    get_completed_tools,
    get_verified_weakest_topic,
    validate_workflow_dependency,
    verify_workflow,
    describe_missing_deliverables,
)
from agent.execution_guard import ExecutionGuard
from agent.smartstudy_agent import run_agent_with_status


def tool_key(name, arguments=None):
    return name, json.dumps(arguments or {}, sort_keys=True)


def progress_result(topic="bfs"):
    return {
        "scores": {"bfs": 40.0},
        "weakest_topic": topic,
        "weakest_score": 40.0 if topic else None,
        "overall_performance": {
            "total_quizzes": 5,
            "correct_answers": 2,
            "incorrect_answers": 3,
            "accuracy": 40.0,
        },
        "topic_assessments": [
            {
                "topic": "bfs",
                "total_quizzes": 5,
                "correct_answers": 2,
                "accuracy": 40.0,
                "classification": "Weak",
            }
        ],
    }


def plan_result():
    return [
        {
            "topic": "bfs",
            "classification": "Weak",
            "duration_minutes": 60,
            "activity": "Revise fundamentals",
        }
    ]


def dependent_intent():
    return analyze_workflow(
        "What difficulty should I practise for my weakest topic?"
    )




# These tests exercise the AI-driven agent execution path.
# Hybrid execution is independently covered by its own tests.
import pytest as legacy_pytest
from unittest.mock import patch as legacy_patch


@legacy_pytest.fixture(autouse=True)
def isolate_legacy_agent_execution():
    """Prevent hybrid routing from bypassing legacy provider mocks."""

    with legacy_patch(
        "agent.smartstudy_agent.build_hybrid_plan",
        return_value=None,
    ):
        yield


def test_verified_progress_is_completed():
    results = {
        tool_key("get_student_progress"): progress_result()
    }

    assert get_completed_tools(results) == {
        "get_student_progress"
    }


@pytest.mark.parametrize(
    "result",
    [None, {}, {"success": False}, {"invalid": True}],
)
def test_unusable_progress_is_not_completed(result):
    results = {
        tool_key("get_student_progress"): result
    }

    assert not get_completed_tools(results)


def test_empty_study_plan_is_not_completed():
    results = {
        tool_key("get_personalized_study_plan"): []
    }

    assert not get_completed_tools(results)


def test_empty_schedule_is_not_completed():
    results = {
        tool_key("get_daily_study_schedule"): [
            {"day": 1, "sessions": [], "total_minutes": 0}
        ]
    }

    assert not get_completed_tools(results)


def test_missing_requested_study_plan():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    results = {
        tool_key("get_student_progress"): progress_result()
    }

    assert verify_workflow(intent, results) == (
        "get_personalized_study_plan",
    )


def test_complete_requested_workflow():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    results = {
        tool_key("get_student_progress"): progress_result(),
        tool_key("get_personalized_study_plan"): plan_result(),
    }

    assert verify_workflow(intent, results) == ()


def test_verified_weakest_topic():
    results = {
        tool_key("get_student_progress"): progress_result()
    }

    assert get_verified_weakest_topic(results) == "bfs"


def test_missing_weakest_topic():
    results = {
        tool_key("get_student_progress"): progress_result(None)
    }

    assert get_verified_weakest_topic(results) is None


def test_dependency_requires_progress_first():
    with pytest.raises(ValueError, match="Retrieve student progress"):
        validate_workflow_dependency(
            dependent_intent(),
            "get_topic_quiz_difficulty",
            {"topic": "bfs"},
            {},
        )


def test_dependency_rejects_wrong_topic():
    results = {
        tool_key("get_student_progress"): progress_result()
    }

    with pytest.raises(ValueError, match="verified weakest topic"):
        validate_workflow_dependency(
            dependent_intent(),
            "get_topic_quiz_difficulty",
            {"topic": "dfs"},
            results,
        )


def test_dependency_accepts_normalized_topic():
    results = {
        tool_key("get_student_progress"): progress_result()
    }

    validate_workflow_dependency(
        dependent_intent(),
        "get_topic_quiz_difficulty",
        {"topic": "BFS"},
        results,
    )


def test_wrong_topic_does_not_complete_workflow():
    results = {
        tool_key("get_student_progress"): progress_result(),
        tool_key(
            "get_topic_quiz_difficulty",
            {"topic": "dfs"}
        ): "easy",
    }

    assert verify_workflow(dependent_intent(), results) == (
        "get_topic_quiz_difficulty",
    )


def test_correct_topic_completes_workflow():
    results = {
        tool_key("get_student_progress"): progress_result(),
        tool_key(
            "get_topic_quiz_difficulty",
            {"topic": "BFS"}
        ): "easy",
    }

    assert verify_workflow(dependent_intent(), results) == ()


def test_missing_deliverable_description():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    description = describe_missing_deliverables(intent, {})

    assert "Incomplete Requested Deliverables" in description
    assert "Student progress analysis" in description
    assert "Personalized study plan" in description


def test_guard_blocks_unverified_dependency():
    guard = ExecutionGuard(intent=dependent_intent())

    with patch(
        "agent.execution_guard.execute_agent_tool"
    ) as execute:

        result = guard.execute(
            "get_topic_quiz_difficulty",
            {"topic": "bfs"},
        )

        execute.assert_not_called()

    assert result["success"] is False


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_agent_detects_unattempted_deliverables(provider):
    target = f"agent.smartstudy_agent.run_{provider}_agent"

    with patch(target, return_value="Your accuracy is 90%."):
        response = run_agent_with_status(
            "What is my overall accuracy?",
            provider=provider,
        )

    assert response.status == "failed"
    assert "Incomplete Requested Deliverables" in response.answer
    assert "90%" not in response.answer


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_agent_marks_incomplete_workflow_partial(provider):

    def fake_provider(messages, guard):

        guard.cached_results[
            tool_key("get_student_progress")
        ] = progress_result()

        return "Your study plan is ready."

    target = f"agent.smartstudy_agent.run_{provider}_agent"

    with patch(target, side_effect=fake_provider):
        response = run_agent_with_status(
            "Analyze my progress and create a study plan.",
            provider=provider,
        )

    assert response.status == "partial"
    assert "Personalized study plan" in response.answer
    assert "40.00%" in response.answer


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_agent_accepts_complete_workflow(provider):

    def fake_provider(messages, guard):

        guard.cached_results[
            tool_key("get_student_progress")
        ] = progress_result()

        guard.cached_results[
            tool_key("get_personalized_study_plan")
        ] = plan_result()

        return "Workflow completed."

    target = f"agent.smartstudy_agent.run_{provider}_agent"

    with patch(target, side_effect=fake_provider):
        response = run_agent_with_status(
            "Analyze my progress and create a study plan.",
            provider=provider,
        )

    assert response.status == "success"
    assert "Incomplete Requested Deliverables" not in response.answer


def test_agent_preserves_direct_academic_response():
    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        return_value="BFS uses a FIFO queue.",
    ):
        response = run_agent_with_status("Explain BFS.")

    assert response.status == "success"
    assert response.answer == "BFS uses a FIFO queue."


def test_workflow_instruction_is_request_specific():
    from agent.system_prompt import SYSTEM_MESSAGE

    original = SYSTEM_MESSAGE["content"]

    def fake_provider(messages, guard):

        assert "REQUEST-SPECIFIC WORKFLOW REQUIREMENTS" in (
            messages[0]["content"]
        )

        assert "get_quiz_performance_summary" in (
            messages[0]["content"]
        )

        return "Unavailable."

    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        side_effect=fake_provider,
    ):
        run_agent_with_status("What is my overall accuracy?")

    assert SYSTEM_MESSAGE["content"] == original

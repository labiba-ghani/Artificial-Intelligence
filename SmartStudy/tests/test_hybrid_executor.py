"""Tests for provider-independent hybrid execution."""

from unittest.mock import patch

import pytest

from agent.smartstudy_agent import run_agent_with_status
from agent.hybrid_executor import verify_constraints


def summary_result():
    return {
        "total_quizzes": 10,
        "correct_answers": 7,
        "incorrect_answers": 3,
        "accuracy": 70.0,
    }


def progress_result():
    return {
        "scores": {"bfs": 70.0},
        "weakest_topic": "bfs",
        "weakest_score": 70.0,
        "overall_performance": summary_result(),
        "topic_assessments": [
            {
                "topic": "bfs",
                "total_quizzes": 10,
                "correct_answers": 7,
                "accuracy": 70.0,
                "classification": "Developing",
            }
        ],
    }


def recommendation_result():
    return [
        {
            "topic": "bfs",
            "priority": "Medium",
            "accuracy": 70.0,
            "recommendation": "Practice graph traversal.",
        }
    ]


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_accuracy_requires_no_provider(provider):

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value=summary_result(),
    ) as execute, patch(
        f"agent.smartstudy_agent.run_{provider}_agent"
    ) as ai:

        response = run_agent_with_status(
            "What is my overall accuracy?",
            provider=provider,
        )

    ai.assert_not_called()

    execute.assert_called_once_with(
        "get_quiz_performance_summary",
        {},
    )

    assert response.status == "success"
    assert "70.00%" in response.answer


def test_dependency_execution_order():

    with patch(
        "agent.execution_guard.execute_agent_tool",
        side_effect=[progress_result(), "medium"],
    ) as execute, patch(
        "agent.smartstudy_agent.run_groq_agent"
    ) as ai:

        response = run_agent_with_status(
            "What difficulty should I practise "
            "for my weakest topic?"
        )

    ai.assert_not_called()

    assert [
        call.args[0]
        for call in execute.call_args_list
    ] == [
        "get_student_progress",
        "get_topic_quiz_difficulty",
    ]

    assert execute.call_args_list[1].args[1] == {
        "topic": "bfs"
    }

    assert response.status == "success"


def test_invalid_duration_requires_no_execution():

    with patch(
        "agent.execution_guard.execute_agent_tool"
    ) as execute, patch(
        "agent.smartstudy_agent.run_groq_agent"
    ) as ai:

        response = run_agent_with_status(
            "Create my personalized study plan "
            "for zero minutes."
        )

    execute.assert_not_called()
    ai.assert_not_called()

    assert response.status == "failed"
    assert "1 and 1440 minutes" in response.answer


def test_valid_plan_duration():

    assert verify_constraints(
        "get_personalized_study_plan",
        {"total_minutes": 45},
        [
            {"duration_minutes": 20},
            {"duration_minutes": 25},
        ],
    )


def test_wrong_plan_duration():

    assert not verify_constraints(
        "get_personalized_study_plan",
        {"total_minutes": 45},
        [{"duration_minutes": 60}],
    )


def test_invalid_plan_is_not_displayed():

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value=[
            {
                "topic": "bfs",
                "classification": "Developing",
                "duration_minutes": 60,
                "activity": "Practice BFS.",
            }
        ],
    ):

        response = run_agent_with_status(
            "Create my study plan for 45 minutes."
        )

    assert response.status == "failed"
    assert "requested constraints" in response.answer
    assert "Duration: 60 minutes" not in response.answer


def test_valid_schedule():

    schedule = [
        {
            "day": day,
            "total_minutes": 30,
            "sessions": [
                {"duration_minutes": 30}
            ],
        }
        for day in range(1, 4)
    ]

    assert verify_constraints(
        "get_daily_study_schedule",
        {
            "number_of_days": 3,
            "minutes_per_day": 30,
        },
        schedule,
    )


def test_invalid_schedule():

    assert not verify_constraints(
        "get_daily_study_schedule",
        {
            "number_of_days": 3,
            "minutes_per_day": 30,
        },
        [
            {
                "day": 1,
                "total_minutes": 60,
                "sessions": [
                    {"duration_minutes": 60}
                ],
            }
        ],
    )


def test_mixed_request_independent_execution():

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value=recommendation_result(),
    ), patch(
        "agent.hybrid_executor.generate_academic_explanation",
        return_value="BFS uses a FIFO queue.",
    ) as academic, patch(
        "agent.smartstudy_agent.run_groq_agent"
    ) as ai:

        response = run_agent_with_status(
            "Explain BFS and recommend "
            "what I should revise."
        )

    ai.assert_not_called()
    academic.assert_called_once()

    assert response.status == "success"
    assert "BFS uses a FIFO queue." in response.answer
    assert "Practice graph traversal." in response.answer


def test_mixed_request_preserves_results_on_provider_failure():

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value=recommendation_result(),
    ), patch(
        "agent.hybrid_executor.generate_academic_explanation",
        side_effect=RuntimeError("Provider unavailable"),
    ):

        response = run_agent_with_status(
            "Explain BFS and recommend "
            "what I should revise."
        )

    assert response.status == "partial"
    assert "Practice graph traversal." in response.answer
    assert "Academic Explanation Unavailable" in response.answer


def test_academic_request_preserves_agent():

    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        return_value="A* uses a heuristic.",
    ) as ai:

        response = run_agent_with_status(
            "Explain A* Search."
        )

    ai.assert_called_once()
    assert response.status == "success"

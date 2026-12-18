"""Regression tests for teacher evaluation workflow gaps."""

from unittest.mock import patch

import pytest

from agent.hybrid_planner import build_hybrid_plan
from agent.smartstudy_agent import run_agent_with_status
from agent.workflow_analyzer import analyze_workflow


WEAKEST_REQUESTS = [
    "What is my weakest learning topic?",
    "Which is my weakest topic?",
    "Which topic am I weakest in?",
    "Show my weakest topic.",
    "What is my lowest scoring topic?",
    "What is my lowest accuracy topic?",
]


COMBINED_REQUESTS = [
    (
        "Recommend revision activities and create "
        "a 45-minute study plan for me."
    ),
    (
        "Recommend what I should revise and create "
        "my study plan for 45 minutes."
    ),
    (
        "Give me personalized recommendations and "
        "create a 45-minute study plan."
    ),
    (
        "Recommend revision priorities and create "
        "a personalized study plan for 45 minutes for me."
    ),
]


def progress_result():
    return {
        "scores": {"bfs": 60.0},
        "weakest_topic": "bfs",
        "weakest_score": 60.0,
        "overall_performance": {
            "total_quizzes": 5,
            "correct_answers": 3,
            "incorrect_answers": 2,
            "accuracy": 60.0,
        },
        "topic_assessments": [
            {
                "topic": "bfs",
                "total_quizzes": 5,
                "correct_answers": 3,
                "accuracy": 60.0,
                "classification": "Developing",
            }
        ],
    }


def recommendations_result():
    return [
        {
            "topic": "bfs",
            "priority": "Medium",
            "accuracy": 60.0,
            "recommendation": "Practice graph traversal.",
        }
    ]


def study_plan_result():
    return [
        {
            "topic": "bfs",
            "classification": "Developing",
            "duration_minutes": 45,
            "activity": "Revise BFS and complete practice questions.",
        }
    ]


@pytest.mark.parametrize("question", WEAKEST_REQUESTS)
def test_weakest_topic_variations(question):

    plan = build_hybrid_plan(question)

    assert plan is not None

    assert [step.name for step in plan.tools] == [
        "get_student_progress"
    ]


@pytest.mark.parametrize("question", COMBINED_REQUESTS)
def test_combined_recommendation_plan(question):

    plan = build_hybrid_plan(question)

    assert plan is not None

    assert [step.name for step in plan.tools] == [
        "get_personalized_recommendations",
        "get_personalized_study_plan",
    ]

    assert plan.tools[1].arguments == {
        "total_minutes": 45
    }

    assert set(
        analyze_workflow(question).required_tools
    ) == {
        "get_personalized_recommendations",
        "get_personalized_study_plan",
    }


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_weakest_topic_without_provider(provider):

    with patch(
        "agent.execution_guard.execute_agent_tool",
        return_value=progress_result(),
    ) as execute, patch(
        f"agent.smartstudy_agent.run_{provider}_agent"
    ) as ai:

        response = run_agent_with_status(
            WEAKEST_REQUESTS[0],
            provider=provider,
        )

    ai.assert_not_called()

    execute.assert_called_once_with(
        "get_student_progress",
        {},
    )

    assert response.status == "success"
    assert "60.00%" in response.answer


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_combined_workflow_without_provider(provider):

    with patch(
        "agent.execution_guard.execute_agent_tool",
        side_effect=[
            recommendations_result(),
            study_plan_result(),
        ],
    ) as execute, patch(
        f"agent.smartstudy_agent.run_{provider}_agent"
    ) as ai:

        response = run_agent_with_status(
            COMBINED_REQUESTS[0],
            provider=provider,
        )

    ai.assert_not_called()

    assert [
        call.args[0]
        for call in execute.call_args_list
    ] == [
        "get_personalized_recommendations",
        "get_personalized_study_plan",
    ]

    assert execute.call_args_list[1].args[1] == {
        "total_minutes": 45
    }

    assert response.status == "success"
    assert "Practice graph traversal." in response.answer
    assert "45 minutes" in response.answer


@pytest.mark.parametrize("duration", [0, -5, 1441])
def test_combined_invalid_duration(duration):

    question = (
        "Recommend revision activities and create "
        f"a {duration}-minute study plan for me."
    )

    plan = build_hybrid_plan(question)

    assert plan.validation_error
    assert not plan.tools


@pytest.mark.parametrize(
    "question",
    [
        "Do not show my weakest topic.",
        "Explain what a weakest learning topic means.",
        "What is my weakest topic in databases?",
        (
            "Recommend revision activities and create "
            "a 45-minute study plan for me excluding BFS."
        ),
        (
            "Recommend revision activities and create "
            "a 45-minute study plan for me with breaks."
        ),
        (
            "Recommend revision activities and create "
            "a 45-minute study plan for another student."
        ),
    ],
)
def test_unsupported_requests_not_silently_simplified(question):

    assert build_hybrid_plan(question) is None
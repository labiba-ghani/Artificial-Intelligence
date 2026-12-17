"""Tests for conservative hybrid workflow planning."""

import pytest

from agent.hybrid_planner import build_hybrid_plan


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "What is my overall accuracy?",
            "get_quiz_performance_summary",
        ),
        (
            "What is my weakest topic?",
            "get_student_progress",
        ),
        (
            "Am I improving?",
            "get_quiz_performance_trend",
        ),
        (
            "What should I revise?",
            "get_personalized_recommendations",
        ),
    ],
)
def test_direct_workflow(question, expected):

    plan = build_hybrid_plan(question)

    assert len(plan.tools) == 1
    assert plan.tools[0].name == expected


def test_dependent_workflow():

    plan = build_hybrid_plan(
        "What difficulty should I practise "
        "for my weakest topic?"
    )

    assert plan.dependent_difficulty

    assert [step.name for step in plan.tools] == [
        "get_student_progress",
        "get_topic_quiz_difficulty",
    ]


def test_combined_progress_and_plan():

    plan = build_hybrid_plan(
        "Analyze my progress and create "
        "a 45-minute study plan."
    )

    assert len(plan.tools) == 2

    assert plan.tools[1].arguments == {
        "total_minutes": 45
    }


def test_explicit_schedule():

    plan = build_hybrid_plan(
        "Create my three-day study schedule "
        "with 30 minutes per day."
    )

    assert plan.tools[0].arguments == {
        "number_of_days": 3,
        "minutes_per_day": 30,
    }


@pytest.mark.parametrize(
    "question",
    [
        "Create my personalized study plan for zero minutes.",
        "Create my study plan for 0 minutes.",
        "Create my study plan for -5 minutes.",
        "Create my study plan for 1441 minutes.",
        "Create my 31-day study schedule with 30 minutes per day.",
        "Create my three-day study schedule with 0 minutes per day.",
    ],
)
def test_invalid_constraints(question):

    plan = build_hybrid_plan(question)

    assert plan.validation_error
    assert not plan.tools


def test_mixed_workflow():

    plan = build_hybrid_plan(
        "Explain BFS and recommend what I should revise."
    )

    assert plan.academic_request

    assert plan.tools[0].name == (
        "get_personalized_recommendations"
    )


@pytest.mark.parametrize(
    "question",
    [
        "Explain A* Search.",
        "Compare BFS and DFS.",
        "Help me prepare for my exam.",
        "Do not analyze my progress.",
        "Create my study plan but exclude BFS.",
        "Create my study plan for 30 minutes and include breaks.",
        "Explain BFS and DFS and recommend what I should revise.",
        "What is my overall accuracy in BFS?",
    ],
)
def test_complex_requests_use_agent(question):

    assert build_hybrid_plan(question) is None

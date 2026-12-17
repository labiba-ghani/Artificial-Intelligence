"""Tests for explicit agent workflow requirements."""

import pytest

from agent.workflow_analyzer import (
    analyze_workflow,
    get_missing_tools,
    build_workflow_instruction,
)


@pytest.mark.parametrize(
    "question",
    [
        "Explain A* Search.",
        "Compare BFS and DFS.",
        "What is a constraint satisfaction problem?",
        "Calculate the accuracy of a classifier.",
        "Explain personalized learning systems.",
        "Define a study plan.",
    ],
)
def test_general_questions_do_not_require_tools(question):
    intent = analyze_workflow(question)

    assert not intent.requires_tools


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "What is my overall accuracy?",
            "get_quiz_performance_summary",
        ),
        (
            "Analyze my progress.",
            "get_student_progress",
        ),
        (
            "What is my weakest topic?",
            "get_student_progress",
        ),
        (
            "Show my learning activity.",
            "get_learning_activity_summary",
        ),
        (
            "Am I improving?",
            "get_quiz_performance_trend",
        ),
        (
            "What should I revise?",
            "get_personalized_recommendations",
        ),
        (
            "Recommend a personalized study plan.",
            "get_personalized_study_plan",
        ),
        (
            "Create my daily study schedule.",
            "get_daily_study_schedule",
        ),
        (
            "Recommend quiz difficulty for all my topics.",
            "get_adaptive_quiz_plans",
        ),
        (
            "What is my recommended difficulty for BFS?",
            "get_topic_quiz_difficulty",
        ),
    ],
)
def test_explicit_personalized_intent(question, expected):
    intent = analyze_workflow(question)

    assert expected in intent.required_tools


def test_dependent_difficulty_workflow():
    intent = analyze_workflow(
        "What difficulty should I practise for my weakest topic?"
    )

    assert intent.required_tools == (
        "get_student_progress",
        "get_topic_quiz_difficulty",
    )

    assert intent.dependent_difficulty
    assert intent.is_multi_step


def test_multiple_requested_deliverables():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    assert intent.required_tools == (
        "get_student_progress",
        "get_personalized_study_plan",
    )


def test_mixed_academic_personalized_request():
    intent = analyze_workflow(
        "Explain A* Search and recommend what I should revise."
    )

    assert intent.is_mixed
    assert intent.academic_explanation

    assert (
        "get_personalized_recommendations"
        in intent.required_tools
    )


def test_redundant_progress_tools_removed():
    intent = analyze_workflow(
        "Analyze my progress and show my overall accuracy."
    )

    assert intent.required_tools == (
        "get_student_progress",
    )


def test_missing_deliverable_detected():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    missing = get_missing_tools(
        intent,
        {"get_student_progress"},
    )

    assert missing == (
        "get_personalized_study_plan",
    )


def test_completed_workflow():
    intent = analyze_workflow(
        "Analyze my progress and create a study plan."
    )

    missing = get_missing_tools(
        intent,
        {
            "get_student_progress",
            "get_personalized_study_plan",
        },
    )

    assert missing == ()


def test_comprehensive_progress_satisfies_accuracy_request():
    intent = analyze_workflow(
        "What is my overall accuracy?"
    )

    assert get_missing_tools(
        intent,
        {"get_student_progress"},
    ) == ()


def test_dependency_instruction():
    intent = analyze_workflow(
        "What difficulty should I practise for my weakest topic?"
    )

    instruction = build_workflow_instruction(intent)

    assert "Retrieve student progress before" in instruction
    assert "Never invent a topic" in instruction


def test_mixed_workflow_instruction():
    intent = analyze_workflow(
        "Explain BFS and recommend what I should revise."
    )

    instruction = build_workflow_instruction(intent)

    assert "academic explanation" in instruction


def test_general_question_has_no_workflow_instruction():
    intent = analyze_workflow("Explain recursion.")

    assert build_workflow_instruction(intent) == ""


@pytest.mark.parametrize("question", ["", "   ", None, 123])
def test_invalid_question(question):
    with pytest.raises(ValueError):
        analyze_workflow(question)


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "Have I improved?",
            "get_quiz_performance_trend",
        ),
        (
            "What should I study next?",
            "get_personalized_recommendations",
        ),
    ],
)
def test_inverted_personalized_questions(question, expected):
    intent = analyze_workflow(question)

    assert expected in intent.required_tools


@pytest.mark.parametrize(
    "question",
    [
        "How should I calculate classifier accuracy?",
        "Can I use DFS to traverse a graph?",
        "What should I know about A* Search?",
        "Explain how I should calculate a derivative.",
    ],
)
def test_first_person_academic_questions(question):
    intent = analyze_workflow(question)

    assert not intent.requires_tools

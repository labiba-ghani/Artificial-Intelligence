"""Conservative intent analysis and workflow requirement tracking."""

import re

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class WorkflowIntent:
    """Explicit requirements identified in a student request."""

    required_tools: tuple[str, ...] = ()
    academic_explanation: bool = False
    dependent_difficulty: bool = False

    @property
    def requires_tools(self) -> bool:
        return bool(self.required_tools)

    @property
    def is_multi_step(self) -> bool:
        return len(self.required_tools) > 1

    @property
    def is_mixed(self) -> bool:
        return self.academic_explanation and self.requires_tools


def normalize_request(question: str) -> str:
    """Normalize text without changing its academic meaning."""

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    return " ".join(question.casefold().split())


def matches(text: str, pattern: str) -> bool:
    return re.search(pattern, text) is not None


def analyze_workflow(question: str) -> WorkflowIntent:
    """Identify high-confidence learning workflow requirements."""

    text = normalize_request(question)

    required = []

    def require(tool):
        if tool not in required:
            required.append(tool)

    personalized = matches(
        text,
        r"\b(my|me|personalized|for me|i should|i need|am i improving|have i improved|what should i revise|what should i study next)\b",
    )

    academic = matches(
        text,
        r"\b(explain|define|compare|describe|calculate|solve|teach)\b",
    )

    weakest = matches(
        text,
        r"\b(weakest|lowest.scoring|lowest.accuracy)\b",
    )

    difficulty = matches(
        text,
        r"\b(difficulty|difficulties|difficulty level)\b",
    )

    if personalized:

        if weakest or matches(
            text,
            r"\b(my progress|my overall progress|my learning progress)\b",
        ):
            require("get_student_progress")

        if matches(
            text,
            r"\b(my accuracy|my overall accuracy|my quiz accuracy|"
            r"my quiz performance|my quiz results)\b",
        ):
            if "get_student_progress" not in required:
                require("get_quiz_performance_summary")

        if matches(
            text,
            r"\b(my learning activity|my learning activities|"
            r"my total interactions|my activity summary)\b",
        ):
            require("get_learning_activity_summary")

        if matches(
            text,
            r"\b(my performance trend|my accuracy trend|"
            r"am i improving|have i improved)\b",
        ):
            require("get_quiz_performance_trend")

        if matches(
            text,
            r"\b(recommendations|recommend|revision priorities|"
            r"what i should revise|what should i revise|"
            r"what should i study next)\b",
        ):
            require("get_personalized_recommendations")

        if difficulty:

            if weakest:
                require("get_topic_quiz_difficulty")

            elif matches(
                text,
                r"\b(all topics|multiple topics|every topic|"
                r"my topics|each topic)\b",
            ):
                require("get_adaptive_quiz_plans")

            else:
                require("get_topic_quiz_difficulty")

        if matches(
            text,
            r"\b(study schedule|daily schedule|weekly schedule|"
            r"revision schedule|multi.day schedule)\b",
        ):
            require("get_daily_study_schedule")

        elif matches(
            text,
            r"\b(study plan|revision plan|study timetable)\b",
        ):
            require("get_personalized_study_plan")

    if (
        "get_student_progress" in required
        and "get_quiz_performance_summary" in required
    ):
        required.remove("get_quiz_performance_summary")

    return WorkflowIntent(
        required_tools=tuple(required),
        academic_explanation=academic,
        dependent_difficulty=(
            personalized and weakest and difficulty
        ),
    )


def get_missing_tools(intent, completed_tools):
    """Return explicitly required tools without usable results."""

    completed = set(completed_tools)

    # Comprehensive progress includes these two deliverables.
    if "get_student_progress" in completed:
        completed.update({
            "get_quiz_performance_summary",
            "get_learning_topic_assessment",
        })

    return tuple(
        tool
        for tool in intent.required_tools
        if tool not in completed
    )


def build_workflow_instruction(intent: WorkflowIntent) -> str:
    """Provide explicit workflow requirements to the agent."""

    if not intent.requires_tools:
        return ""

    lines = [
        "REQUEST-SPECIFIC WORKFLOW REQUIREMENTS:",
        "Complete the following explicitly requested deliverables:",
    ]

    for tool in intent.required_tools:
        lines.append(f"- {tool}")

    if intent.dependent_difficulty:
        lines.extend([
            "Retrieve student progress before topic difficulty.",
            "Use the actual weakest adequately assessed topic.",
            "If no adequately assessed topic exists, explain the limitation.",
            "Never invent a topic to complete the dependency.",
        ])

    if intent.is_mixed:
        lines.append(
            "The request also requires an academic explanation."
        )

    lines.extend([
        "Preserve the user's requested constraints.",
        "Do not invent missing learning results.",
        "Do not claim completion when a deliverable is unavailable.",
    ])

    return "\n".join(lines)

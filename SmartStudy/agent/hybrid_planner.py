"""Conservative deterministic planning for explicit learning requests."""

import re

from dataclasses import dataclass

from agent.workflow_analyzer import normalize_request


@dataclass(frozen=True, slots=True)
class PlannedTool:
    name: str
    arguments: dict


@dataclass(frozen=True, slots=True)
class HybridPlan:
    tools: tuple[PlannedTool, ...] = ()
    academic_request: bool = False
    dependent_difficulty: bool = False
    validation_error: str | None = None


NUMBER_WORDS = {
    "zero": 0,
    "one": 1,
    "two": 2,
    "three": 3,
    "four": 4,
    "five": 5,
    "six": 6,
    "seven": 7,
    "eight": 8,
    "nine": 9,
    "ten": 10,
}

NUMBER_PATTERN = (
    r"(?:-?\d+|zero|one|two|three|four|five|"
    r"six|seven|eight|nine|ten)"
)


def parse_number(value):
    if value in NUMBER_WORDS:
        return NUMBER_WORDS[value]

    return int(value)


def tool(name, **arguments):
    return PlannedTool(name, arguments)


def invalid(message):
    return HybridPlan(validation_error=message)


def build_hybrid_plan(question):
    """Route only explicitly supported request structures."""

    text = normalize_request(question).rstrip("?.!")

    direct_requests = {
        "what is my overall accuracy":
            "get_quiz_performance_summary",
        "what is my quiz accuracy":
            "get_quiz_performance_summary",
        "show my quiz performance":
            "get_quiz_performance_summary",
        "what is my weakest topic":
            "get_student_progress",
        "what is my weakest learning topic":
            "get_student_progress",
        "which is my weakest topic":
            "get_student_progress",
        "which topic am i weakest in":
            "get_student_progress",
        "show my weakest topic":
            "get_student_progress",
        "what is my lowest scoring topic":
            "get_student_progress",
        "what is my lowest accuracy topic":
            "get_student_progress",
        "analyze my progress":
            "get_student_progress",
        "show my progress":
            "get_student_progress",
        "show my learning activity":
            "get_learning_activity_summary",
        "am i improving":
            "get_quiz_performance_trend",
        "have i improved":
            "get_quiz_performance_trend",
        "what should i revise":
            "get_personalized_recommendations",
        "what should i study next":
            "get_personalized_recommendations",
    }

    if text in direct_requests:
        return HybridPlan(
            tools=(tool(direct_requests[text]),)
        )

    if text in {
        "what difficulty should i practise for my weakest topic",
        "what difficulty should i practice for my weakest topic",
    }:
        return HybridPlan(
            tools=(
                tool("get_student_progress"),
                tool("get_topic_quiz_difficulty"),
            ),
            dependent_difficulty=True,
        )

    # Explicit study plan, optionally combined with
    # progress analysis or revision recommendations.
    plan_match = re.fullmatch(
        rf"(?:(?P<progress>analyze my progress and )|"
        rf"(?P<recommendations>"
        rf"(?:recommend revision activities|"
        rf"recommend what i should revise|"
        rf"give me personalized recommendations|"
        rf"recommend revision priorities) and ))?"
        rf"create (?:a |my )?"
        rf"(?:(?P<before>{NUMBER_PATTERN})[- ]minute )?"
        rf"(?:personalized )?study plan"
        rf"(?: for (?P<after>{NUMBER_PATTERN}) minutes?)?"
        rf"(?: for me)?",
        text,
    )

    if plan_match:

        before = plan_match.group("before")
        after = plan_match.group("after")

        if before is not None and after is not None:
            return invalid(
                "Please specify one study duration."
            )

        value = before if before is not None else after

        minutes = (
            parse_number(value)
            if value is not None
            else 60
        )

        if not 1 <= minutes <= 1440:
            return invalid(
                "Study duration must be between "
                "1 and 1440 minutes."
            )

        planned_tools = []

        if plan_match.group("progress"):
            planned_tools.append(
                tool("get_student_progress")
            )

        if plan_match.group("recommendations"):
            planned_tools.append(
                tool("get_personalized_recommendations")
            )

        planned_tools.append(
            tool(
                "get_personalized_study_plan",
                total_minutes=minutes,
            )
        )

        return HybridPlan(tools=tuple(planned_tools))

    # Explicit multi-day schedule.
    schedule_match = re.fullmatch(
        rf"create (?:a |my )?"
        rf"(?P<days>{NUMBER_PATTERN})[- ]day "
        rf"(?:personalized )?study schedule "
        rf"with (?P<minutes>{NUMBER_PATTERN}) "
        rf"minutes? per day",
        text,
    )

    if schedule_match:

        days = parse_number(
            schedule_match.group("days")
        )

        minutes = parse_number(
            schedule_match.group("minutes")
        )

        if not 1 <= days <= 30:
            return invalid(
                "Schedule length must be between "
                "1 and 30 days."
            )

        if not 1 <= minutes <= 1440:
            return invalid(
                "Daily study duration must be between "
                "1 and 1440 minutes."
            )

        return HybridPlan(
            tools=(
                tool(
                    "get_daily_study_schedule",
                    minutes_per_day=minutes,
                    number_of_days=days,
                ),
            )
        )

    # Simple mixed academic and revision request.
    mixed_match = re.fullmatch(
        r"(?:explain|define|describe|teach) "
        r"[^;!?]+?"
        r" and recommend what i should revise",
        text,
    )

    if mixed_match:
        academic_part = text.rsplit(
            " and recommend what i should revise", 1
        )[0]

        if re.search(
            r"\b(my|me|personalized|and|then|also)\b",
            academic_part,
        ):
            return None

        return HybridPlan(
            tools=(
                tool("get_personalized_recommendations"),
            ),
            academic_request=True,
        )

    # Unknown or ambiguous requests remain agent-driven.
    return None

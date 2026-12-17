"""Execute explicitly planned learning workflows safely."""

from agent.agent_response import AgentResponse

from agent.response_formatter import (
    format_verified_results,
    describe_workflow_limitations,
)

from agent.workflow_verifier import (
    describe_missing_deliverables,
    get_verified_weakest_topic,
)

from services.mixed_response_service import (
    generate_academic_explanation,
    combine_mixed_response,
)


def verify_constraints(name, arguments, result):
    """Verify that planning tools preserve requested constraints."""

    if name == "get_personalized_study_plan":

        if not isinstance(result, list) or not result:
            return False

        try:
            durations = [
                session["duration_minutes"]
                for session in result
            ]

            return (
                all(type(value) is int and value > 0
                    for value in durations)
                and sum(durations) == arguments["total_minutes"]
            )

        except (KeyError, TypeError):
            return False

    if name == "get_daily_study_schedule":

        if not isinstance(result, list):
            return False

        if len(result) != arguments["number_of_days"]:
            return False

        try:
            for index, day in enumerate(result, start=1):

                durations = [
                    session["duration_minutes"]
                    for session in day["sessions"]
                ]

                if (
                    day["day"] != index
                    or not durations
                    or not all(
                        type(value) is int and value > 0
                        for value in durations
                    )
                    or sum(durations) != arguments["minutes_per_day"]
                    or day["total_minutes"] != arguments["minutes_per_day"]
                ):
                    return False

        except (KeyError, TypeError):
            return False

    return True


def execute_hybrid_plan(
    plan,
    question,
    provider,
    intent,
    guard,
):
    """Execute a verified workflow without unnecessary AI calls."""

    if plan.validation_error:
        return AgentResponse(
            answer=plan.validation_error,
            provider=provider,
            status="failed",
        )

    issues = []

    for step in plan.tools:

        arguments = dict(step.arguments)

        if (
            plan.dependent_difficulty
            and step.name == "get_topic_quiz_difficulty"
        ):

            topic = get_verified_weakest_topic(
                guard.cached_results
            )

            if not topic:
                issues.append(
                    "There is insufficient assessed learning "
                    "history to recommend a weakest-topic difficulty."
                )
                continue

            arguments["topic"] = topic

        result = guard.execute(
            step.name,
            arguments,
        )

        if not verify_constraints(
            step.name,
            arguments,
            result,
        ):

            # Remove invalid planning results before formatting.
            for key in list(guard.cached_results):
                if key[0] == step.name:
                    guard.cached_results.pop(key)

            issues.append(
                "A study plan or schedule could not be "
                "verified against the requested constraints."
            )

    verified = format_verified_results(
        guard.cached_results
    )

    missing = describe_missing_deliverables(
        intent,
        guard.cached_results,
    )

    limitations = describe_workflow_limitations(
        guard.cached_results,
        guard.failed_attempts,
    )

    if verified:

        answer = (
            "## Verified Learning Results\n\n"
            + verified
        )

        status = (
            "partial"
            if missing or limitations or issues
            else "success"
        )

    else:

        answer = (
            "SmartStudy could not retrieve sufficient "
            "verified learning information."
        )

        status = "failed"

    for detail in [missing, limitations, *issues]:
        if detail:
            answer += "\n\n" + detail

    if plan.academic_request:

        try:
            academic_answer = generate_academic_explanation(
                question,
                provider=provider,
            )
        except Exception:
            academic_answer = None

        if academic_answer:

            answer = combine_mixed_response(
                academic_answer,
                answer,
            )

            if status == "failed":
                status = "partial"

        else:

            answer += (
                "\n\n### Academic Explanation Unavailable"
                "\n\nThe academic provider could not complete "
                "the explanation. Any verified learning "
                "results above remain available."
            )

            if status == "success":
                status = "partial"

    return AgentResponse(
        answer=answer,
        provider=provider,
        status=status,
    )

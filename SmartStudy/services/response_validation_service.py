"""Defensive validation of academic and document responses."""

from agent.agent_response import AgentResponse


VALID_STATUSES = {"success", "partial", "failed"}


def failed_response(provider, mode, message=None):
    """Create a safe response that cannot enter learning history."""

    return AgentResponse(
        answer=(
            message
            or "SmartStudy could not generate a valid response. "
            "Please try again."
        ),
        provider=provider,
        status="failed",
        study_mode=mode,
    )


def is_valid_answer(answer):
    """Check whether a response contains usable text."""

    return (
        isinstance(answer, str)
        and bool(answer.strip())
        and answer.strip().casefold()
        != "no answer was generated."
    )


def is_valid_source(source):
    """Validate the essential document citation metadata."""

    if not isinstance(source, dict):
        return False

    file_id = source.get("file_id")
    filename = source.get("filename")
    page_number = source.get("page_number")

    return (
        isinstance(file_id, str)
        and bool(file_id.strip())
        and isinstance(filename, str)
        and bool(filename.strip())
        and type(page_number) is int
        and page_number >= 1
    )


def validate_general_response(response, provider):
    """Reject malformed general agent responses."""

    if not isinstance(response, AgentResponse):
        return failed_response(provider, "general")

    if (
        not isinstance(response.status, str)
        or response.status not in VALID_STATUSES
        or response.provider != provider
        or response.study_mode != "general"
        or not is_valid_answer(response.answer)
    ):
        return failed_response(provider, "general")

    return response


def validate_document_response(
    result,
    provider,
    mode,
    missing_queries=(),
    allowed_file_ids=None,
):
    """Validate a document-grounded response before UI delivery."""

    if not isinstance(result, dict):
        return failed_response(provider, mode)

    answer = result.get("answer")
    raw_sources = result.get("sources")

    # Maintain compatibility with existing response fixtures
    # that predate explicit grounding status.
    status = result.get("status", "success")

    if (
        not isinstance(status, str)
        or status not in VALID_STATUSES
    ):
        return failed_response(provider, mode)

    if status == "failed":
        return failed_response(
            provider,
            mode,
            answer if is_valid_answer(answer) else None,
        )

    if not is_valid_answer(answer):
        return failed_response(provider, mode)

    if not isinstance(raw_sources, (list, tuple)):
        return failed_response(provider, mode)

    if not raw_sources:
        return failed_response(
            provider,
            mode,
            "Unable to generate an answer supported "
            "by the selected documents.",
        )

    if not all(
        is_valid_source(source)
        for source in raw_sources
    ):
        return failed_response(
            provider,
            mode,
            "SmartStudy received invalid document citations. "
            "Please try again.",
        )

    # Prevent citations outside the selected document scope.
    if allowed_file_ids is not None:

        allowed_ids = frozenset(allowed_file_ids)

        if not allowed_ids or any(
            source["file_id"] not in allowed_ids
            for source in raw_sources
        ):
            return failed_response(
                provider,
                mode,
                "SmartStudy received citations outside "
                "the selected study materials. Please try again.",
            )

    return AgentResponse(
        answer=answer.strip(),
        provider=provider,
        status=(
            "partial"
            if status == "partial" or missing_queries
            else "success"
        ),
        sources=tuple(raw_sources),
        study_mode=mode,
    )
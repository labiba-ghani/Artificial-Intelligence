"""Route academic questions to the appropriate learning workflow."""

import logging

from agent import smartstudy_agent
from agent.agent_response import AgentResponse
from agent.error_handler import handle_provider_exception

from services import rag_answer_service
from services.contextual_question_service import (
    resolve_contextual_question,
    ContextResolutionError,
)
from services.library_retrieval_service import LibraryRetriever
from services.response_validation_service import (
    failed_response,
    validate_general_response,
    validate_document_response,
)


logger = logging.getLogger(__name__)


SUPPORTED_MODES = (
    "general",
    "active_book",
    "library",
)


def answer_question(
    question,
    provider="groq",
    mode="general",
    file_ids=None,
    context=(),
):
    """Answer general or document-grounded academic questions."""

    if provider not in ("groq", "ollama"):
        raise ValueError("Unsupported AI provider.")

    if mode not in SUPPORTED_MODES:
        raise ValueError("Unsupported study mode.")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    question = question.strip()

    selected_ids = []

    # Validate document selection before contacting an AI provider.
    if mode != "general":

        selected_ids = list(dict.fromkeys(file_ids or []))

        if not selected_ids:
            return failed_response(
                provider,
                mode,
                "Please select a saved book first.",
            )

        if mode == "active_book" and len(selected_ids) != 1:
            raise ValueError(
                "Active book mode requires exactly one book."
            )

    try:
        question = resolve_contextual_question(
            question=question,
            context=context,
            provider=provider,
        )

    except ContextResolutionError as exception:
        return failed_response(
            provider,
            mode,
            str(exception),
        )

    if mode == "general":

        try:
            response = smartstudy_agent.run_agent_with_status(
                question=question,
                provider=provider,
            )

            return validate_general_response(
                response,
                provider,
            )

        except Exception as exception:
            return failed_response(
                provider,
                mode,
                handle_provider_exception(
                    provider,
                    exception,
                ),
            )

    try:
        retriever = LibraryRetriever(selected_ids)

    except Exception as exception:

        logger.error(
            "Document retrieval initialization failed: %s",
            type(exception).__name__,
        )

        return failed_response(
            provider,
            mode,
            "SmartStudy could not access the selected documents. "
            "Please check your book selection and try again.",
        )

    try:
        result = rag_answer_service.answer_from_document(
            question=question,
            retriever=retriever,
            provider=provider,
        )

        return validate_document_response(
            result=result,
            provider=provider,
            mode=mode,
            missing_queries=retriever.missing_queries,
            allowed_file_ids=selected_ids,
        )

    except Exception as exception:

        return failed_response(
            provider,
            mode,
            handle_provider_exception(
                provider,
                exception,
            ),
        )
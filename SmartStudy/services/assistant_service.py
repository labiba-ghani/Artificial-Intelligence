"""Route academic questions to the appropriate learning workflow."""

from agent import smartstudy_agent
from agent.agent_response import AgentResponse

from services import rag_answer_service
from services.contextual_question_service import (
    resolve_contextual_question,
    ContextResolutionError,
)
from services.library_retrieval_service import LibraryRetriever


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

    try:
        question = resolve_contextual_question(
            question=question,
            context=context,
            provider=provider,
        )

    except ContextResolutionError as exception:
        return AgentResponse(
            answer=str(exception),
            provider=provider,
            status="failed",
            study_mode=mode,
        )

    if mode == "general":
        return smartstudy_agent.run_agent_with_status(
            question=question,
            provider=provider,
        )

    selected_ids = list(dict.fromkeys(file_ids or []))

    if not selected_ids:
        return AgentResponse(
            answer="Please select a saved book first.",
            provider=provider,
            status="failed",
            study_mode=mode,
        )

    if mode == "active_book" and len(selected_ids) != 1:
        raise ValueError(
            "Active book mode requires exactly one book."
        )

    retriever = LibraryRetriever(selected_ids)

    result = rag_answer_service.answer_from_document(
        question=question,
        retriever=retriever,
        provider=provider,
    )

    sources = tuple(result["sources"])

    answer = result["answer"]

    grounding_status = result.get("status")

    if (
        grounding_status == "failed"
        or not sources
        or not isinstance(answer, str)
        or not answer.strip()
        or answer == "No answer was generated."
    ):
        return AgentResponse(
            answer=(
                answer
                if isinstance(answer, str) and answer.strip()
                else "Unable to generate a grounded answer."
            ),
            provider=provider,
            status="failed",
            sources=sources,
            study_mode=mode,
        )

    return AgentResponse(
        answer=answer,
        provider=provider,
        status=(
            "partial"
            if (
                grounding_status == "partial"
                or retriever.missing_queries
            )
            else "success"
        ),
        sources=sources,
        study_mode=mode,
    )

"""Academic conversational interface for SmartStudy."""

import streamlit as st

from agent import smartstudy_agent
from services import memory_service, assistant_service

from services.response_validation_service import (
    validate_general_response,
)
from services.conversation_context_service import (
    collect_recent_context,
    is_contextual_followup,
)

from ui.components.assistant_study_mode import (
    render_study_mode,
)

from ui.components.chat import (
    render_agent_response,
    render_assistant_header,
    render_composer,
    render_question,
    render_suggested_prompts,
    render_thinking_state,
)

from ui.session import (
    clear_assistant_state,
    get_provider,
)

from ui.theme import load_stylesheet

from ui.revision_navigation import (
    consume_revision_request,
    build_revision_prompt,
)


CONVERSATION_KEY = "assistant_conversation"


def initialize_conversation() -> None:
    """Preserve an existing response when upgrading the interface."""

    if CONVERSATION_KEY in st.session_state:
        return

    conversation = []

    response = st.session_state.get("general_response")
    question = st.session_state.get(
        "assistant_submitted_question"
    )

    if response is not None and question:
        conversation.append({
            "question": question,
            "response": response,
            "error": None,
            "history_save_failed": st.session_state.get(
                "assistant_history_save_failed", False
            ),
        })

    st.session_state[CONVERSATION_KEY] = conversation


def select_prompt(question: str) -> None:
    """Populate the composer without calling the AI."""

    st.session_state["assistant_pending_prompt"] = question


def request_clear_chat() -> None:
    """Request confirmation before clearing the conversation."""

    st.session_state["assistant_clear_requested"] = True


def cancel_clear_chat() -> None:
    """Keep the existing conversation."""

    st.session_state.pop(
        "assistant_clear_requested", None
    )


def confirm_clear_chat() -> None:
    """Clear temporary chat state without deleting learning history."""

    clear_assistant_state(st.session_state)


def process_question(
    question: str,
    mode: str = "general",
    file_ids=None,
) -> None:
    """Process one question and append its result."""

    question = question.strip()

    if not question:
        st.warning("Please enter a question first.")
        return

    initialize_conversation()

    context = collect_recent_context(
        st.session_state[CONVERSATION_KEY],
        mode=mode,
        file_ids=file_ids,
    )

    entry = {
        "question": question,
        "mode": mode,
        "file_ids": list(file_ids or []),
        "response": None,
        "error": None,
        "history_save_failed": False,
    }

    # Maintain compatibility with existing latest-response state.
    st.session_state.pop("general_response", None)
    st.session_state.pop("general_answer", None)
    st.session_state.pop("assistant_submitted_question", None)
    st.session_state.pop("assistant_history_save_failed", None)

    loading = st.empty()

    try:
        with loading.container():
            render_thinking_state()

            with st.spinner("SmartStudy is thinking..."):
                if is_contextual_followup(question):
                    response = assistant_service.answer_question(
                        question=question,
                        provider=get_provider(st.session_state),
                        mode=mode,
                        file_ids=file_ids,
                        context=context,
                    )

                elif mode == "general":
                    provider = get_provider(st.session_state)

                    response = smartstudy_agent.run_agent_with_status(
                        question=question,
                        provider=provider,
                    )

                    response = validate_general_response(
                        response,
                        provider,
                    )

                else:
                    response = assistant_service.answer_question(
                        question=question,
                        provider=get_provider(st.session_state),
                        mode=mode,
                        file_ids=file_ids,
                    )

        entry["response"] = response

        st.session_state["general_response"] = response
        st.session_state["assistant_submitted_question"] = question

    except Exception:
        entry["error"] = (
            "Something went wrong while processing "
            "your question. Please try again."
        )

    else:
        if response.can_save_history:
            try:
                memory_service.record_learning_activity(
                    interaction_type=(
                        "general_question"
                        if mode == "general"
                        else "document_question"
                    ),
                    topic=question,
                    content=response.answer,
                )

            except Exception:
                entry["history_save_failed"] = True

                st.session_state[
                    "assistant_history_save_failed"
                ] = True

    finally:
        loading.empty()

    st.session_state[CONVERSATION_KEY] = [
        *st.session_state[CONVERSATION_KEY],
        entry,
    ]


def render_conversation() -> None:
    """Display every question and response in chronological order."""

    for index, entry in enumerate(
        st.session_state.get(CONVERSATION_KEY, [])
    ):
        with st.container(
            key=f"ss_chat_turn_{index}"
        ):
            render_question(entry["question"])

            if entry["response"] is not None:
                render_agent_response(
                    entry["response"],
                    index=index,
                )

            if entry["error"]:
                st.error(entry["error"])

            if entry["history_save_failed"]:
                st.warning(
                    "Your answer was generated, but "
                    "could not be saved to learning history."
                )


def render_chat_controls() -> None:
    """Render conversation controls and clear confirmation."""

    conversation = st.session_state.get(
        CONVERSATION_KEY, []
    )

    if not conversation:
        return

    left, right = st.columns([3, 1])

    with left:
        st.subheader("Your conversation")

        count = len(conversation)

        st.caption(
            f"{count} "
            f"{'question' if count == 1 else 'questions'}"
            " in this session"
        )

    with right:
        st.button(
            "Clear Chat",
            key="assistant_clear_chat",
            icon=":material/delete:",
            on_click=request_clear_chat,
            use_container_width=True,
        )

    if st.session_state.get("assistant_clear_requested"):

        st.warning(
            "Clear this conversation? Successfully saved "
            "interactions will remain in Learning History. "
            "Unsaved messages will be removed."
        )

        confirm, cancel = st.columns(2)

        with confirm:
            st.button(
                "Yes, clear chat",
                key="assistant_confirm_clear",
                on_click=confirm_clear_chat,
                use_container_width=True,
            )

        with cancel:
            st.button(
                "Cancel",
                key="assistant_cancel_clear",
                on_click=cancel_clear_chat,
                use_container_width=True,
            )


def render() -> None:
    """Render the continuous academic assistant."""

    load_stylesheet("assistant.css")
    initialize_conversation()

    revision_request = consume_revision_request(
        st.session_state,
        "assistant",
    )

    if revision_request is not None:
        select_prompt(
            build_revision_prompt(
                revision_request["topic"]
            )
        )

    with st.container(key="ss_assistant_page"):

        render_assistant_header(
            get_provider(st.session_state)
        )

        mode, file_ids = render_study_mode()

        if (
            mode == "general"
            and not st.session_state[CONVERSATION_KEY]
        ):
            render_suggested_prompts(select_prompt)

        if revision_request is not None:
            st.info(
                "Your revision prompt is ready. "
                "You can edit it before submitting."
            )

        controls = st.container()
        conversation = st.container()

        question, submitted = render_composer()

        if submitted:
            with conversation:
                if mode != "general" and not file_ids:
                    st.warning(
                        "Please select a saved book first."
                    )
                else:
                    process_question(
                        question,
                        mode=mode,
                        file_ids=file_ids,
                    )

        with controls:
            render_chat_controls()

        with conversation:
            render_conversation()


if __name__ == "__main__":
    render()

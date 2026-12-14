"""Academic conversational interface for SmartStudy."""

import streamlit as st

from agent import smartstudy_agent
from services import memory_service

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


def select_prompt(question: str) -> None:
    """Populate the composer without automatically calling the AI."""

    st.session_state["assistant_question"] = question


def process_question(question: str) -> None:
    """Execute the existing assistant workflow."""

    question = question.strip()

    if not question:
        st.warning("Please enter a question first.")
        return

    clear_assistant_state(st.session_state)

    st.session_state.pop("assistant_submitted_question", None)
    st.session_state.pop("assistant_history_save_failed", None)

    loading = st.empty()

    try:
        with loading.container():

            render_thinking_state()

            with st.spinner("SmartStudy is thinking..."):

                response = smartstudy_agent.run_agent_with_status(
                    question=question,
                    provider=get_provider(st.session_state),
                )

        st.session_state["general_response"] = response

        st.session_state[
            "assistant_submitted_question"
        ] = question

    except Exception as error:

        st.error(
            "Something went wrong while processing "
            "your question."
        )

        st.caption(
            f"Technical details: {type(error).__name__}"
        )

    else:

        if response.can_save_history:

            try:
                memory_service.record_learning_activity(
                    interaction_type="general_question",
                    topic=question,
                    content=response.answer,
                )

            except Exception:
                st.session_state[
                    "assistant_history_save_failed"
                ] = True

    finally:
        loading.empty()


def render_conversation() -> None:
    """Display the latest submitted question and response."""

    response = st.session_state.get("general_response")

    if response is None:
        return

    question = st.session_state.get(
        "assistant_submitted_question"
    )

    if question:
        render_question(question)

    render_agent_response(response)

    if st.session_state.get("assistant_history_save_failed"):

        st.warning(
            "Your answer was generated, but "
            "could not be saved to learning history."
        )


def render() -> None:
    """Render the redesigned AI assistant page."""

    load_stylesheet("assistant.css")

    revision_request = consume_revision_request(
        st.session_state,
        "assistant",
    )

    if revision_request is not None:
        st.session_state["assistant_question"] = (
            build_revision_prompt(
                revision_request["topic"]
            )
        )

    with st.container(key="ss_assistant_page"):

        render_assistant_header(
            get_provider(st.session_state)
        )

        if "general_response" not in st.session_state:
            render_suggested_prompts(select_prompt)

        if revision_request is not None:
            st.info(
                "Your revision prompt is ready. "
                "You can edit it before submitting."
            )

        conversation = st.container()

        question, submitted = render_composer()

        if submitted:

            with conversation:
                process_question(question)

        with conversation:
            render_conversation()


if __name__ == "__main__":
    render()
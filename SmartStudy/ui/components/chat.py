from ui.components.math_formatting import format_math_markdown
"""Reusable conversational interface components for SmartStudy."""

from html import escape

import streamlit as st

from agent.agent_response import AgentResponse
from ui.components.artwork import artwork_html


SUGGESTED_PROMPTS = (
    (
        "Understand a topic",
        "Explain a difficult concept.",
        "Explain a topic using simple examples.",
        "books",
        "blue",
    ),
    (
        "Explore my progress",
        "Discover how your learning is going.",
        "Analyze my learning progress.",
        "journal",
        "green",
    ),
    (
        "Find revision priorities",
        "Discover what needs more attention.",
        "Which topics should I revise first?",
        "stationery",
        "blush",
    ),
    (
        "Plan my studies",
        "Make time for meaningful learning.",
        "Create a personalized study plan.",
        "planner",
        "neutral",
    ),
)


def render_assistant_header(provider: str) -> None:
    """Render the academic assistant welcome banner."""

    with st.container(key="ss_assistant_header"):

        st.html(
            f"""
            <div class="ss-assistant-hero">
                <div class="ss-assistant-hero-copy">
                    <div class="ss-assistant-eyebrow">
                        YOUR PERSONAL STUDY COMPANION
                    </div>
                    <div class="ss-assistant-note">
                        Let's discover something new.
                    </div>
                    <h1>A little curiosity goes a long way.</h1>
                    <p>
                        Explore ideas, understand difficult topics
                        and discover your next learning step.
                    </p>
                </div>
                <div class="ss-assistant-hero-art">
                    {artwork_html("mascot", "waiting", width=150)}
                </div>
            </div>
            """
        )

        left, right = st.columns([3, 1])

        with left:
            st.caption(
                f"Active AI provider: {provider.capitalize()}"
            )

        with right:
            st.page_link(
                "ui/pages/settings.py",
                label="Settings",
                icon=":material/settings:",
            )


def render_suggested_prompts(on_select) -> None:
    """Render interactive learning shortcuts."""

    st.html(
        """
        <div class="ss-assistant-section">
            <h2>Where shall we begin?</h2>
            <p>Every question is a little discovery.</p>
        </div>
        """
    )

    columns = st.columns(4)

    for index, prompt in enumerate(SUGGESTED_PROMPTS):

        title, description, question, artwork, accent = prompt

        with columns[index]:

            with st.container(
                key=f"ss_prompt_{accent}"
            ):

                st.html(
                    f"""
                    <div class="ss-prompt-content">
                        {artwork_html(
                            "illustrations",
                            artwork,
                            width=80,
                        )}
                        <p>{escape(description)}</p>
                    </div>
                    """
                )

                st.button(
                    title,
                    key=f"assistant_prompt_{index}",
                    on_click=on_select,
                    args=(question,),
                    use_container_width=True,
                )


def render_question(question: str) -> None:
    """Render the student's question safely."""

    st.html(
        f"""
        <div class="ss-question-row">
            <div class="ss-question-bubble">
                <div class="ss-question-label">You</div>
                <div class="ss-question-text">{escape(question)}</div>
            </div>
        </div>
        """
    )


def render_thinking_state() -> None:
    """Display Scribble while the agent processes a question."""

    st.html(
        f"""
        <div class="ss-thinking-state">
            {artwork_html("mascot", "thinking", width=76)}
            <div>
                <strong>Scribble is thinking...</strong>
                <p>Finding a helpful way to explain things.</p>
            </div>
        </div>
        """
    )


def render_agent_response(
    response: AgentResponse,
    index: int = 0,
) -> None:
    """Render structured responses without changing their content."""

    with st.container(key=f"ss_assistant_response_{index}"):

        st.html(
            f"""
            <div class="ss-response-heading">
                {artwork_html("mascot", "studying", width=58)}
                <div>
                    <div class="ss-response-name">
                        Scribble
                    </div>
                    <div class="ss-response-subtitle">
                        SmartStudy AI Assistant
                    </div>
                </div>
            </div>
            """
        )

        st.caption(
            f"AI Provider: {response.provider.capitalize()}"
        )

        if response.status == "failed":
            st.error(response.answer)
            return

        if response.status == "partial":
            st.warning(
                "The workflow was partially completed. "
                "Available learning results are shown below."
            )

        st.markdown(
            format_math_markdown(response.answer),
            unsafe_allow_html=False,
        )

        study_mode = getattr(
            response,
            "study_mode",
            "general",
        )

        sources = getattr(response, "sources", ())

        if study_mode != "general":

            st.caption(
                "Study mode: "
                + (
                    "Active Book"
                    if study_mode == "active_book"
                    else "Bookshelf"
                )
            )

        if sources:

            with st.expander(
                f"Retrieved Sources ({len(sources)})"
            ):

                for index, source in enumerate(
                    sources, 1
                ):

                    st.text(
                        f"Source {index}: "
                        f"{source.get('filename', 'Active document')}"
                    )

                    st.caption(
                        f"PDF page {source['page_number']} | "
                        f"Chunk {source['chunk_id']}"
                    )

                    st.caption(
                        "Retrieval similarity: "
                        f"{source['score']:.1%}"
                    )

                    if index < len(sources):
                        st.divider()

                st.caption(
                    "These passages were retrieved as supporting "
                    "context. Similarity is not an accuracy score."
                )


def render_composer() -> tuple[str, bool]:
    """Support keyboard and button-based chat submission."""

    with st.container(key="ss_assistant_composer"):

        pending_prompt = st.session_state.pop(
            "assistant_pending_prompt", None
        )

        if pending_prompt is not None:
            st.session_state["assistant_question"] = pending_prompt

            st.session_state[
                "assistant_last_prefilled_prompt"
            ] = pending_prompt

        question = st.chat_input(
            "Ask SmartStudy anything...",
            key="assistant_question",
        )

        st.caption(
            "Enter to send | Shift + Enter for a new line"
        )

    return question or "", question is not None

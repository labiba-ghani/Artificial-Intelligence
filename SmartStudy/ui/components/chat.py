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
                        <h3>{escape(title)}</h3>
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
                <div class="ss-question-text">
                    {escape(question)}
                </div>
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


def render_agent_response(response: AgentResponse) -> None:
    """Render structured responses without changing their content."""

    with st.container(key="ss_assistant_response"):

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
            response.answer,
            unsafe_allow_html=False,
        )


def render_composer() -> tuple[str, bool]:
    """Render the question input and submission controls."""

    with st.container(key="ss_assistant_composer"):

        question = st.text_area(
            "What would you like to learn?",
            placeholder=(
                "Ask a question, explore a topic, "
                "or discover your next learning step..."
            ),
            key="assistant_question",
            height=110,
        )

        left, right = st.columns([3, 2])

        with left:
            st.html(
                """
                <div class="ss-composer-note">
                    Small questions lead to big discoveries.
                </div>
                """
            )

        with right:
            submitted = st.button(
                "Ask SmartStudy",
                type="primary",
                use_container_width=True,
                icon=":material/arrow_forward:",
            )

    return question, submitted
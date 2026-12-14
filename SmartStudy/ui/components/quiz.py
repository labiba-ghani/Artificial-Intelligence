"""Reusable presentation components for the Practice Notebook."""

from html import escape

import streamlit as st

from ui.components.artwork import artwork_html


def render_quiz_header() -> None:
    """Render the illustrated notebook banner."""

    st.html(
        f"""
        <section class="ss-quiz-hero">
            <div class="ss-quiz-hero-copy">
                <div class="ss-quiz-eyebrow">
                    YOUR PRACTICE NOTEBOOK
                </div>
                <div class="ss-quiz-handwritten">
                    Progress, not perfection.
                </div>
                <h1>A little better every day.</h1>
                <p>
                    Challenge yourself, discover what you know
                    and grow with every question.
                </p>
            </div>
            {artwork_html("illustrations", "journal", width=150)}
        </section>
        """
    )


def render_quiz_empty_state() -> None:
    """Guide learners towards uploading study material."""

    with st.container(key="ss_quiz_empty"):

        st.html(
            f"""
            <div class="ss-quiz-empty-content">
                {artwork_html("mascot", "waiting", width=115)}
                <h2>Your notebook is waiting.</h2>
                <p>
                    Add your lecture notes to begin
                    a personalized practice session.
                </p>
            </div>
            """
        )

        st.info(
            "Upload a readable PDF in Study Documents "
            "before generating a quiz."
        )

        st.page_link(
            "ui/pages/documents.py",
            label="Open Study Documents",
            icon=":material/menu_book:",
        )


def render_quiz_setup(
    filename: str,
    provider: str,
) -> tuple[str, bool]:
    """Render the quiz generation controls."""

    with st.container(key="ss_quiz_setup"):

        st.html(
            f"""
            <div class="ss-quiz-document">
                {artwork_html("illustrations", "books", width=76)}
                <div>
                    <div class="ss-quiz-eyebrow">
                        YOUR STUDY MATERIAL
                    </div>
                    <h3>{escape(filename)}</h3>
                    <p>Adaptive practice enabled</p>
                </div>
            </div>
            """
        )

        st.caption("Active document: " + filename)
        st.caption(f"Active AI provider: {provider.capitalize()}")

        topic = st.text_input(
            "Enter a topic from your lecture notes:",
            placeholder="Example: database normalization",
            key="quiz_topic",
        )

        left, right = st.columns([3, 2])

        with left:
            st.html(
                """
                <div class="ss-quiz-handwritten">
                    Small steps build lasting knowledge.
                </div>
                """
            )

        with right:
            submitted = st.button(
                "Generate Quiz",
                type="primary",
                icon=":material/auto_awesome:",
                width="stretch",
            )

    return topic, submitted


def render_quiz_thinking() -> None:
    """Display friendly quiz generation feedback."""

    st.html(
        f"""
        <div class="ss-quiz-thinking">
            {artwork_html("mascot", "thinking", width=76)}
            <div>
                <strong>Scribble is preparing your practice.</strong>
                <p>Finding a question from your lecture notes...</p>
            </div>
        </div>
        """
    )


def render_question_heading(
    topic: str,
    difficulty: str | None,
    locked: bool,
) -> None:
    """Display question metadata without exposing answers."""

    safe_topic = escape(topic)

    difficulty_label = (
        escape(difficulty.capitalize())
        if difficulty
        else "Adaptive"
    )

    status = "Answer submitted" if locked else "Ready to practise"

    st.html(
        f"""
        <div class="ss-quiz-question-heading">
            <div>
                <div class="ss-quiz-eyebrow">
                    YOUR PRACTICE QUESTION
                </div>
                <h3>{safe_topic}</h3>
            </div>
            <div class="ss-quiz-difficulty">
                {difficulty_label} difficulty
            </div>
        </div>
        <div class="ss-quiz-status">{status}</div>
        """
    )


def render_result_artwork(is_correct: bool) -> None:
    """Present encouraging feedback after evaluation."""

    pose = "celebrating" if is_correct else "studying"

    title = (
        "Beautiful work!"
        if is_correct
        else "Keep growing!"
    )

    description = (
        "Another little victory in your learning journey."
        if is_correct
        else "Every mistake is an opportunity to understand more."
    )

    accent = "correct" if is_correct else "incorrect"

    st.html(
        f"""
        <div class="ss-quiz-result ss-quiz-result-{accent}">
            {artwork_html("mascot", pose, width=95)}
            <div>
                <h2>{title}</h2>
                <p>{description}</p>
            </div>
        </div>
        """
    )


def render_quiz_idle() -> None:
    """Display the notebook before a question is generated."""

    st.html(
        f"""
        <div class="ss-quiz-idle">
            {artwork_html("illustrations", "stationery", width=105)}
            <h3>Ready when you are.</h3>
            <p>Choose a topic above to begin your practice.</p>
        </div>
        """
    )

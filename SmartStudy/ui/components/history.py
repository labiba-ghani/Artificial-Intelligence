"""Presentation components for the Learning Scrapbook."""

from html import escape

import streamlit as st

from ui.components.artwork import artwork_html
from ui.components.session_history import format_session_date


ACTIVITY_STYLES = {
    "general_question": ("AI Assistant", "assistant", "AI"),
    "document_question": ("Study Documents", "document", "DOC"),
    "quiz": ("Quiz practice", "quiz", "Q"),
}

QUIZ_MODE_LABELS = {
    "legacy": "Legacy quiz",
    "quick": "Quick Practice",
    "session": "Practice Session",
}


def get_result_label(record):
    """Return an accurate label for a saved quiz result."""

    if record["interaction_type"] != "quiz":
        return None

    score = record.get("score")

    if score == 1:
        return "Correct answer"

    if score == 0:
        return "Incorrect answer"

    return "Score unavailable"


def render_history_header():
    artwork = artwork_html(
        "illustrations", "journal", width=155
    )

    st.html(f"""
        <section class="ss-scrapbook-hero">
            <div>
                <div class="ss-scrapbook-eyebrow">
                    EVERY LITTLE DISCOVERY MATTERS
                </div>
                <h1>Your Learning Scrapbook</h1>
                <p>
                    Revisit your questions, discoveries and quiz
                    results. See how far you have come.
                </p>
                <div class="ss-scrapbook-handwritten">
                    Every page tells a story.
                </div>
            </div>
            {artwork}
        </section>
    """)


def render_history_summary(counts):
    cards = (
        ("AI Questions", counts.get("general_question", 0), "assistant"),
        ("Document Q&A", counts.get("document_question", 0), "document"),
        ("Quiz Answers", counts.get("quiz", 0), "quiz"),
    )

    content = "".join(
        f"""
        <article class="ss-scrapbook-stat ss-scrapbook-{style}">
            <div>{label}</div>
            <strong>{int(value)}</strong>
        </article>
        """
        for label, value, style in cards
    )

    st.html(
        '<div class="ss-scrapbook-summary">'
        + content
        + "</div>"
    )


def render_history_card(record):
    label, style, symbol = ACTIVITY_STYLES.get(
        record["interaction_type"],
        ("Learning activity", "other", "L"),
    )

    topic = escape(record["topic"])
    timestamp = escape(
        format_session_date(record.get("created_at"))
    )

    result = get_result_label(record)
    result_html = ""
    metadata = ""

    if record["interaction_type"] == "quiz":
        mode = record.get("quiz_mode") or "legacy"
        mode_label = QUIZ_MODE_LABELS.get(mode, "Unknown quiz mode")

        details = [mode_label]

        if record.get("practice_session_id") is not None:
            details.append(
                f"Session #{int(record['practice_session_id'])}"
            )

        if record.get("question_number") is not None:
            details.append(
                f"Question {int(record['question_number'])}"
            )

        metadata = (
            '<div class="ss-scrapbook-meta">'
            + escape(" | ".join(details))
            + "</div>"
        )

        result_style = (
            "correct" if record.get("score") == 1
            else "incorrect" if record.get("score") == 0
            else "unknown"
        )

        result_html = (
            f'<span class="ss-scrapbook-result '
            f'ss-scrapbook-{result_style}">'
            f'{escape(result)}</span>'
        )

    with st.container(border=True):
        st.html(f"""
            <article class="ss-scrapbook-entry ss-scrapbook-{style}">
                <div class="ss-scrapbook-symbol">{symbol}</div>
                <div class="ss-scrapbook-entry-body">
                    <div class="ss-scrapbook-type">{label}</div>
                    <h3>{topic}</h3>
                    <div class="ss-scrapbook-meta">{timestamp}</div>
                    {metadata}
                    {result_html}
                </div>
            </article>
        """)

        detail_label = (
            "View saved quiz result"
            if record["interaction_type"] == "quiz"
            else "View saved answer"
        )

        with st.expander(detail_label):
            content = escape(record["content"])

            st.html(
                '<div class="ss-scrapbook-content">'
                + content
                + "</div>"
            )

            if record["interaction_type"] == "quiz":
                if record.get("score") in (0, 1):
                    st.caption(
                        f"Recorded score: {record['score']} / 1"
                    )
                else:
                    st.caption("No valid score was recorded.")


def render_empty_state(filtered=False):
    artwork = artwork_html(
        "mascot", "waiting", width=120
    )

    if filtered:
        title = "No matching scrapbook entries"
        description = (
            "Try another search or change your activity filters."
        )
    else:
        title = "Your scrapbook is waiting for its first page"
        description = (
            "Ask SmartStudy a question, explore your documents "
            "or complete a quiz to begin your learning story."
        )

    st.html(f"""
        <section class="ss-scrapbook-empty">
            {artwork}
            <h3>{title}</h3>
            <p>{description}</p>
        </section>
    """)


def render_scrapbook_note():
    artwork = artwork_html(
        "mascot", "celebrating", width=75
    )

    st.html(f"""
        <section class="ss-scrapbook-note">
            {artwork}
            <div>
                <div class="ss-scrapbook-handwritten">
                    Look how much you have learned!
                </div>
                <p>
                    Every question and every attempt is another
                    step forward in your learning journey.
                </p>
            </div>
        </section>
    """)

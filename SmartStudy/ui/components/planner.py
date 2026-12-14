"""Reusable presentation components for the Study Diary."""

from html import escape

import streamlit as st

from ui.components.artwork import artwork_html


CLASSIFICATION_STYLES = {
    "Weak": ("high", "Priority revision"),
    "Developing": ("medium", "Keep practising"),
    "Strong": ("low", "Maintain knowledge"),
    "Insufficient Data": ("limited", "More practice needed"),
}


def summarize_schedule(schedule):
    """Calculate display statistics without modifying the schedule."""

    sessions = [
        session
        for day in schedule
        for session in day["sessions"]
    ]

    return {
        "days": len(schedule),
        "minutes": sum(day["total_minutes"] for day in schedule),
        "sessions": len(sessions),
        "topics": len({session["topic"] for session in sessions}),
    }


def render_planner_header():
    """Render the illustrated Study Diary header."""

    artwork = artwork_html(
        "illustrations", "planner", width=150
    )

    st.html(f"""
        <section class="ss-diary-hero">
            <div>
                <div class="ss-diary-eyebrow">
                    MAKE TIME FOR YOUR GROWTH
                </div>
                <h1>Your Study Diary</h1>
                <p>
                    Create a personalized study schedule based
                    on your learning progress and available time.
                </p>
                <div class="ss-diary-handwritten">
                    One chapter at a time.
                </div>
            </div>
            {artwork}
        </section>
    """)


def render_schedule_summary(schedule):
    """Display the actual generated study allocation."""

    summary = summarize_schedule(schedule)

    cards = (
        ("Study Days", summary["days"]),
        ("Total Hours", f'{summary["minutes"] / 60:.1f}'),
        ("Total Minutes", summary["minutes"]),
        ("Learning Topics", summary["topics"]),
    )

    content = "".join(
        f"""
        <article class="ss-diary-stat">
            <div>{label}</div>
            <strong>{value}</strong>
        </article>
        """
        for label, value in cards
    )

    st.html(
        '<div class="ss-diary-summary">'
        + content
        + "</div>"
    )


def render_study_session(session):
    """Render a study activity using its original classification."""

    classification = session["classification"]

    style, label = CLASSIFICATION_STYLES.get(
        classification,
        ("limited", classification),
    )

    topic = escape(session["topic"].title())
    activity = escape(session["activity"])
    label = escape(label)
    classification = escape(classification)
    duration = int(session["duration_minutes"])

    unit = "minute" if duration == 1 else "minutes"

    st.html(f"""
        <article class="ss-diary-session ss-diary-{style}">
            <div class="ss-diary-session-heading">
                <h3>{topic}</h3>
                <span class="ss-diary-priority">{label}</span>
            </div>
            <div class="ss-diary-session-meta">
                {duration} {unit} &middot; {classification}
            </div>
            <p>{activity}</p>
        </article>
    """)


def render_daily_chapters(schedule):
    """Render expandable daily study chapters."""

    st.subheader("Your daily chapters")

    st.caption(
        "Open each day to explore your recommended study activities."
    )

    for day in schedule:
        minutes = day["total_minutes"]
        sessions = day["sessions"]
        unit = "minute" if minutes == 1 else "minutes"

        with st.expander(
            f"Day {day['day']:02d} - {minutes} {unit}",
            expanded=(day["day"] == 1),
        ):
            if not sessions:
                st.info("No study activities scheduled for this day.")
                continue

            for session in sessions:
                render_study_session(session)


def render_empty_state(generated=False):
    """Display a friendly planner empty state."""

    artwork = artwork_html(
        "mascot", "waiting", width=120
    )

    if generated:
        title = "Your diary needs a few learning chapters"
        description = (
            "No study topics are available yet. Complete some "
            "quizzes to generate a personalized study plan."
        )
    else:
        title = "A fresh page awaits"
        description = (
            "Choose your available study time and generate "
            "a personalized plan to begin."
        )

    st.html(f"""
        <section class="ss-diary-empty">
            {artwork}
            <h3>{title}</h3>
            <p>{description}</p>
        </section>
    """)


def render_planner_note():
    """Render an encouraging note from Scribble."""

    artwork = artwork_html(
        "mascot", "studying", width=75
    )

    st.html(f"""
        <section class="ss-diary-note">
            {artwork}
            <div>
                <div class="ss-diary-handwritten">
                    A little note from Scribble
                </div>
                <p>
                    Make time for learning, but remember to rest.
                    Consistency matters more than perfection.
                </p>
            </div>
        </section>
    """)

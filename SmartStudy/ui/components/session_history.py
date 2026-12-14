"""Presentation components for persistent practice session history."""

from datetime import datetime

import streamlit as st


STATUS_OPTIONS = (
    "All",
    "Completed",
    "Abandoned",
    "Active",
)


def filter_sessions(sessions, status="All", query=""):
    """Filter session history by status and topic."""

    if status not in STATUS_OPTIONS:
        raise ValueError("Unsupported session status filter.")

    normalized_query = query.strip().casefold()

    selected = [
        session for session in sessions
        if (
            status == "All"
            or session["status"] == status.casefold()
        )
        and normalized_query in session["topic"].casefold()
    ]

    return sorted(
        selected,
        key=lambda session: session["id"],
        reverse=True,
    )


def format_session_date(value):
    """Format a stored UTC database timestamp."""

    if not value:
        return "Not recorded"

    try:
        timestamp = datetime.fromisoformat(value)

        return timestamp.strftime(
            "%d %B %Y, %H:%M UTC"
        )

    except (ValueError, TypeError):
        return "Date unavailable"


def render_session_card(session):
    """Display a persisted practice session."""

    with st.container(border=True):
        left, right = st.columns([3, 1])

        with left:
            st.text(session["topic"])

            st.caption(
                f"Session #{session['id']} | "
                f"{session['total_questions']} questions"
            )

            st.caption(
                format_session_date(
                    session.get("created_at")
                )
            )

        with right:
            status = session["status"]

            if status == "completed":
                st.success("Completed")

            elif status == "abandoned":
                st.warning("Abandoned")

            else:
                st.info("Active")

        st.progress(
            session["completion"] / 100
        )

        columns = st.columns(3)

        columns[0].metric(
            "Answered",
            f"{session['answered']}/"
            f"{session['total_questions']}",
        )

        columns[1].metric(
            "Correct",
            session["correct"],
        )

        columns[2].metric(
            "Accuracy",
            (
                f"{session['accuracy']:.2f}%"
                if session["answered"]
                else "Not attempted"
            ),
        )

        if session["status"] == "completed":
            st.caption(
                "Completed: "
                + format_session_date(
                    session.get("completed_at")
                )
            )

        elif session["status"] == "abandoned":
            st.caption(
                "Previously saved answers remain "
                "included in your learning analytics."
            )

        else:
            st.caption(
                "This session has not been marked "
                "completed or abandoned."
            )


def render_session_history(sessions):
    """Render the searchable practice diary."""

    with st.container(
        key="ss_analytics_diary",
        border=True,
    ):
        st.subheader("Your Practice Diary")

        st.caption(
            "A little progress every day adds up."
        )

        if not sessions:
            st.info(
                "Your practice diary is waiting for its "
                "first entry. Start a Practice Session "
                "in the Quiz Center."
            )
            return

        status = st.segmented_control(
            "Filter session history",
            options=STATUS_OPTIONS,
            default="All",
            key="analytics_session_status",
            selection_mode="single",
            width="stretch",
        )

        query = st.text_input(
            "Search session topics",
            placeholder="Find a practice session...",
            key="analytics_session_search",
        )

        selected = filter_sessions(
            sessions,
            status or "All",
            query,
        )

        st.caption(
            f"Showing {len(selected)} "
            f"of {len(sessions)} sessions"
        )

        if not selected:
            st.info(
                "No practice sessions match "
                "your selected filters."
            )
            return

        page_size = 10

        page_count = (
            len(selected) + page_size - 1
        ) // page_size

        page = 1

        if page_count > 1:
            page = st.selectbox(
                "Diary page",
                options=list(range(1, page_count + 1)),
                key="analytics_diary_page",
            )

        start = (page - 1) * page_size

        for session in selected[start:start + page_size]:
            render_session_card(session)

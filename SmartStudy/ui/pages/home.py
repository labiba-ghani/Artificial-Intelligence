
"""SmartStudy home dashboard."""

import streamlit as st

from services import (
    analytics_service,
    memory_service,
    recommendation_service,
)

from ui.session import get_provider


def render_overview() -> None:
    """Display the student's overall learning progress."""

    try:

        activity = (
            analytics_service.get_learning_activity_summary()
        )

        performance = (
            analytics_service.get_quiz_performance_summary()
        )

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Learning Activities",
            activity["total_interactions"],
        )

        col2.metric(
            "Completed Quizzes",
            performance["total_quizzes"],
        )

        col3.metric(
            "Quiz Accuracy",
            f"{performance['accuracy']:.2f}%",
        )

    except Exception:

        st.warning(
            "Your learning overview is temporarily unavailable."
        )


def render_recent_activity() -> None:
    """Display the most recent learning interactions."""

    st.subheader("Recent Learning Activity")

    try:

        history = (
            memory_service.retrieve_learning_history(
                limit=5
            )
        )

        if not history:

            st.info(
                "Your learning journey starts here. "
                "Ask a question or complete your first quiz."
            )

            return

        labels = {
            "general_question": "AI Question",
            "document_question": "Document Question",
            "quiz": "Quiz",
        }

        for record in history:

            with st.container(border=True):

                interaction = labels.get(
                    record["interaction_type"],
                    "Learning Activity",
                )

                st.caption(interaction)

                st.text(record["topic"])

                st.caption(
                    str(record["created_at"])
                )

    except Exception:

        st.warning(
            "Unable to retrieve recent learning activity."
        )


def render_revision_priorities() -> None:
    """Display the highest-priority revision topics."""

    st.subheader("Your Revision Priorities")

    try:

        recommendations = (
            recommendation_service.get_display_recommendations()
        )

        if not recommendations:

            st.info(
                "Complete some quizzes to discover "
                "your personalized revision priorities."
            )

            return

        for recommendation in recommendations[:3]:

            with st.container(border=True):

                st.text(
                    recommendation["topic"].title()
                )

                st.caption(
                    "Priority: "
                    f"{recommendation['priority']}"
                )

                st.progress(
                    min(
                        max(
                            recommendation["accuracy"] / 100,
                            0.0,
                        ),
                        1.0,
                    )
                )

                st.write(
                    recommendation["recommendation"]
                )

    except Exception:

        st.warning(
            "Unable to retrieve revision priorities."
        )


def render() -> None:
    """Render the SmartStudy home dashboard."""

    st.title("🎓 Welcome to SmartStudy")

    st.write("Small steps. Big discoveries.")

    st.caption(
        "Active AI provider: "
        f"{get_provider(st.session_state).capitalize()}"
    )

    render_overview()

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        render_recent_activity()

    with col2:
        render_revision_priorities()


if __name__ == "__main__":
    render()

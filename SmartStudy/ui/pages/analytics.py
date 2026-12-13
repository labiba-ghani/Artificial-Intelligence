
"""Learning analytics and performance visualization page."""

import streamlit as st

from services import analytics_service


def render_quiz_statistics() -> None:
    """Display overall quiz performance."""

    st.subheader("Quiz Performance")

    try:
        statistics = (
            analytics_service.get_quiz_performance_summary()
        )

        total_quizzes = statistics["total_quizzes"]
        correct_answers = statistics["correct_answers"]
        incorrect_answers = statistics["incorrect_answers"]
        accuracy = statistics["accuracy"]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Quizzes", total_quizzes)
        col2.metric("Correct Answers", correct_answers)
        col3.metric("Incorrect Answers", incorrect_answers)
        col4.metric("Accuracy", f"{accuracy:.2f}%")

        if total_quizzes > 0:

            st.progress(
                min(max(accuracy / 100, 0.0), 1.0)
            )

            st.caption(
                f"You answered {correct_answers} "
                f"out of {total_quizzes} quizzes correctly."
            )

        else:

            st.info(
                "Complete your first quiz to start "
                "tracking your performance."
            )

    except Exception:

        st.error("Unable to load quiz statistics.")


def render_learning_activity() -> None:
    """Display learning interaction statistics."""

    st.subheader("Learning Activity Overview")

    try:

        activity = (
            analytics_service.get_learning_activity_summary()
        )

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "AI Questions",
            activity["general_questions"],
        )

        col2.metric(
            "Document Questions",
            activity["document_questions"],
        )

        col3.metric(
            "Completed Quizzes",
            activity["quizzes"],
        )

        col4.metric(
            "Total Interactions",
            activity["total_interactions"],
        )

        if activity["total_interactions"] > 0:

            st.subheader("Learning Activity Distribution")

            chart_data = [
                {
                    "Activity": "AI Questions",
                    "Interactions": activity["general_questions"],
                },
                {
                    "Activity": "Document Questions",
                    "Interactions": activity["document_questions"],
                },
                {
                    "Activity": "Quizzes",
                    "Interactions": activity["quizzes"],
                },
            ]

            st.bar_chart(
                chart_data,
                x="Activity",
                y="Interactions",
                x_label="Learning Activity",
                y_label="Number of Interactions",
            )

        else:

            st.info(
                "No learning activity recorded yet. "
                "Start asking questions or completing quizzes."
            )

    except Exception:

        st.error(
            "Unable to load learning activity statistics."
        )


def render_performance_trend() -> None:
    """Display cumulative quiz accuracy over time."""

    st.subheader("Quiz Performance Trend")

    st.write(
        "Monitor how your cumulative quiz accuracy "
        "changes as you complete more quizzes."
    )

    try:

        quiz_trend = (
            analytics_service.get_quiz_performance_trend()
        )

        if not quiz_trend:

            st.info(
                "Complete a quiz to start tracking "
                "your performance trend."
            )

            return

        chart_data = [
            {
                "Quiz Number": record["quiz_number"],
                "Cumulative Accuracy (%)": record["accuracy"],
            }
            for record in quiz_trend
        ]

        st.line_chart(
            chart_data,
            x="Quiz Number",
            y="Cumulative Accuracy (%)",
            x_label="Quiz Number",
            y_label="Cumulative Accuracy (%)",
        )

        st.caption(
            "Current cumulative quiz accuracy: "
            f"{quiz_trend[-1]['accuracy']:.2f}%"
        )

    except Exception:

        st.error("Unable to load quiz performance trends.")


def render() -> None:
    """Render the complete learning analytics page."""

    st.header("📊 Learning Analytics")

    st.write(
        "Track your performance and discover "
        "how your learning is progressing."
    )

    render_quiz_statistics()

    st.divider()

    render_learning_activity()

    st.divider()

    render_performance_trend()


if __name__ == "__main__":
    render()

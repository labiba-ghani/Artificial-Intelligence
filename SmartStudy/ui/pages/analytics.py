"""Mode-specific learning analytics and progress journal."""

import streamlit as st

import altair as alt
from services import extended_analytics_service
from ui.components.analytics import (
    render_header,
    render_encouragement,
    render_empty,
)
from ui.components.topic_performance import (
    render_topic_performance,
)
from ui.components.session_history import (
    render_session_history,
)
from ui.theme import load_stylesheet


def render_learning_activity(activity) -> None:
    """Display learning interaction statistics."""

    st.subheader("Learning Activity Overview")

    try:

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
            "Quiz Answers",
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

            maximum = max(
                1,
                max(row["Interactions"] for row in chart_data),
            )

            chart = alt.Chart(
                alt.Data(values=chart_data)
            ).mark_bar(
                cornerRadiusEnd=5,
            ).encode(
                x=alt.X(
                    "Interactions:Q",
                    title="Number of Interactions",
                    scale=alt.Scale(domain=[0, maximum]),
                    axis=alt.Axis(tickMinStep=1),
                ),
                y=alt.Y(
                    "Activity:N",
                    title="Learning Activity",
                    sort=[
                        "AI Questions",
                        "Document Questions",
                        "Quizzes",
                    ],
                ),
                tooltip=[
                    alt.Tooltip("Activity:N"),
                    alt.Tooltip("Interactions:Q"),
                ],
            ).properties(height=180)

            st.altair_chart(chart, width="stretch")

        else:

            render_empty("A fresh page for your learning journey.")
            st.info(
                "No learning activity recorded yet. "
                "Start asking questions or completing quizzes."
            )

    except Exception:

        st.error(
            "Unable to load learning activity statistics."
        )



def format_accuracy(accuracy, attempted):
    if not attempted:
        return "Not attempted"

    return f"{accuracy:.2f}%"


def render_answer_statistics(summary):
    st.subheader("Quiz Performance")

    columns = st.columns(4)

    columns[0].metric(
        "Questions Attempted", summary["attempted"]
    )

    columns[1].metric(
        "Correct Answers", summary["correct"]
    )

    columns[2].metric(
        "Incorrect Answers", summary["incorrect"]
    )

    columns[3].metric(
        "Accuracy",
        format_accuracy(
            summary["accuracy"],
            summary["attempted"],
        ),
    )

    if summary["attempted"]:
        st.progress(summary["accuracy"] / 100)

        render_encouragement(summary["accuracy"])

        st.caption(
            f"You answered {summary['correct']} out of "
            f"{summary['attempted']} questions correctly."
        )
    else:
        render_empty(
            "Your first chapter awaits. "
            "Complete a quiz to begin tracking your progress."
        )


def render_performance_trend(trend):
    st.subheader("Quiz Performance Trend")

    if not trend:
        st.info("Complete a quiz to begin your performance trend.")
        return

    chart_data = [
        {
            "Question Number": item["quiz_number"],
            "Cumulative Accuracy (%)": item["accuracy"],
        }
        for item in trend
    ]

    chart = alt.Chart(
        alt.Data(values=chart_data)
    ).mark_line(
        point=True
    ).encode(
        x=alt.X(
            "Question Number:Q",
            scale=alt.Scale(
                domain=[
                    0,
                    max(
                        1,
                        max(
                            item["Question Number"]
                            for item in chart_data
                        ),
                    ),
                ],
            ),
            axis=alt.Axis(tickMinStep=1),
        ),
        y=alt.Y(
            "Cumulative Accuracy (%):Q",
            scale=alt.Scale(domain=[0, 100]),
            axis=alt.Axis(
                values=[0, 25, 50, 75, 100]
            ),
        ),
        tooltip=[
            alt.Tooltip("Question Number:Q"),
            alt.Tooltip(
                "Cumulative Accuracy (%):Q",
                format=".2f",
            ),
        ],
    ).properties(height=280)

    st.altair_chart(chart, width="stretch")

    st.caption(
        "Current cumulative accuracy: "
        f"{trend[-1]['accuracy']:.2f}%"
    )


def render_mode_comparison(comparison):
    st.subheader("Your Practice Journey")

    st.caption(
        "Compare your performance across different practice modes."
    )

    labels = {
        "quick": "Quick Practice",
        "session": "Practice Sessions",
        "legacy": "Historical Quizzes",
    }

    for item in comparison:
        left, right = st.columns([3, 1])

        left.markdown(
            f"**{labels[item['mode']]}**"
        )

        right.write(
            format_accuracy(
                item["accuracy"],
                item["attempted"],
            )
        )

        if item["attempted"]:
            st.progress(item["accuracy"] / 100)

            st.caption(
                f"{item['correct']} correct out of "
                f"{item['attempted']} questions"
            )
        else:
            st.caption("No recorded answers yet.")

    st.caption(
        "Historical quizzes include older records without "
        "a classified practice mode."
    )


def render_session_statistics(summary):
    st.subheader("Your Practice Sessions")

    columns = st.columns(4)

    columns[0].metric(
        "Sessions Started", summary["started"]
    )

    columns[1].metric(
        "Completed Sessions", summary["completed"]
    )

    columns[2].metric(
        "Incomplete Sessions", summary["incomplete"]
    )

    columns[3].metric(
        "Completion Rate",
        (
            f"{summary['completion_rate']:.2f}%"
            if summary["started"]
            else "No sessions"
        ),
    )

    columns = st.columns(3)

    columns[0].metric(
        "Average Session Accuracy",
        (
            f"{summary['average_session_accuracy']:.2f}%"
            if summary["completed"]
            else "Not available"
        ),
    )

    best = summary["best_session"]

    columns[1].metric(
        "Best Session Score",
        (
            f"{best['correct']}/{best['total_questions']}"
            if best else "Not available"
        ),
    )

    columns[2].metric(
        "Abandoned Sessions",
        summary["abandoned"],
    )

    st.caption(
        f"Active sessions: {summary['active']}. "
        "Average session accuracy and best score "
        "include completed sessions only."
    )

    if not summary["started"]:
        render_empty(
            "Start a Practice Session to begin "
            "building your practice journal."
        )


def render_session_lengths(comparison):
    st.subheader("Practice by Session Length")

    st.caption(
        "Discover how your performance changes "
        "across different session lengths."
    )

    columns = st.columns(4)

    for column, item in zip(columns, comparison):
        with column:
            with st.container(
                key=f"ss_session_length_{item['length']}",
                border=True,
            ):
                st.markdown(
                    f"**{item['length']} questions**"
                )

                if not item["started"]:
                    st.caption("Not attempted yet")
                    continue

                st.metric(
                    "Accuracy",
                    format_accuracy(
                        item["accuracy"],
                        item["attempted"],
                    ),
                )

                st.caption(
                    f"{item['completed']} of "
                    f"{item['started']} sessions completed"
                )

                st.progress(
                    item["completion_rate"] / 100
                )


def render_answer_view(data):
    with st.container(
        key="ss_analytics_performance",
        border=True,
    ):
        render_answer_statistics(data["summary"])

    with st.container(
        key="ss_analytics_trend",
        border=True,
    ):
        render_performance_trend(data["trend"])

    excluded = data.get("excluded_topic_answers", 0)

    if excluded:
        st.caption(
            f"{excluded} recorded answer(s) are excluded "
            "from topic comparisons because their topic "
            "labels are unsuitable. These answers remain "
            "included in overall quiz statistics."
        )

    render_topic_performance(
        data["topics"],
        data["mode"],
    )


def render_overall(dashboard):
    render_answer_view(dashboard["overall"])

    with st.container(
        key="ss_analytics_comparison",
        border=True,
    ):
        render_mode_comparison(
            dashboard["mode_comparison"]
        )

    with st.container(
        key="ss_analytics_activity",
        border=True,
    ):
        render_learning_activity(
            dashboard["activity"]
        )


def render_quick_practice(dashboard):
    st.caption(
        "Your individual practice questions, "
        "separate from continuous sessions."
    )

    render_answer_view(dashboard["quick"])


def render_practice_sessions(dashboard):
    st.caption(
        "Track your continuous practice, completed sessions "
        "and individual answers."
    )

    try:
        data = dashboard["session"]

        with st.container(
            key="ss_analytics_sessions",
            border=True,
        ):
            render_session_statistics(
                data["session_summary"]
            )

        render_answer_view(data)

        with st.container(
            key="ss_analytics_lengths",
            border=True,
        ):
            render_session_lengths(
                data["length_comparison"]
            )

        render_session_history(
            data["session_history"]
        )

    except Exception:
        st.error("Unable to load Practice Session analytics.")


def render():
    load_stylesheet("analytics.css")

    with st.container(key="ss_analytics_page"):
        render_header()

        view = st.segmented_control(
            "Choose your analytics view",
            options=[
                "Overall",
                "Quick Practice",
                "Practice Sessions",
            ],
            default="Overall",
            key="analytics_view",
            selection_mode="single",
            width="stretch",
        )

        try:
            dashboard = (
                extended_analytics_service
                .get_analytics_dashboard()
            )
        except Exception:
            st.error(
                "Unable to load learning analytics. "
                "Please try again."
            )
            return

        if view == "Quick Practice":
            render_quick_practice(dashboard)

        elif view == "Practice Sessions":
            render_practice_sessions(dashboard)

        else:
            render_overall(dashboard)


if __name__ == "__main__":
    render()

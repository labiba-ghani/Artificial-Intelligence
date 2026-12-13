
"""Personalized study planning interface."""

import streamlit as st

from services import study_plan_service


def remember_planner_preferences() -> None:
    """Preserve planner inputs across page navigation."""

    st.session_state["study_minutes_preference"] = (
        st.session_state["planner_minutes"]
    )

    st.session_state["study_days_preference"] = (
        st.session_state["planner_days"]
    )


def generate_schedule(
    study_minutes: int,
    study_days: int,
) -> None:
    """Generate a personalized daily study schedule."""

    with st.spinner(
        "Creating your personalized study schedule..."
    ):

        try:

            schedule = (
                study_plan_service.get_daily_study_schedule(
                    minutes_per_day=int(study_minutes),
                    number_of_days=int(study_days),
                )
            )

        except Exception:

            st.error("Unable to generate your study plan.")

        else:

            st.session_state["study_schedule"] = schedule


def render_schedule() -> None:
    """Display the generated study schedule."""

    if "study_schedule" not in st.session_state:

        st.info(
            "Choose your available study time "
            "and generate a personalized plan."
        )

        return

    schedule = st.session_state["study_schedule"]

    if not schedule or not any(
        day["sessions"] for day in schedule
    ):

        st.info(
            "No study topics are available yet. "
            "Complete some quizzes to generate a study plan."
        )

        return

    total_study_minutes = sum(
        day["total_minutes"] for day in schedule
    )

    st.success("Your personalized study plan is ready!")

    col1, col2, col3 = st.columns(3)

    col1.metric("Study Days", len(schedule))

    col2.metric(
        "Total Hours",
        f"{total_study_minutes / 60:.1f}",
    )

    col3.metric(
        "Total Minutes",
        total_study_minutes,
    )

    for day in schedule:

        with st.expander(
            f"Day {day['day']} — "
            f"{day['total_minutes']} minutes",
            expanded=(day["day"] == 1),
        ):

            for session in day["sessions"]:

                st.subheader(
                    session["topic"].title()
                )

                st.write(
                    "**Classification:** "
                    f"{session['classification']}"
                )

                st.write(
                    "**Duration:** "
                    f"{session['duration_minutes']} minutes"
                )

                st.write(
                    "**Activity:** "
                    f"{session['activity']}"
                )

                st.divider()


def render() -> None:
    """Render the personalized study planner."""

    st.header("📅 Personalized Study Planner")

    st.write(
        "Create a personalized study schedule based on "
        "your quiz performance and available study time."
    )

    if "planner_minutes" not in st.session_state:

        st.session_state["planner_minutes"] = (
            st.session_state.get(
                "study_minutes_preference",
                60,
            )
        )

    if "planner_days" not in st.session_state:

        st.session_state["planner_days"] = (
            st.session_state.get(
                "study_days_preference",
                7,
            )
        )

    col1, col2 = st.columns(2)

    with col1:

        study_minutes = st.number_input(
            "Study minutes per day",
            min_value=1,
            max_value=480,
            step=5,
            key="planner_minutes",
            on_change=remember_planner_preferences,
        )

    with col2:

        study_days = st.number_input(
            "Number of study days",
            min_value=1,
            max_value=30,
            step=1,
            key="planner_days",
            on_change=remember_planner_preferences,
        )

    if st.button(
        "Generate Study Plan",
        type="primary",
    ):

        generate_schedule(
            study_minutes,
            study_days,
        )

    st.divider()

    render_schedule()


if __name__ == "__main__":
    render()

"""Personalized Study Diary interface."""

import streamlit as st

from services import study_plan_service
from ui.theme import load_stylesheet
from ui.components.planner import (
    render_planner_header,
    render_schedule_summary,
    render_daily_chapters,
    render_empty_state,
    render_planner_note,
)


def remember_planner_preferences() -> None:
    """Preserve planner inputs across page navigation."""

    st.session_state["study_minutes_preference"] = (
        st.session_state["planner_minutes"]
    )

    st.session_state["study_days_preference"] = (
        st.session_state["planner_days"]
    )


def generate_schedule(study_minutes: int, study_days: int) -> None:
    """Generate a schedule using the existing planning service."""

    with st.spinner("Scribble is organizing your study diary..."):
        try:
            schedule = study_plan_service.get_daily_study_schedule(
                minutes_per_day=int(study_minutes),
                number_of_days=int(study_days),
            )

        except Exception:
            st.error("Unable to generate your study plan.")

            if "study_schedule" in st.session_state:
                st.warning(
                    "Your previously generated study plan has been retained."
                )

        else:
            st.session_state["study_schedule"] = schedule

            st.session_state["study_schedule_preferences"] = (
                int(study_minutes),
                int(study_days),
            )


def render_schedule() -> None:
    """Display the generated schedule."""

    if "study_schedule" not in st.session_state:
        render_empty_state()
        return

    schedule = st.session_state["study_schedule"]

    if not schedule or not any(day["sessions"] for day in schedule):
        render_empty_state(generated=True)
        return

    generated_preferences = st.session_state.get(
        "study_schedule_preferences"
    )

    current_preferences = (
        st.session_state.get("planner_minutes", 60),
        st.session_state.get("planner_days", 7),
    )

    if (
        generated_preferences is not None
        and generated_preferences != current_preferences
    ):
        st.info(
            "Your preferences have changed. Generate a new "
            "study plan to apply them. The previous plan is shown below."
        )

    st.success("Your personalized study plan is ready!")

    render_schedule_summary(schedule)

    st.caption(
        "Study time is allocated using your recorded quiz performance. "
        "Topics with limited evidence require further practice before "
        "a reliable performance classification can be made."
    )

    render_daily_chapters(schedule)


def render_planner_controls() -> None:
    """Render the study time configuration controls."""

    if "planner_minutes" not in st.session_state:
        st.session_state["planner_minutes"] = (
            st.session_state.get("study_minutes_preference", 60)
        )

    if "planner_days" not in st.session_state:
        st.session_state["planner_days"] = (
            st.session_state.get("study_days_preference", 7)
        )

    with st.container(border=True, key="ss_diary_controls"):
        st.subheader("Plan your study time")

        st.caption(
            "Set aside a realistic amount of time for your learning."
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

        total_minutes = study_minutes * study_days

        st.caption(
            f"Your available study time: {total_minutes:,} minutes "
            f"({total_minutes / 60:.1f} hours)."
        )

        if st.button(
            "Generate Study Plan",
            type="primary",
            icon=":material/calendar_month:",
            width="stretch",
        ):
            generate_schedule(study_minutes, study_days)


def render() -> None:
    """Render the personalized Study Diary."""

    load_stylesheet("planner.css")

    with st.container(key="ss_diary_page"):
        render_planner_header()
        render_planner_controls()
        render_schedule()
        render_planner_note()


if __name__ == "__main__":
    render()

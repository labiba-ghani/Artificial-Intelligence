"""Personalized academic guidance through the Learning Compass."""

import streamlit as st

from services import extended_recommendation_service

from ui.components.recommendations import (
    PRIORITY_FILTERS,
    SORT_OPTIONS,
    filter_recommendations,
    render_compass_header,
    render_priority_summary,
    render_recommendation_card,
    render_revision_actions,
    render_empty_state,
    render_encouragement,
)

from ui.theme import load_stylesheet


def render() -> None:
    """Render evidence-aware personalized revision guidance."""

    load_stylesheet("recommendations.css")

    with st.container(key="ss_compass_page"):

        render_compass_header()

        try:
            dashboard = (
                extended_recommendation_service
                .get_learning_compass()
            )

        except Exception:

            st.error(
                "Unable to load personalized recommendations. "
                "Please try again."
            )

            return

        recommendations = dashboard["recommendations"]
        summary = dashboard["summary"]

        render_priority_summary(summary)

        minimum_attempts = dashboard["minimum_attempts"]

        st.caption(
            "Recommendations reflect your recorded quiz answers. "
            f"Topics with fewer than {minimum_attempts} answers "
            "are classified as limited data. "
            "Observed accuracy is not a guarantee of mastery."
        )

        if not recommendations:

            render_empty_state()

            st.page_link(
                "ui/pages/quizzes.py",
                label="Open Quiz Center",
                icon=":material/quiz:",
            )

            render_encouragement()

            return

        st.subheader("Your next learning steps")

        search = st.text_input(
            "Search topics",
            placeholder="Find a learning topic...",
            key="compass_search",
        )

        left, right = st.columns(2)

        with left:

            priority = st.selectbox(
                "Revision priority",
                options=PRIORITY_FILTERS,
                key="compass_priority",
            )

        with right:

            sort_by = st.selectbox(
                "Sort recommendations",
                options=SORT_OPTIONS,
                key="compass_sort",
            )

        visible = filter_recommendations(
            recommendations,
            search=search,
            priority=priority,
            sort_by=sort_by,
        )

        st.caption(
            f"Showing {len(visible)} of "
            f"{len(recommendations)} topics"
        )

        if not visible:

            render_empty_state(filtered=True)

        else:

            for item in visible:

                with st.container(border=True):

                    render_recommendation_card(item)
                    render_revision_actions(item)

        render_encouragement()


if __name__ == "__main__":
    render()

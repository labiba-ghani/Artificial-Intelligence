"""Searchable Learning Scrapbook page for SmartStudy."""

import streamlit as st

from services import extended_history_service
from ui.components.history import (
    render_history_header,
    render_history_summary,
    render_history_card,
    render_empty_state,
    render_scrapbook_note,
)
from ui.theme import load_stylesheet


def reset_history_page():
    st.session_state["scrapbook_page"] = 1


def change_history_page(page):
    st.session_state["scrapbook_page"] = max(1, page)


def render_filters():
    with st.container(
        key="ss_scrapbook_filters",
        border=True,
    ):
        st.subheader("Find a learning memory")

        query = st.text_input(
            "Search learning history",
            placeholder="Search topics, questions or answers...",
            max_chars=200,
            key="scrapbook_search",
            on_change=reset_history_page,
        )

        left, right = st.columns(2)

        with left:
            activity = st.selectbox(
                "Activity type",
                options=list(
                    extended_history_service.INTERACTION_FILTERS
                ),
                key="scrapbook_activity",
                on_change=reset_history_page,
            )

        with right:
            sort = st.selectbox(
                "Sort history",
                options=list(
                    extended_history_service.SORT_OPTIONS
                ),
                key="scrapbook_sort",
                on_change=reset_history_page,
            )

        quiz_mode = "All quiz modes"

        if activity == "Quiz answers":
            quiz_mode = st.selectbox(
                "Quiz mode",
                options=list(
                    extended_history_service.QUIZ_MODE_FILTERS
                ),
                key="scrapbook_quiz_mode",
                on_change=reset_history_page,
            )

        left, right = st.columns(2)

        with left:
            page_size = st.selectbox(
                "Entries per page",
                options=extended_history_service.PAGE_SIZES,
                index=1,
                key="scrapbook_page_size",
                on_change=reset_history_page,
            )

        with right:
            refreshed = st.button(
                "Refresh Learning History",
                key="scrapbook_refresh",
                icon=":material/refresh:",
                width="stretch",
            )

    return {
        "query": query,
        "activity": activity,
        "quiz_mode": quiz_mode,
        "sort": sort,
        "page_size": page_size,
        "refreshed": refreshed,
    }


def render_pagination(history):
    page = history["page"]
    page_count = history["page_count"]

    if page_count <= 1:
        return

    left, middle, right = st.columns([1, 1, 1])

    with left:
        st.button(
            "Previous",
            key="scrapbook_previous",
            disabled=page <= 1,
            on_click=change_history_page,
            args=(page - 1,),
            width="stretch",
        )

    with middle:
        st.caption(f"Page {page} of {page_count}")

    with right:
        st.button(
            "Next",
            key="scrapbook_next",
            disabled=page >= page_count,
            on_click=change_history_page,
            args=(page + 1,),
            width="stretch",
        )


def render():
    """Render the current persisted learning history."""

    load_stylesheet("history.css")

    st.session_state.setdefault("scrapbook_page", 1)

    with st.container(key="ss_scrapbook_page"):
        render_history_header()

        filters = render_filters()
        refreshed = filters.pop("refreshed")

        try:
            history = (
                extended_history_service.get_learning_scrapbook(
                    **filters,
                    page=st.session_state["scrapbook_page"],
                )
            )

        except Exception:
            st.error(
                "Unable to retrieve your learning history. "
                "Please try refreshing."
            )
            return

        st.session_state["scrapbook_page"] = history["page"]

        if refreshed:
            st.toast(
                "Learning history refreshed successfully.",
                icon=":material/check_circle:",
            )

        render_history_summary(history["counts"])

        st.caption(
            "Your scrapbook contains saved learning interactions. "
            "Summary counts include all saved activities."
        )

        st.subheader("Your learning timeline")

        if history["total"] == 0:
            render_empty_state()
            return

        if history["matched"] == 0:
            render_empty_state(filtered=True)
            return

        start = (
            (history["page"] - 1) * history["page_size"] + 1
        )

        end = start + len(history["records"]) - 1

        st.caption(
            f"Showing {start}-{end} of "
            f"{history['matched']} matching entries "
            f"({history['total']} saved activities)"
        )

        for record in history["records"]:
            render_history_card(record)

        render_pagination(history)
        render_scrapbook_note()


if __name__ == "__main__":
    render()

"""Central navigation configuration for SmartStudy."""

import streamlit as st


def configure_navigation():
    """Register pages and render grouped sidebar navigation."""

    pages = {
        "Workspace": [
            st.Page(
                "ui/pages/home.py",
                title="Home",
                icon=":material/home:",
                default=True,
            ),
            st.Page(
                "ui/pages/assistant.py",
                title="AI Assistant",
                icon=":material/chat:",
                url_path="assistant",
            ),
            st.Page(
                "ui/pages/documents.py",
                title="Study Documents",
                icon=":material/menu_book:",
                url_path="documents",
            ),
            st.Page(
                "ui/pages/quizzes.py",
                title="Quiz Center",
                icon=":material/quiz:",
                url_path="quizzes",
            ),
        ],

        "My Learning": [
            st.Page(
                "ui/pages/analytics.py",
                title="Learning Analytics",
                icon=":material/bar_chart:",
                url_path="analytics",
            ),
            st.Page(
                "ui/pages/recommendations.py",
                title="Recommendations",
                icon=":material/target:",
                url_path="recommendations",
            ),
            st.Page(
                "ui/pages/planner.py",
                title="Study Planner",
                icon=":material/calendar_month:",
                url_path="planner",
            ),
            st.Page(
                "ui/pages/history.py",
                title="Learning History",
                icon=":material/history:",
                url_path="history",
            ),
        ],

        "Preferences": [
            st.Page(
                "ui/pages/settings.py",
                title="Settings",
                icon=":material/settings:",
                url_path="settings",
            ),
        ],
    }

    selected_page = st.navigation(
        pages,
        position="hidden",
    )

    with st.sidebar:
        with st.container(key="ss_navigation"):

            for group, group_pages in pages.items():

                st.caption(group)

                for page in group_pages:
                    st.page_link(page)

    return selected_page
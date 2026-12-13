
"""Central navigation configuration for SmartStudy."""

import streamlit as st


def configure_navigation():
    """Register SmartStudy pages and navigation groups."""

    pages = {
        "Workspace": [
            st.Page(
                "ui/pages/home.py",
                title="Home",
                icon="🏠",
                default=True,
            ),
            st.Page(
                "ui/pages/assistant.py",
                title="AI Assistant",
                icon="💬",
                url_path="assistant",
            ),
            st.Page(
                "ui/pages/documents.py",
                title="Study Documents",
                icon="📚",
                url_path="documents",
            ),
            st.Page(
                "ui/pages/quizzes.py",
                title="Quiz Center",
                icon="📝",
                url_path="quizzes",
            ),
        ],
        "My Learning": [
            st.Page(
                "ui/pages/analytics.py",
                title="Learning Analytics",
                icon="📊",
                url_path="analytics",
            ),
            st.Page(
                "ui/pages/recommendations.py",
                title="Recommendations",
                icon="🎯",
                url_path="recommendations",
            ),
            st.Page(
                "ui/pages/planner.py",
                title="Study Planner",
                icon="📅",
                url_path="planner",
            ),
            st.Page(
                "ui/pages/history.py",
                title="Learning History",
                icon="📖",
                url_path="history",
            ),
        ],
        "Preferences": [
            st.Page(
                "ui/pages/settings.py",
                title="Settings",
                icon="⚙️",
                url_path="settings",
            ),
        ],
    }

    return st.navigation(
        pages,
        position="sidebar",
        expanded=True,
    )

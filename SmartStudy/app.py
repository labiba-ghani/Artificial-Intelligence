
"""SmartStudy — Agentic AI-Based Personalized Learning Assistant."""

import streamlit as st

from ui.navigation import configure_navigation
from ui.session import (
    initialize_session,
    get_provider,
)


def main() -> None:
    """Initialize and run the SmartStudy application."""

    st.set_page_config(
        page_title="SmartStudy",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session(st.session_state)

    selected_page = configure_navigation()

    with st.sidebar:

        st.divider()

        st.caption("Active AI Provider")

        st.write(
            get_provider(st.session_state).capitalize()
        )

        st.divider()

        st.caption(
            "SmartStudy — Small steps. Big discoveries."
        )

    selected_page.run()


if __name__ == "__main__":
    main()

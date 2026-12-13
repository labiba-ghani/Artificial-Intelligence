"""SmartStudy - Agentic AI-Based Personalized Learning Assistant."""

import streamlit as st

from ui.components.branding import (
    render_branding,
    render_sidebar_footer,
)
from ui.navigation import configure_navigation
from ui.session import initialize_session
from ui.theme import apply_theme


def main() -> None:

    st.set_page_config(
        page_title="SmartStudy",
        page_icon=":material/menu_book:",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_session(st.session_state)

    apply_theme()

    with st.sidebar:
        render_branding()

    selected_page = configure_navigation()

    with st.sidebar:
        render_sidebar_footer()

    selected_page.run()


if __name__ == "__main__":
    main()
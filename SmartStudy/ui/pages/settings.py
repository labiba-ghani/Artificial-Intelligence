
"""SmartStudy application settings and preferences."""

import streamlit as st

from ui.session import (
    SUPPORTED_PROVIDERS,
    get_provider,
    set_provider,
    initialize_session,
)


def update_provider() -> None:
    """Persist the selected AI provider in shared state."""

    set_provider(
        st.session_state,
        st.session_state["settings_provider_widget"],
    )


def render_provider_settings() -> None:
    """Display AI provider preferences."""

    st.subheader("AI Provider")

    st.write(
        "Choose which AI provider SmartStudy "
        "uses for learning assistance."
    )

    if "settings_provider_widget" not in st.session_state:

        st.session_state["settings_provider_widget"] = (
            get_provider(st.session_state)
        )

    st.selectbox(
        "Choose your AI provider:",
        options=SUPPORTED_PROVIDERS,
        format_func=lambda name: name.capitalize(),
        key="settings_provider_widget",
        on_change=update_provider,
    )

    provider = get_provider(st.session_state)

    if provider == "groq":

        st.info(
            "Groq uses cloud-based AI inference "
            "and requires an internet connection "
            "and valid API configuration."
        )

    else:

        st.info(
            "Ollama uses locally available AI models. "
            "Ensure that the Ollama service is running."
        )


def render_appearance_settings() -> None:
    """Explain the current appearance configuration."""

    st.subheader("Appearance")

    st.write(
        "SmartStudy will support two custom academic themes."
    )

    col1, col2 = st.columns(2)

    with col1:

        with st.container(border=True):

            st.markdown("**☀️ Cozy Morning**")

            st.caption(
                "Warm cream, powder blue "
                "and soft academic colors."
            )

    with col2:

        with st.container(border=True):

            st.markdown("**🌙 Midnight Library**")

            st.caption(
                "Midnight blue, moonlight cream "
                "and muted academic colors."
            )

    st.info(
        "Custom theme switching will be available "
        "after the theme implementation is completed."
    )


def render_application_information() -> None:
    """Display non-sensitive application information."""

    st.subheader("About SmartStudy")

    st.write(
        "SmartStudy — Agentic AI-Based "
        "Personalized Learning Assistant"
    )

    st.write(
        "An intelligent learning workspace combining "
        "AI assistance, document retrieval, adaptive quizzes, "
        "learning analytics and personalized study planning."
    )

    st.caption(
        "Built with Python, Streamlit, SQLite, "
        "Groq and Ollama."
    )


def render() -> None:
    """Render application settings."""

    initialize_session(st.session_state)

    st.header("⚙️ Settings")

    render_provider_settings()

    st.divider()

    render_appearance_settings()

    st.divider()

    render_application_information()


if __name__ == "__main__":
    render()

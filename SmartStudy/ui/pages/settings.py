"""SmartStudy application settings and preferences."""

import streamlit as st

from ui.session import (
    SUPPORTED_PROVIDERS,
    get_provider,
    set_provider,
    initialize_session,
)

from ui.theme import load_stylesheet

from ui.components.settings import (
    render_settings_header,
    render_provider_cards,
    render_theme_previews,
    render_privacy_information,
    render_application_information,
    render_settings_note,
)


def update_provider() -> None:
    """Persist the selected provider in shared session state."""

    set_provider(
        st.session_state,
        st.session_state["settings_provider_widget"],
    )


def render_provider_settings() -> None:
    """Display AI provider preferences."""

    with st.container(
        border=True,
        key="ss_settings_provider",
    ):
        st.subheader("Your AI study companion")

        st.write(
            "Choose the AI provider SmartStudy uses "
            "for new learning requests."
        )

        provider = get_provider(st.session_state)

        if (
            st.session_state.get("settings_provider_widget")
            != provider
        ):
            st.session_state["settings_provider_widget"] = (
                provider
            )

        st.selectbox(
            "Choose your AI provider:",
            options=SUPPORTED_PROVIDERS,
            format_func=lambda name: name.capitalize(),
            key="settings_provider_widget",
            on_change=update_provider,
        )

        provider = get_provider(st.session_state)

        render_provider_cards(provider)

        st.success(
            f"Selected AI provider: {provider.capitalize()}"
        )

        if provider == "groq":
            st.info(
                "Groq is a cloud AI provider. Depending on your "
                "request, questions, relevant conversation context, "
                "retrieved document passages and learning statistics "
                "may be transmitted to Groq. Avoid submitting "
                "confidential or sensitive information."
            )

        else:
            st.info(
                "Ollama processes AI requests through your configured "
                "Ollama server. When using a local server and local "
                "model, AI inference runs on your device. Remote "
                "Ollama configurations may transmit data elsewhere."
            )

        st.caption(
            "SmartStudy does not automatically switch AI providers. "
            "Your selected provider applies to future AI requests."
        )

        st.caption(
            "Selection does not verify provider connectivity. "
            "Changes apply to future AI requests without "
            "removing previous answers or learning progress."
        )


def render_appearance_settings() -> None:
    """Explain native Streamlit appearance controls."""

    with st.container(
        border=True,
        key="ss_settings_appearance",
    ):
        st.subheader("Appearance")

        st.write(
            "Choose between two academic themes "
            "or follow your device appearance."
        )

        render_theme_previews()

        st.markdown(
            """
**How to change your theme**

1. Open the three-dot menu in the top-right corner.
2. Select **System**, **Light**, or **Dark**
   directly from the appearance options.
            """
        )

        st.caption(
            "Theme previews are illustrative. "
            "The native Streamlit menu controls the "
            "actual application appearance."
        )


def render() -> None:
    """Render the redesigned Settings workspace."""

    initialize_session(st.session_state)

    load_stylesheet("settings.css")

    with st.container(key="ss_settings_page"):

        render_settings_header()

        render_provider_settings()

        render_appearance_settings()

        with st.container(border=True):
            render_privacy_information()

        with st.container(border=True):
            render_application_information()

        render_settings_note()


if __name__ == "__main__":
    render()

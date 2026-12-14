"""Reusable components for the SmartStudy settings page."""

import streamlit as st

from ui.components.artwork import artwork_html
from ui.design_tokens import LIGHT_THEME, DARK_THEME


PROVIDER_DETAILS = {
    "groq": {
        "name": "Groq",
        "description": "Cloud-based AI inference",
        "requirements": (
            "Requires an internet connection "
            "and valid API configuration."
        ),
    },
    "ollama": {
        "name": "Ollama",
        "description": "Local AI inference",
        "requirements": (
            "Requires a running Ollama service "
            "and an installed compatible model."
        ),
    },
}


def render_settings_header() -> None:
    """Render the stationery-inspired settings introduction."""

    artwork = artwork_html(
        "illustrations",
        "stationery",
        width=145,
    )

    st.html(
        f"""
        <section class="ss-settings-hero">
            <div>
                <div class="ss-settings-eyebrow">
                    MAKE YOURSELF AT HOME
                </div>
                <h1>Your Study Space</h1>
                <p>
                    Personalize your learning experience
                    and choose what works best for you.
                </p>
                <div class="ss-settings-handwritten">
                    Make every page your own.
                </div>
            </div>
            {artwork}
        </section>
        """
    )


def render_provider_cards(provider: str) -> None:
    """Display available providers and the selected preference."""

    if provider not in PROVIDER_DETAILS:
        raise ValueError("Unsupported AI provider.")

    cards = []

    for key, details in PROVIDER_DETAILS.items():
        selected = key == provider

        status = (
            "Selected provider"
            if selected
            else "Available option"
        )

        selected_class = (
            " ss-settings-selected"
            if selected
            else ""
        )

        cards.append(
            f"""
            <article class="ss-settings-provider
                            ss-settings-{key}{selected_class}">
                <div class="ss-settings-provider-status">
                    {status}
                </div>
                <h3>{details["name"]}</h3>
                <strong>{details["description"]}</strong>
                <p>{details["requirements"]}</p>
            </article>
            """
        )

    st.html(
        '<div class="ss-settings-grid">'
        + "".join(cards)
        + "</div>"
    )


def render_theme_previews() -> None:
    """Preview the two configured native academic themes."""

    cards = []

    for mode, palette, description in (
        (
            "light",
            LIGHT_THEME,
            "Warm cream and soft academic colours.",
        ),
        (
            "dark",
            DARK_THEME,
            "A quiet midnight-inspired study atmosphere.",
        ),
    ):
        colours = (
            palette.background,
            palette.primary,
            palette.accent,
            palette.secondary,
        )

        swatches = "".join(
            f'<span style="background:{colour}" '
            f'title="{colour}"></span>'
            for colour in colours
        )

        cards.append(
            f"""
            <article class="ss-settings-theme
                            ss-settings-theme-{mode}">
                <div class="ss-settings-theme-label">
                    {mode.capitalize()} theme
                </div>
                <h3>{palette.name}</h3>
                <p>{description}</p>
                <div class="ss-settings-swatches"
                     aria-hidden="true">
                    {swatches}
                </div>
            </article>
            """
        )

    st.html(
        '<div class="ss-settings-grid">'
        + "".join(cards)
        + "</div>"
    )


def render_privacy_information() -> None:
    """Explain storage and provider processing boundaries."""

    st.subheader("Your learning privacy")

    st.markdown(
        """
- **Learning history:** Saved learning interactions and
  quiz results are stored in the local SQLite database.
- **Groq:** AI requests and relevant learning context
  may be transmitted to the cloud provider.
- **Ollama:** AI inference uses the configured local
  Ollama service.
- **Credentials:** API keys are managed outside this
  Settings interface.
        """
    )

    st.caption(
        "Avoid submitting passwords, confidential documents "
        "or other sensitive information to AI providers."
    )


def render_application_information() -> None:
    """Display non-sensitive application information."""

    st.subheader("About SmartStudy")

    st.markdown(
        "**Agentic AI-Based Personalized Learning Assistant**"
    )

    st.write(
        "A personalized academic workspace combining "
        "AI assistance, document retrieval, adaptive quizzes, "
        "learning analytics and study planning."
    )

    technologies = (
        "Python",
        "Streamlit",
        "SQLite",
        "Groq",
        "Ollama",
        "Scikit-learn",
    )

    badges = "".join(
        f'<span>{technology}</span>'
        for technology in technologies
    )

    st.html(
        '<div class="ss-settings-technologies">'
        + badges
        + "</div>"
    )


    st.divider()

    st.caption("Designed & Developed by")

    st.markdown("**Labiba Ghani**")

    st.caption("Academic AI Project - 2026")


def render_settings_note() -> None:
    """Render a friendly closing message."""

    artwork = artwork_html(
        "mascot",
        "resting",
        width=80,
    )

    st.html(
        f"""
        <div class="ss-settings-note">
            {artwork}
            <div>
                <strong>A little reminder from Scribble</strong>
                <p>
                    Everyone learns differently.
                    Make this space comfortable for you,
                    and remember to take breaks.
                </p>
            </div>
        </div>
        """
    )

"""Reusable SmartStudy dashboard cards."""

from html import escape

import streamlit as st


CARD_ACCENTS = frozenset({
    "blue",
    "blush",
    "green",
    "neutral",
})

QUICK_ACTION_PAGES = frozenset({
    "ui/pages/assistant.py",
    "ui/pages/documents.py",
    "ui/pages/quizzes.py",
    "ui/pages/planner.py",
    "ui/pages/analytics.py",
    "ui/pages/recommendations.py",
    "ui/pages/history.py",
    "ui/pages/settings.py",
})


def validate_accent(accent: str) -> None:
    """Validate a supported card accent."""

    if accent not in CARD_ACCENTS:
        raise ValueError(
            "Unsupported card accent."
        )


def render_stat_card(
    label: str,
    value: str | int | float,
    icon: str,
    description: str = "",
    accent: str = "blue",
) -> None:
    """Render a theme-aware learning statistics card."""

    validate_accent(accent)

    safe_label = escape(str(label))
    safe_value = escape(str(value))
    safe_icon = escape(str(icon))
    safe_description = escape(str(description))

    st.html(
        f"""
        <article class="ss-stat-card ss-accent-{accent}">

            <div class="ss-stat-icon"
                 aria-hidden="true">
                {safe_icon}
            </div>

            <div class="ss-stat-label">
                {safe_label}
            </div>

            <div class="ss-stat-value">
                {safe_value}
            </div>

            <div class="ss-stat-description">
                {safe_description}
            </div>

        </article>
        """
    )


def render_quick_action(
    title: str,
    description: str,
    page: str,
    icon: str,
    key: str,
    accent: str = "blue",
    button_label: str = "Get started",
) -> None:
    """Render a functional dashboard navigation card."""

    validate_accent(accent)

    if page not in QUICK_ACTION_PAGES:
        raise ValueError(
            "Unsupported quick-action destination."
        )

    safe_title = escape(title)
    safe_description = escape(description)
    safe_icon = escape(icon)

    with st.container(
        key=f"ss_action_{key}",
        border=True,
    ):

        st.html(
            f"""
            <div class="ss-action-content
                        ss-accent-{accent}">

                <div class="ss-action-icon"
                     aria-hidden="true">
                    {safe_icon}
                </div>

                <div class="ss-action-title">
                    {safe_title}
                </div>

                <div class="ss-action-description">
                    {safe_description}
                </div>

            </div>
            """
        )

        st.page_link(
            page,
            label=button_label,
            icon=":material/arrow_forward:",
            width="stretch",
        )
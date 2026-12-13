"""Reusable SmartStudy branding and sidebar components."""

from html import escape

import streamlit as st

from ui.components.mascot import render_mascot
from ui.session import get_provider


def render_branding() -> None:
    """Render the SmartStudy visual identity."""

    st.html(
        """
        <div class="ss-sidebar-brand">
            <div class="ss-brand-name">
                SmartStudy
            </div>

            <div class="ss-brand-tagline">
                Small steps. Big discoveries.
            </div>
        </div>
        """
    )


def render_provider_status() -> None:
    """Display the currently selected AI provider."""

    provider = escape(
        get_provider(st.session_state).capitalize()
    )

    st.html(
        f"""
        <div class="ss-provider-card">
            <div class="ss-provider-label">
                Active AI Provider
            </div>

            <div class="ss-provider-row">
                <span
                    class="ss-provider-dot"
                    aria-hidden="true">
                </span>

                <span class="ss-provider-name">
                    {provider}
                </span>
            </div>
        </div>
        """
    )


def render_sidebar_footer() -> None:
    """Render the compact academic sidebar footer."""

    with st.container(key="ss_sidebar_footer"):

        with st.container(key="ss_sidebar_mascot"):
            render_mascot(
                pose="studying",
                width=96,
                decorative=True,
            )

        render_provider_status()

        st.html(
            """
            <div class="ss-sidebar-note">
                One page at a time.
            </div>
            """
        )
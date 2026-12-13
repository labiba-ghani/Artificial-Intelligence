"""Reusable academic feedback and empty states."""

from html import escape

import streamlit as st

from ui.components.illustrations import (
    render_illustration,
)


def render_empty_state(
    title: str,
    description: str,
    illustration: str = "books",
    width: int = 130,
) -> None:
    """Render a friendly illustrated empty state."""

    safe_title = escape(title)
    safe_description = escape(description)

    with st.container(border=True):

        render_illustration(
            name=illustration,
            width=width,
        )

        st.html(
            f"""
            <div class="ss-empty-state">

                <div class="ss-empty-title">
                    {safe_title}
                </div>

                <div class="ss-empty-description">
                    {safe_description}
                </div>

            </div>
            """
        )


def render_encouragement(
    message: str,
) -> None:
    """Display a handwritten encouragement message."""

    safe_message = escape(message)

    st.html(
        f"""
        <div class="ss-encouragement">
            {safe_message}
        </div>
        """
    )
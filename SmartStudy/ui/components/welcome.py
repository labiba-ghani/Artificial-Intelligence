"""Illustrated SmartStudy welcome banner."""

import streamlit as st

from ui.components.artwork import artwork_html


def render_welcome_banner() -> None:
    """Render the browser-adaptive Home welcome banner."""

    with st.container(
        key="ss_welcome",
        border=False,
    ):

        text_column, mascot_column = st.columns(
            [3, 2],
            vertical_alignment="center",
        )

        with text_column:

            st.html(
                """
                <div class="ss-welcome-copy">

                    <div class="ss-welcome-eyebrow">
                        YOUR PERSONAL LEARNING SPACE
                    </div>

                    <div class="ss-welcome-note">
                        A little progress every day ✧
                    </div>

                    <h1 class="ss-welcome-title">
                        Your next chapter starts here.
                    </h1>

                    <p class="ss-welcome-description">
                        A cozy little space to learn,
                        explore and grow at your own pace.
                        Scribble is here to help you along
                        the way.
                    </p>

                </div>
                """
            )

            st.page_link(
                "ui/pages/assistant.py",
                label="Continue learning",
                icon=":material/arrow_forward:",
            )

        with mascot_column:

            st.html(
                artwork_html(
                    "mascot",
                    "studying",
                    width=320,
                )
            )

        st.html(
            '<div class="ss-academic-ribbon">'
            + artwork_html(
                "illustrations",
                "wave",
                width=1024,
            )
            + "</div>"
        )
"""Theme and stylesheet integration for SmartStudy."""

from pathlib import Path

import streamlit as st

from ui.design_tokens import (
    ThemePalette,
    get_theme_palette,
)


STYLE_DIRECTORY = Path(__file__).resolve().parent / "styles"


def get_active_theme_mode() -> str:
    """Return the active native Streamlit theme."""

    theme = st.context.theme

    mode = getattr(theme, "type", None)

    if mode in ("light", "dark"):
        return mode

    return "light"


def get_active_palette() -> ThemePalette:
    """Return the palette matching the active browser theme."""

    return get_theme_palette(
        get_active_theme_mode()
    )


def load_stylesheet(filename: str) -> None:
    """Load a trusted application stylesheet."""

    allowed_stylesheets = {
    "base.css",
    "components.css",
    "responsive.css",
    "layout.css",
    "home.css",
    "assistant.css",
    "documents.css",
        "quizzes.css",
        "analytics.css",
        "recommendations.css",
        "planner.css",
        "history.css",
        "settings.css",
    }

    if filename not in allowed_stylesheets:
        raise ValueError("Unsupported stylesheet.")

    stylesheet = STYLE_DIRECTORY / filename

    if not stylesheet.is_file():
        raise FileNotFoundError(stylesheet)

    css = stylesheet.read_text(encoding="utf-8")

    if css.strip():
        st.html(f"<style>{css}</style>")


def apply_theme() -> None:
    """Apply shared visual styles to the application."""

    for filename in (
        "base.css",
        "components.css",
        "responsive.css",
        "layout.css",
    ):
        load_stylesheet(filename)

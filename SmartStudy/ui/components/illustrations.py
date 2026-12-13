"""Reusable theme-aware academic illustrations."""

import base64

from html import escape
from pathlib import Path

import streamlit as st

from ui.theme import get_active_theme_mode


PROJECT_ROOT = Path(__file__).resolve().parents[2]

ILLUSTRATION_DIRECTORY = (
    PROJECT_ROOT / "assets" / "illustrations"
)

SUPPORTED_ILLUSTRATIONS = frozenset({
    "books",
    "coffee_books",
    "journal",
    "planner",
    "stationery",
    "wave",
})

SUPPORTED_THEMES = frozenset({
    "light",
    "dark",
})


def get_illustration_path(
    name: str,
    theme: str | None = None,
) -> Path:
    """Resolve a validated academic illustration."""

    if name not in SUPPORTED_ILLUSTRATIONS:
        raise ValueError(
            "Unsupported illustration."
        )

    mode = (
        get_active_theme_mode()
        if theme is None
        else theme
    )

    if mode not in SUPPORTED_THEMES:
        raise ValueError(
            "Unsupported illustration theme."
        )

    path = (
        ILLUSTRATION_DIRECTORY
        / mode
        / f"{name}.png"
    )

    if not path.is_file():
        raise FileNotFoundError(path)

    return path


def render_illustration(
    name: str,
    width: int = 160,
    alt: str = "",
) -> None:
    """Render a responsive academic illustration."""

    if type(width) is not int or not 32 <= width <= 1024:
        raise ValueError(
            "Illustration width must be between "
            "32 and 1024 pixels."
        )

    path = get_illustration_path(name)

    encoded = base64.b64encode(
        path.read_bytes()
    ).decode("ascii")

    safe_alt = escape(alt, quote=True)

    st.html(
        f"""
        <figure class="ss-illustration">
            <img
                class="ss-illustration-image"
                src="data:image/png;base64,{encoded}"
                alt="{safe_alt}"
                width="{width}"
                decoding="async"
            />
        </figure>
        """
    )
"""Reusable theme-aware Scribble mascot component."""

from base64 import b64encode
from html import escape
from pathlib import Path

import streamlit as st

from ui.theme import get_active_theme_mode


PROJECT_ROOT = Path(__file__).resolve().parents[2]

MASCOT_DIRECTORY = PROJECT_ROOT / "assets" / "mascot"

SUPPORTED_POSES = frozenset({
    "studying",
    "thinking",
    "celebrating",
    "waiting",
    "resting",
})

SUPPORTED_THEMES = frozenset({
    "light",
    "dark",
})


def get_mascot_path(
    pose: str = "studying",
    theme: str | None = None,
) -> Path:
    """Resolve a validated Scribble mascot asset."""

    if pose not in SUPPORTED_POSES:
        raise ValueError("Unsupported mascot pose.")

    mode = (
        get_active_theme_mode()
        if theme is None
        else theme
    )

    if mode not in SUPPORTED_THEMES:
        raise ValueError("Unsupported mascot theme.")

    path = MASCOT_DIRECTORY / mode / f"{pose}.png"

    if not path.is_file():
        raise FileNotFoundError(path)

    return path


def render_mascot(
    pose: str = "studying",
    width: int = 120,
    caption: str | None = None,
    decorative: bool = False,
) -> None:
    """Display Scribble using the active theme."""

    if (
        type(width) is not int
        or not 32 <= width <= 512
    ):
        raise ValueError(
            "Mascot width must be between 32 and 512 pixels."
        )

    path = get_mascot_path(pose)

    if not decorative:
        st.image(
            str(path),
            width=width,
            caption=caption,
        )
        return

    encoded_image = b64encode(
        path.read_bytes()
    ).decode("ascii")

    caption_html = (
        f'<figcaption>{escape(caption)}</figcaption>'
        if caption
        else ""
    )

    st.html(
        f"""
        <figure class="ss-mascot">
            <img
                src="data:image/png;base64,{encoded_image}"
                alt=""
                width="{width}"
                height="{width}"
                class="ss-mascot-image"
            >
            {caption_html}
        </figure>
        """
    )
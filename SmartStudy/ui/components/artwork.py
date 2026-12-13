"""Shared rendering utilities for SmartStudy artwork."""

from base64 import b64encode
from functools import lru_cache
from html import escape
from io import BytesIO
from pathlib import Path

from PIL import Image

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[2]

ASSET_ROOT = PROJECT_ROOT / "assets"

SUPPORTED_CATEGORIES = {
    "mascot": frozenset({
        "studying",
        "thinking",
        "celebrating",
        "waiting",
        "resting",
    }),
    "illustrations": frozenset({
        "books",
        "coffee_books",
        "journal",
        "planner",
        "stationery",
        "wave",
    }),
}

SUPPORTED_THEMES = frozenset({
    "light",
    "dark",
})


def resolve_artwork(
    category: str,
    name: str,
    theme: str,
) -> Path:
    """Resolve an approved local artwork asset."""

    if category not in SUPPORTED_CATEGORIES:
        raise ValueError("Unsupported artwork category.")

    if name not in SUPPORTED_CATEGORIES[category]:
        raise ValueError("Unsupported artwork name.")

    if theme not in SUPPORTED_THEMES:
        raise ValueError("Unsupported artwork theme.")

    path = (
        ASSET_ROOT
        / category
        / theme
        / f"{name}.png"
    )

    if not path.is_file():
        raise FileNotFoundError(path)

    return path


def crop_transparent_padding(
    image: Image.Image,
    padding: int = 8,
) -> Image.Image:
    """Remove excess transparent margins without distortion."""

    if type(padding) is not int or padding < 0:
        raise ValueError("Padding must be a non-negative integer.")

    rgba = image.convert("RGBA")

    bounds = rgba.getchannel("A").getbbox()

    if bounds is None:
        return rgba

    left, top, right, bottom = bounds

    return rgba.crop((
        max(0, left - padding),
        max(0, top - padding),
        min(rgba.width, right + padding),
        min(rgba.height, bottom + padding),
    ))


@lru_cache(maxsize=64)
def encode_artwork(
    category: str,
    name: str,
    theme: str,
) -> str:
    """Prepare and cache optimized PNG artwork."""

    path = resolve_artwork(
        category,
        name,
        theme,
    )

    with Image.open(path) as source:
        image = crop_transparent_padding(source)

    buffer = BytesIO()

    image.save(
        buffer,
        format="PNG",
        optimize=True,
    )

    return b64encode(
        buffer.getvalue()
    ).decode("ascii")


def artwork_html(
    category: str,
    name: str,
    width: int = 160,
    alt: str = "",
) -> str:
    """Build browser-adaptive artwork HTML."""

    if type(width) is not int or not 32 <= width <= 1024:
        raise ValueError(
            "Artwork width must be between 32 and 1024 pixels."
        )

    light_image = encode_artwork(
        category,
        name,
        "light",
    )

    dark_image = encode_artwork(
        category,
        name,
        "dark",
    )

    safe_alt = escape(alt, quote=True)

    accessibility = (
        f'role="img" aria-label="{safe_alt}"'
        if alt
        else 'aria-hidden="true"'
    )

    return f"""
    <span
        class="ss-adaptive-artwork"
        {accessibility}
        style="
            --ss-artwork-width: {width}px;
            --ss-artwork-light: url('data:image/png;base64,{light_image}');
            --ss-artwork-dark: url('data:image/png;base64,{dark_image}');
        "
    ></span>
    """


def render_artwork(
    category: str,
    name: str,
    width: int = 160,
    alt: str = "",
) -> None:
    """Render optimized theme-adaptive artwork."""

    st.html(
        artwork_html(
            category=category,
            name=name,
            width=width,
            alt=alt,
        )
    )
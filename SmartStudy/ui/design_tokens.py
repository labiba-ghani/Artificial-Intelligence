
"""Centralized visual design tokens for SmartStudy."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Final


@dataclass(frozen=True, slots=True)
class ThemePalette:
    """Immutable semantic colour palette."""

    name: str
    background: str
    surface: str
    surface_alt: str
    primary: str
    primary_text: str
    secondary: str
    accent: str
    text: str
    muted_text: str
    border: str
    success: str
    warning: str
    error: str
    info: str
    chart_colors: tuple[str, ...]


LIGHT_THEME: Final = ThemePalette(
    name="Cozy Morning",
    background="#FAF7EB",
    surface="#FFFFFF",
    surface_alt="#A5CCE5",
    primary="#214D3B",
    primary_text="#FAF7EB",
    secondary="#52768B",
    accent="#E9BCAF",
    text="#302D2A",
    muted_text="#52616B",
    border="#D6D5C9",
    success="#214D3B",
    warning="#86540E",
    error="#A43838",
    info="#365E78",
    chart_colors=(
        "#52768B",
        "#214D3B",
        "#B66F60",
        "#86713D",
        "#796B91",
    ),
)


DARK_THEME: Final = ThemePalette(
    name="Midnight Library",
    background="#19252E",
    surface="#263944",
    surface_alt="#304651",
    primary="#A5CCE5",
    primary_text="#19252E",
    secondary="#92B6A0",
    accent="#D6A39A",
    text="#F5EFDF",
    muted_text="#B6C5CC",
    border="#465D69",
    success="#92B6A0",
    warning="#E8C580",
    error="#F0A09A",
    info="#A5CCE5",
    chart_colors=(
        "#A5CCE5",
        "#92B6A0",
        "#D6A39A",
        "#E8C580",
        "#C1B1DD",
    ),
)


THEMES: Final = MappingProxyType({
    "light": LIGHT_THEME,
    "dark": DARK_THEME,
})


FONT_FAMILIES: Final = MappingProxyType({
    "brand": "Caveat",
    "heading": "Lora",
    "body": "DM Sans",
    "code": "monospace",
})


SPACING: Final = MappingProxyType({
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 32,
    "2xl": 48,
})


BORDER_RADIUS: Final = MappingProxyType({
    "sm": 8,
    "md": 12,
    "lg": 20,
    "xl": 28,
    "pill": 999,
})


FONT_SIZES: Final = MappingProxyType({
    "caption": 12,
    "small": 14,
    "body": 16,
    "subtitle": 20,
    "heading": 28,
    "display": 40,
})


TRANSITIONS: Final = MappingProxyType({
    "fast": 120,
    "normal": 200,
    "slow": 300,
})


BREAKPOINTS: Final = MappingProxyType({
    "mobile": 640,
    "tablet": 1024,
    "desktop": 1280,
})


def get_theme_palette(mode: str) -> ThemePalette:
    """Return the palette for a resolved light or dark theme."""

    if mode not in THEMES:
        raise ValueError(
            "Theme mode must be 'light' or 'dark'."
        )

    return THEMES[mode]


"""Tests for SmartStudy visual design foundations."""

import re
import tomllib

from dataclasses import FrozenInstanceError, fields
from pathlib import Path

import pytest

from ui.design_tokens import (
    BORDER_RADIUS,
    DARK_THEME,
    FONT_FAMILIES,
    LIGHT_THEME,
    SPACING,
    THEMES,
    get_theme_palette,
)


ROOT = Path(__file__).resolve().parents[1]

HEX_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_theme_palette_lookup(mode):
    assert get_theme_palette(mode) is THEMES[mode]


@pytest.mark.parametrize("mode", ["system", "", "invalid"])
def test_unresolved_theme_is_rejected(mode):
    with pytest.raises(ValueError):
        get_theme_palette(mode)


@pytest.mark.parametrize("palette", [LIGHT_THEME, DARK_THEME])
def test_palette_is_immutable(palette):
    with pytest.raises(FrozenInstanceError):
        palette.background = "#000000"


@pytest.mark.parametrize("palette", [LIGHT_THEME, DARK_THEME])
def test_palette_contains_valid_hex_colors(palette):
    for field in fields(palette):
        value = getattr(palette, field.name)

        if field.name == "name":
            continue

        if field.name == "chart_colors":
            assert len(value) >= 5

            for color in value:
                assert HEX_PATTERN.fullmatch(color)

        else:
            assert HEX_PATTERN.fullmatch(value)


def test_theme_names():
    assert LIGHT_THEME.name == "Cozy Morning"
    assert DARK_THEME.name == "Midnight Library"


def test_approved_font_families():
    assert FONT_FAMILIES["brand"] == "Caveat"
    assert FONT_FAMILIES["heading"] == "Lora"
    assert FONT_FAMILIES["body"] == "DM Sans"


def test_spacing_scale():
    values = list(SPACING.values())

    assert values == sorted(values)
    assert all(value > 0 for value in values)


def test_border_radius_scale():
    values = list(BORDER_RADIUS.values())

    assert values == sorted(values)


def load_config():
    with (ROOT / ".streamlit" / "config.toml").open("rb") as file:
        return tomllib.load(file)


def test_upload_limit_is_preserved():
    assert load_config()["server"]["maxUploadSize"] == 100


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_native_theme_matches_design_tokens(mode):
    config = load_config()["theme"][mode]
    palette = get_theme_palette(mode)

    assert config["primaryColor"] == palette.primary
    assert config["backgroundColor"] == palette.background
    assert config["secondaryBackgroundColor"] == palette.surface
    assert config["textColor"] == palette.text
    assert config["borderColor"] == palette.border

    assert (
        config["chartCategoricalColors"]
        == list(palette.chart_colors)
    )


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_sidebar_theme_is_configured(mode):
    sidebar = load_config()["theme"][mode]["sidebar"]

    required = {
        "primaryColor",
        "backgroundColor",
        "secondaryBackgroundColor",
        "textColor",
        "borderColor",
    }

    assert required.issubset(sidebar)

    for key in required:
        assert HEX_PATTERN.fullmatch(sidebar[key])


def relative_luminance(color):
    """Calculate WCAG relative luminance."""

    channels = [
        int(color[index:index + 2], 16) / 255
        for index in (1, 3, 5)
    ]

    linear = [
        value / 12.92
        if value <= 0.04045
        else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]

    return (
        0.2126 * linear[0]
        + 0.7152 * linear[1]
        + 0.0722 * linear[2]
    )


def contrast_ratio(first, second):
    luminances = sorted([
        relative_luminance(first),
        relative_luminance(second),
    ])

    return (
        (luminances[1] + 0.05)
        / (luminances[0] + 0.05)
    )


@pytest.mark.parametrize("palette", [LIGHT_THEME, DARK_THEME])
@pytest.mark.parametrize(
    "foreground,background",
    [
        ("text", "background"),
        ("text", "surface"),
        ("muted_text", "background"),
        ("muted_text", "surface"),
        ("primary_text", "primary"),
        ("success", "background"),
        ("warning", "background"),
        ("error", "background"),
        ("info", "background"),
    ],
)
def test_accessible_text_contrast(
    palette,
    foreground,
    background,
):
    ratio = contrast_ratio(
        getattr(palette, foreground),
        getattr(palette, background),
    )

    assert ratio >= 4.5, (
        f"{palette.name}: "
        f"{foreground}/{background} "
        f"contrast is {ratio:.2f}:1"
    )

def test_static_font_serving_is_enabled():
    assert load_config()["server"]["enableStaticServing"]


def test_native_font_configuration():
    theme = load_config()["theme"]

    assert theme["font"] == "DM Sans"
    assert theme["headingFont"] == "Lora"
    assert theme["codeFont"] == "monospace"


@pytest.mark.parametrize(
    "family,folder,filename",
    [
        (
            "Caveat",
            "caveat",
            "Caveat-Variable.ttf",
        ),
        (
            "Lora",
            "lora",
            "Lora-Variable.ttf",
        ),
        (
            "DM Sans",
            "dmsans",
            "DMSans-Variable.ttf",
        ),
    ],
)
def test_local_font_assets(family, folder, filename):
    original = ROOT / "assets" / "fonts" / folder / filename

    served = ROOT / "static" / "fonts" / filename

    license_file = (
        ROOT / "assets" / "fonts" / folder / "OFL.txt"
    )

    assert original.is_file()
    assert served.is_file()
    assert license_file.is_file()

    assert original.read_bytes() == served.read_bytes()

    assert "SIL OPEN FONT LICENSE" in (
        license_file.read_text(encoding="utf-8")
    )

    font_faces = load_config()["theme"]["fontFaces"]

    matching = [
        face
        for face in font_faces
        if face["family"] == family
    ]

    assert len(matching) == 1

    assert matching[0]["url"] == (
        f"app/static/fonts/{filename}"
    )


def test_base_stylesheet_exists():
    stylesheet = ROOT / "ui" / "styles" / "base.css"

    assert stylesheet.is_file()

    content = stylesheet.read_text(encoding="utf-8")

    assert "--ss-font-brand" in content
    assert "--ss-font-heading" in content
    assert "--ss-font-body" in content
    assert "prefers-reduced-motion" in content


def test_unapproved_stylesheet_is_rejected():
    from ui.theme import load_stylesheet

    with pytest.raises(ValueError):
        load_stylesheet("../../app.py")


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_active_theme_palette(mode, monkeypatch):
    from ui import theme

    monkeypatch.setattr(
        theme,
        "get_active_theme_mode",
        lambda: mode,
    )

    assert (
        theme.get_active_palette()
        is get_theme_palette(mode)
    )

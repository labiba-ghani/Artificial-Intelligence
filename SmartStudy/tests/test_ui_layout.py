"""Tests for the SmartStudy application shell."""

from pathlib import Path
from unittest.mock import patch

from ui import theme


ROOT = Path(__file__).resolve().parents[1]

LAYOUT_FILE = ROOT / "ui" / "styles" / "layout.css"


def test_layout_stylesheet_exists():

    assert LAYOUT_FILE.is_file()

    assert LAYOUT_FILE.stat().st_size > 0


def test_layout_stylesheet_can_be_loaded():

    with patch("ui.theme.st.html") as render:

        theme.load_stylesheet("layout.css")

        render.assert_called_once()

        content = render.call_args.args[0]

        assert "<style>" in content
        assert "--shell-sidebar-width" in content


def test_shared_stylesheet_order():

    with patch(
        "ui.theme.load_stylesheet"
    ) as load:

        theme.apply_theme()

        filenames = [
            call.args[0]
            for call in load.call_args_list
        ]

        assert filenames == [
            "base.css",
            "components.css",
            "responsive.css",
            "layout.css",
        ]


def test_home_stylesheet_is_page_specific():

    with patch(
        "ui.theme.load_stylesheet"
    ) as load:

        theme.apply_theme()

        filenames = [
            call.args[0]
            for call in load.call_args_list
        ]

        assert "home.css" not in filenames


def test_layout_has_adaptive_colours():

    content = LAYOUT_FILE.read_text(
        encoding="utf-8"
    )

    assert "light-dark(" in content


def test_layout_has_keyboard_focus_styles():

    content = LAYOUT_FILE.read_text(
        encoding="utf-8"
    )

    assert ":focus-visible" in content


def test_layout_has_responsive_styles():

    content = LAYOUT_FILE.read_text(
        encoding="utf-8"
    )

    assert "max-width: 768px" in content


def test_layout_respects_reduced_motion():

    content = LAYOUT_FILE.read_text(
        encoding="utf-8"
    )

    assert "prefers-reduced-motion" in content
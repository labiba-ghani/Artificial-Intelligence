
"""Tests for SmartStudy branding and mascot components."""

from unittest.mock import patch

import pytest

from ui.components.mascot import (
    get_mascot_path,
    render_mascot,
)


@pytest.mark.parametrize(
    "theme",
    ["light", "dark"],
)
@pytest.mark.parametrize(
    "pose",
    [
        "studying",
        "thinking",
        "celebrating",
        "waiting",
        "resting",
    ],
)
def test_mascot_assets_exist(theme, pose):

    path = get_mascot_path(
        pose=pose,
        theme=theme,
    )

    assert path.is_file()
    assert path.suffix == ".png"
    assert path.parent.name == theme
    assert path.stem == pose

    assert path.read_bytes()[:8] == (
        b"\x89PNG\r\n\x1a\n"
    )


@pytest.mark.parametrize(
    "pose",
    ["unknown", "../studying", ""],
)
def test_invalid_mascot_pose(pose):

    with pytest.raises(ValueError):
        get_mascot_path(
            pose=pose,
            theme="light",
        )


@pytest.mark.parametrize(
    "theme",
    ["unknown", "../light", ""],
)
def test_invalid_mascot_theme(theme):

    with pytest.raises(ValueError):
        get_mascot_path(
            pose="studying",
            theme=theme,
        )


@pytest.mark.parametrize(
    "theme",
    ["light", "dark"],
)
def test_mascot_uses_active_theme(theme):

    with patch(
        "ui.components.mascot.get_active_theme_mode",
        return_value=theme,
    ):
        path = get_mascot_path("studying")

    assert path.parent.name == theme


@pytest.mark.parametrize(
    "width",
    [0, -10, 31, 513, "120"],
)
def test_invalid_mascot_width(width):

    with pytest.raises(ValueError):
        render_mascot(width=width)


def test_mascot_rendering():

    with (
        patch(
            "ui.components.mascot.get_active_theme_mode",
            return_value="dark",
        ),
        patch(
            "ui.components.mascot.st.image"
        ) as mock_image,
    ):
        render_mascot(
            pose="studying",
            width=110,
        )

    mock_image.assert_called_once()

    args, kwargs = mock_image.call_args

    assert "studying.png" in args[0]
    assert kwargs["width"] == 110


def test_branding_rendering():

    from ui.components.branding import render_branding

    with patch(
        "ui.components.branding.st.html"
    ) as mock_html:

        render_branding()

    content = mock_html.call_args.args[0]

    assert "SmartStudy" in content
    assert "Small steps. Big discoveries." in content
    assert "ss-brand-name" in content


@pytest.mark.parametrize(
    "provider",
    ["groq", "ollama"],
)
def test_provider_status_rendering(provider):

    from ui.components.branding import (
        render_provider_status,
    )

    with (
        patch(
            "ui.components.branding.get_provider",
            return_value=provider,
        ),
        patch(
            "ui.components.branding.st.html"
        ) as mock_html,
    ):
        render_provider_status()

    content = mock_html.call_args.args[0]

    assert provider.capitalize() in content
    assert "Active AI Provider" in content
    assert "ss-provider-card" in content


def test_provider_html_is_escaped():

    from ui.components.branding import (
        render_provider_status,
    )

    with (
        patch(
            "ui.components.branding.get_provider",
            return_value="<script>alert(1)</script>",
        ),
        patch(
            "ui.components.branding.st.html"
        ) as mock_html,
    ):
        render_provider_status()

    content = mock_html.call_args.args[0]

    assert "<script>" not in content
    assert "&lt;script&gt;" in content
def test_decorative_mascot_rendering():

    with (
        patch(
            "ui.components.mascot.get_active_theme_mode",
            return_value="dark",
        ),
        patch(
            "ui.components.mascot.st.html"
        ) as mock_html,
        patch(
            "ui.components.mascot.st.image"
        ) as mock_image,
    ):
        render_mascot(
            pose="studying",
            width=96,
            decorative=True,
        )

    mock_image.assert_not_called()
    mock_html.assert_called_once()

    content = mock_html.call_args.args[0]

    assert "data:image/png;base64," in content
    assert 'width="96"' in content
    assert 'alt=""' in content
    assert "ss-mascot-image" in content


def test_decorative_mascot_caption_is_escaped():

    with (
        patch(
            "ui.components.mascot.get_active_theme_mode",
            return_value="light",
        ),
        patch(
            "ui.components.mascot.st.html"
        ) as mock_html,
    ):
        render_mascot(
            caption="<script>alert(1)</script>",
            decorative=True,
        )

    content = mock_html.call_args.args[0]

    assert "<script>" not in content
    assert "&lt;script&gt;" in content


@pytest.mark.parametrize(
    "width",
    [True, False, 96.5, None],
)
def test_invalid_decorative_mascot_width(width):

    with pytest.raises(ValueError):
        render_mascot(
            width=width,
            decorative=True,
        )
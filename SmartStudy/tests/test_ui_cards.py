"""Tests for reusable academic dashboard components."""

from unittest.mock import patch
import re
import pytest

from ui.components.cards import (
    render_stat_card,
    render_quick_action,
    validate_accent,
)

from ui.components.illustrations import (
    get_illustration_path,
    render_illustration,
)

from ui.components.feedback import (
    render_empty_state,
    render_encouragement,
)


@pytest.mark.parametrize(
    "accent",
    ["blue", "blush", "green", "neutral"],
)
def test_supported_card_accents(accent):
    validate_accent(accent)


@pytest.mark.parametrize(
    "accent",
    ["purple", "", "../blue"],
)
def test_invalid_card_accents(accent):

    with pytest.raises(ValueError):
        validate_accent(accent)


def test_stat_card_rendering():

    with patch(
        "ui.components.cards.st.html"
    ) as mock_html:

        render_stat_card(
            label="Completed Quizzes",
            value=7,
            icon="✓",
            description="Keep practising",
            accent="green",
        )

    content = mock_html.call_args.args[0]

    assert "Completed Quizzes" in content
    assert re.search(
    r'<div class="ss-stat-value">\s*7\s*</div>',
    content,
    )
    assert "Keep practising" in content
    assert "ss-accent-green" in content


def test_stat_card_escapes_html():

    with patch(
        "ui.components.cards.st.html"
    ) as mock_html:

        render_stat_card(
            label="<script>alert(1)</script>",
            value="<b>7</b>",
            icon="<img>",
        )

    content = mock_html.call_args.args[0]

    assert "<script>" not in content
    assert "<b>7</b>" not in content
    assert "<img>" not in content

    assert "&lt;script&gt;" in content
    assert "&lt;b&gt;7&lt;/b&gt;" in content


def test_quick_action_navigation():

    with (
        patch(
            "ui.components.cards.st.container"
        ),
        patch(
            "ui.components.cards.st.html"
        ),
        patch(
            "ui.components.cards.st.page_link"
        ) as mock_link,
    ):

        render_quick_action(
            title="Ask SmartStudy",
            description="Explore a new topic",
            page="ui/pages/assistant.py",
            icon="✦",
            key="assistant",
        )

    mock_link.assert_called_once()

    args, kwargs = mock_link.call_args

    assert args[0] == "ui/pages/assistant.py"
    assert kwargs["label"] == "Get started"


@pytest.mark.parametrize(
    "page",
    [
        "../../app.py",
        "unknown.py",
        "https://example.com",
    ],
)
def test_invalid_quick_action_destination(page):

    with pytest.raises(ValueError):

        render_quick_action(
            title="Invalid",
            description="Invalid destination",
            page=page,
            icon="!",
            key="invalid",
        )


@pytest.mark.parametrize(
    "theme",
    ["light", "dark"],
)
@pytest.mark.parametrize(
    "name",
    [
        "books",
        "coffee_books",
        "journal",
        "planner",
        "stationery",
        "wave",
    ],
)
def test_illustration_assets(theme, name):

    path = get_illustration_path(
        name=name,
        theme=theme,
    )

    assert path.is_file()
    assert path.parent.name == theme
    assert path.stem == name

    assert path.read_bytes()[:8] == (
        b"\x89PNG\r\n\x1a\n"
    )


@pytest.mark.parametrize(
    "name",
    ["unknown", "../books", ""],
)
def test_invalid_illustration_name(name):

    with pytest.raises(ValueError):
        get_illustration_path(
            name,
            theme="light",
        )


@pytest.mark.parametrize(
    "theme",
    ["system", "../light", ""],
)
def test_invalid_illustration_theme(theme):

    with pytest.raises(ValueError):
        get_illustration_path(
            "books",
            theme=theme,
        )


@pytest.mark.parametrize(
    "theme",
    ["light", "dark"],
)
def test_illustration_uses_active_theme(theme):

    with patch(
        "ui.components.illustrations.get_active_theme_mode",
        return_value=theme,
    ):

        path = get_illustration_path("books")

    assert path.parent.name == theme


@pytest.mark.parametrize(
    "width",
    [0, 31, 1025, -1, "120", True],
)
def test_invalid_illustration_width(width):

    with pytest.raises(ValueError):
        render_illustration(
            "books",
            width=width,
        )


def test_illustration_rendering():

    with (
        patch(
            "ui.components.illustrations.get_active_theme_mode",
            return_value="dark",
        ),
        patch(
            "ui.components.illustrations.st.html"
        ) as mock_html,
    ):

        render_illustration(
            "books",
            width=160,
            alt="Academic books",
        )

    content = mock_html.call_args.args[0]

    assert "data:image/png;base64," in content
    assert 'width="160"' in content
    assert 'alt="Academic books"' in content


def test_empty_state_rendering():

    with (
        patch(
            "ui.components.feedback.st.container"
        ),
        patch(
            "ui.components.feedback.render_illustration"
        ) as mock_illustration,
        patch(
            "ui.components.feedback.st.html"
        ) as mock_html,
    ):

        render_empty_state(
            title="Start your journey",
            description="Complete your first quiz.",
            illustration="journal",
        )

    mock_illustration.assert_called_once_with(
        name="journal",
        width=130,
    )

    content = mock_html.call_args.args[0]

    assert "Start your journey" in content
    assert "Complete your first quiz." in content


def test_encouragement_escapes_html():

    with patch(
        "ui.components.feedback.st.html"
    ) as mock_html:

        render_encouragement(
            "<script>alert(1)</script>"
        )

    content = mock_html.call_args.args[0]

    assert "<script>" not in content
    assert "&lt;script&gt;" in content
"""Tests for optimized SmartStudy artwork rendering."""

from base64 import b64decode
from io import BytesIO

import pytest

from PIL import Image, ImageDraw

from ui.components.artwork import (
    SUPPORTED_CATEGORIES,
    artwork_html,
    crop_transparent_padding,
    encode_artwork,
    resolve_artwork,
)


@pytest.mark.parametrize("theme", ["light", "dark"])
@pytest.mark.parametrize(
    "category,name",
    [
        (category, name)
        for category, names in SUPPORTED_CATEGORIES.items()
        for name in sorted(names)
    ],
)
def test_approved_artwork_exists(
    category,
    name,
    theme,
):
    path = resolve_artwork(
        category,
        name,
        theme,
    )

    assert path.is_file()


@pytest.mark.parametrize(
    "category,name,theme",
    [
        ("unknown", "books", "light"),
        ("mascot", "../studying", "light"),
        ("illustrations", "unknown", "dark"),
        ("mascot", "studying", "../dark"),
        ("mascot", "studying", "system"),
    ],
)
def test_invalid_artwork_is_rejected(
    category,
    name,
    theme,
):
    with pytest.raises(ValueError):
        resolve_artwork(
            category,
            name,
            theme,
        )


def test_transparent_padding_is_cropped():

    image = Image.new(
        "RGBA",
        (200, 200),
        (0, 0, 0, 0),
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (50, 60, 149, 139),
        fill=(255, 0, 0, 255),
    )

    cropped = crop_transparent_padding(
        image,
        padding=0,
    )

    assert cropped.size == (100, 80)

    assert image.size == (200, 200)


def test_crop_preserves_safe_padding():

    image = Image.new(
        "RGBA",
        (100, 100),
        (0, 0, 0, 0),
    )

    draw = ImageDraw.Draw(image)

    draw.rectangle(
        (30, 30, 69, 69),
        fill=(255, 0, 0, 255),
    )

    cropped = crop_transparent_padding(
        image,
        padding=8,
    )

    assert cropped.size == (56, 56)


def test_fully_transparent_image():

    image = Image.new(
        "RGBA",
        (100, 100),
        (0, 0, 0, 0),
    )

    cropped = crop_transparent_padding(image)

    assert cropped.size == image.size


@pytest.mark.parametrize("padding", [-1, True, 1.5])
def test_invalid_padding(padding):

    image = Image.new("RGBA", (100, 100))

    with pytest.raises(ValueError):
        crop_transparent_padding(
            image,
            padding=padding,
        )


@pytest.mark.parametrize("theme", ["light", "dark"])
def test_encoded_artwork_is_valid_png(theme):

    encoded = encode_artwork(
        "mascot",
        "studying",
        theme,
    )

    data = b64decode(encoded)

    with Image.open(BytesIO(data)) as image:

        assert image.format == "PNG"
        assert image.mode == "RGBA"

        assert image.width <= 512
        assert image.height <= 512


def test_planner_padding_is_reduced():

    encoded = encode_artwork(
        "illustrations",
        "planner",
        "light",
    )

    with Image.open(
        BytesIO(b64decode(encoded))
    ) as image:

        assert image.width < 300
        assert image.height < 300


def test_artwork_contains_both_themes():

    content = artwork_html(
        "mascot",
        "studying",
        width=280,
    )

    assert "ss-artwork-light" in content
    assert "ss-artwork-dark" in content

    assert content.count(
        "data:image/png;base64,"
    ) == 2

    assert "--ss-artwork-width: 280px" in content


def test_artwork_escapes_alt_text():

    content = artwork_html(
        "illustrations",
        "books",
        alt='"><script>alert(1)</script>',
    )

    assert "<script>" not in content
    assert "&lt;script&gt;" in content


@pytest.mark.parametrize(
    "width",
    [0, 31, 1025, -1, True, "120"],
)
def test_invalid_artwork_width(width):

    with pytest.raises(ValueError):
        artwork_html(
            "mascot",
            "studying",
            width=width,
        )


def test_artwork_encoding_is_cached():

    encode_artwork.cache_clear()

    encode_artwork(
        "mascot",
        "studying",
        "light",
    )

    encode_artwork(
        "mascot",
        "studying",
        "light",
    )

    assert encode_artwork.cache_info().hits == 1
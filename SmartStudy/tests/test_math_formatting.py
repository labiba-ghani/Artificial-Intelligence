from ui.components.math_formatting import format_math_markdown


def test_inline_math():
    assert format_math_markdown(r"\(x^2\)") == "$x^2$"


def test_display_math():
    result = format_math_markdown(r"\[\frac{1}{2}\]")
    assert "$$" in result
    assert r"\frac{1}{2}" in result


def test_plain_text():
    assert format_math_markdown("Hello") == "Hello"


def test_existing_math():
    assert format_math_markdown("$x^2$") == "$x^2$"


def test_inline_code_preserved():
    content = r"`\(x\)`"
    assert format_math_markdown(content) == content


def test_code_block_preserved():
    content = "```python\n" + r"\(x\)" + "\n```"
    assert format_math_markdown(content) == content


def test_multiple_expressions():
    assert format_math_markdown(
        r"\(x\) and \(y\)"
    ) == "$x$ and $y$"


def test_empty_content():
    assert format_math_markdown("") == ""

def test_learning_notation_subscripts():
    assert format_math_markdown(
        "Action_t and State_2"
    ) == "Action\u209c and State\u2082"


def test_learning_notation_preserves_inline_code():
    content = "`Action_t`"
    assert format_math_markdown(content) == content


def test_learning_notation_preserves_existing_math():
    content = "$Action_t$"
    assert format_math_markdown(content) == content


def test_learning_notation_preserves_identifiers():
    content = "get_user Action_total"
    assert format_math_markdown(content) == content

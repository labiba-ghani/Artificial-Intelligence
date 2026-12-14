"""Presentation-only formatting for mathematical notation."""

import re


def format_math_markdown(content: str) -> str:
    """Convert LaTeX delimiters outside Markdown code spans."""

    if not isinstance(content, str):
        raise TypeError("Content must be a string.")

    parts = re.split(
        r"(```[\s\S]*?```|~~~[\s\S]*?~~~|`[^`\n]*`)",
        content,
    )

    for index in range(0, len(parts), 2):
        text = parts[index]

        text = re.sub(
            r"\\\[(.*?)\\\]",
            lambda match: "\n\n$$\n" + match.group(1).strip() + "\n$$\n\n",
            text,
            flags=re.DOTALL,
        )

        text = re.sub(
            r"\\\((.*?)\\\)",
            lambda match: "$" + match.group(1) + "$",
            text,
        )

        parts[index] = text

    return "".join(parts)

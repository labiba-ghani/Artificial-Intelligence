"""Presentation-only formatting for mathematical notation."""

import re


_SUBSCRIPT_TRANSLATION = str.maketrans(
    "tn0123456789",
    "\u209c\u2099\u2080\u2081\u2082\u2083\u2084"
    "\u2085\u2086\u2087\u2088\u2089",
)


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

        # Preserve existing mathematical expressions while formatting
        # common unmarked AI learning notation in ordinary prose.
        fragments = re.split(
            r"(\$\$[\s\S]*?\$\$|\$[^$\n]*\$)",
            text,
        )

        for position in range(0, len(fragments), 2):
            fragments[position] = re.sub(
                r"(?<![\w\\])"
                r"(Action|State|Reward|Observation)"
                r"_([tn]|[0-9]+)(?!\w)",
                lambda match: (
                    match.group(1)
                    + match.group(2).translate(
                        _SUBSCRIPT_TRANSLATION
                    )
                ),
                fragments[position],
            )

        parts[index] = "".join(fragments)

    return "".join(parts)

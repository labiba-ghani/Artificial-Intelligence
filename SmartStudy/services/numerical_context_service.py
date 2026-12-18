"""Preserve numerical inputs during contextual simplification."""

import re


ASSIGNMENT_PATTERN = re.compile(
    r"(?<!\w)"
    r"([a-zA-Z][a-zA-Z0-9_]*(?:\([a-zA-Z0-9_]+\))?)"
    r"\s*=\s*"
    r"([+-]?\d+(?:\.\d+)?)"
    r"(?!\w|\.\d|\s*[/+*^\u2212-])"
)


def extract_numerical_assignments(text):
    """Extract explicit variable-to-number assignments."""

    if not isinstance(text, str):
        return ()

    return tuple(
        (variable, value)
        for variable, value in ASSIGNMENT_PATTERN.findall(text)
    )


def is_simplification_request(question):
    """Recognize requests to simplify an existing explanation."""

    if not isinstance(question, str):
        return False

    text = " ".join(question.casefold().split())
    text = text.rstrip("?.!")

    text = re.sub(
        r"^(?:please|can you|could you|would you)\s+",
        "",
        text,
    )

    patterns = (
        r"explain (?:it|this|that) (?:more )?simply",
        r"explain (?:it|this|that) in simpler terms",
        r"make (?:it|this|that) simpler",
        r"simplify (?:it|this|that)",
        r"simpler",
    )

    return any(
        re.fullmatch(pattern, text)
        for pattern in patterns
    )


def resolve_numerical_followup(question, context):
    """Retain the original numerical problem without AI rewriting."""

    if not context:
        return None

    if not is_simplification_request(question):
        return None

    original_question = context[-1].question.strip()

    if not extract_numerical_assignments(original_question):
        return None

    # Avoid treating personalized learning requests
    # as ordinary academic numerical problems.
    if re.search(
        r"\b(my|our|personalized)\b",
        original_question,
        flags=re.IGNORECASE,
    ):
        return None

    return (
        "Explain the following numerical problem in simpler terms. "
        "Preserve every original numerical value and condition. "
        "Do not substitute different values or introduce a new example. "
        "Recalculate the answer using the original inputs.\n\n"
        f"Original problem:\n{original_question}"
    )
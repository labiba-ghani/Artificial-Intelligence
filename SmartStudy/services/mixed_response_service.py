"""Generate independent academic content for mixed learning requests."""

import re

from agent.academic_instructions import (
    ACADEMIC_PRECISION_INSTRUCTION,
)
from services.ai_provider import ask_ai


def extract_academic_request(question: str) -> str | None:
    """Extract a clearly identifiable academic portion."""

    if not isinstance(question, str):
        return None

    parts = re.split(
        r"\s+(?:and|then|also)\s+",
        question.strip(),
        flags=re.IGNORECASE,
    )

    academic_parts = []

    for part in parts:

        if not re.match(
            r"^(explain|define|compare|describe|calculate|solve|teach)\b",
            part,
            flags=re.IGNORECASE,
        ):
            continue

        if re.search(
            r"\b(my|me|personalized)\b",
            part,
            flags=re.IGNORECASE,
        ):
            continue

        academic_parts.append(part.strip())

    if not academic_parts:
        return None

    return " and ".join(academic_parts)


def generate_academic_explanation(question, provider="groq"):
    """Generate academic content without supplying learning records."""

    academic_request = extract_academic_request(question)

    if not academic_request:
        return None

    prompt = f"""
Provide a technically accurate academic explanation.

REQUIREMENTS:
- Answer only the academic request below.
- Use clear, beginner-friendly language.
- State important assumptions and theoretical conditions.
- Check definitions, formulas and numerical calculations.
- Do not invent citations or references.
- Do not infer or invent personal learning statistics.
- Do not generate personalized recommendations or study plans.
- Acknowledge uncertainty where necessary.

{ACADEMIC_PRECISION_INSTRUCTION}

ACADEMIC REQUEST:
{academic_request}
"""

    response = ask_ai(prompt, provider=provider)

    if not isinstance(response, str) or not response.strip():
        return None

    return response.strip()


def combine_mixed_response(academic_answer, learning_answer):
    """Keep academic content separate from verified learning results."""

    if not academic_answer:
        return learning_answer

    return (
        "## Academic Explanation\n\n"
        f"{academic_answer}\n\n"
        "---\n\n"
        f"{learning_answer}"
    )

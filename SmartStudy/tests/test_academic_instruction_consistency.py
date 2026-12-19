"""Verify consistent academic guidance across answering paths."""

from unittest.mock import patch

import pytest

from agent.academic_instructions import (
    ACADEMIC_PRECISION_INSTRUCTION,
)
from agent.system_prompt import SYSTEM_MESSAGE

from services.academic_routing_service import (
    ACADEMIC_ANSWER_INSTRUCTION,
    build_direct_academic_messages,
)
from services.mixed_response_service import (
    generate_academic_explanation,
)


def test_system_prompt_contains_shared_instructions():

    assert (
        ACADEMIC_PRECISION_INSTRUCTION
        in SYSTEM_MESSAGE["content"]
    )


def test_direct_academic_prompt_contains_shared_instructions():

    assert (
        ACADEMIC_PRECISION_INSTRUCTION
        in ACADEMIC_ANSWER_INSTRUCTION
    )


def test_direct_messages_preserve_original_input():

    messages = [
        {
            "role": "system",
            "content": "Original instructions",
        },
        {
            "role": "user",
            "content": "Explain BFS.",
        },
    ]

    prepared = build_direct_academic_messages(messages)

    assert (
        ACADEMIC_PRECISION_INSTRUCTION
        in prepared[0]["content"]
    )

    assert messages[0]["content"] == "Original instructions"

    assert prepared[-1] == messages[-1]


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_mixed_academic_response_uses_shared_instructions(
    provider,
):

    with patch(
        "services.mixed_response_service.ask_ai",
        return_value="A primary key identifies a row.",
    ) as mock_ai:

        result = generate_academic_explanation(
            "Explain primary keys and recommend "
            "what I should revise.",
            provider=provider,
        )

        assert result == "A primary key identifies a row."

        prompt = mock_ai.call_args.args[0]

        assert ACADEMIC_PRECISION_INSTRUCTION in prompt

        assert "Explain primary keys" in prompt

        assert (
            mock_ai.call_args.kwargs["provider"]
            == provider
        )


@pytest.mark.parametrize(
    "requirement",
    [
        "FIFO queue ordering",
        "rear of the queue",
        "DFS does not guarantee a shortest path",
        "minimal superkey",
        "Foreign-key values need not be unique",
        "Foreign keys may permit NULL",
        "may reference the same table",
        "clustered indexes or prevent deadlocks",
        "Preserve all original numerical values",
        "practice questions or revision",
    ],
)
def test_critical_academic_requirements_present(
    requirement,
):

    assert requirement in ACADEMIC_PRECISION_INSTRUCTION


def test_system_security_requirements_preserved():

    content = SYSTEM_MESSAGE["content"]

    assert "SECURITY AND PRIVACY RULES:" in content

    assert "DATA ACCURACY RULES:" in content

    assert "TOOL SELECTION RULES:" in content

    assert "INCOMPLETE WORKFLOW RULES:" in content
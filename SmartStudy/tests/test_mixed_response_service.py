"""Tests for independent academic and personalized responses."""

import pytest

from unittest.mock import patch

from services.mixed_response_service import (
    extract_academic_request,
    generate_academic_explanation,
    combine_mixed_response,
)
from agent.smartstudy_agent import run_agent_with_status




# These tests exercise the AI-driven agent execution path.
# Hybrid execution is independently covered by its own tests.
import pytest as legacy_pytest
from unittest.mock import patch as legacy_patch


@legacy_pytest.fixture(autouse=True)
def isolate_legacy_agent_execution():
    """Prevent hybrid routing from bypassing legacy provider mocks."""

    with legacy_patch(
        "agent.smartstudy_agent.build_hybrid_plan",
        return_value=None,
    ):
        yield


@pytest.mark.parametrize(
    "question, expected",
    [
        (
            "Explain BFS and recommend what I should revise.",
            "Explain BFS",
        ),
        (
            "Explain A* Search and analyze my progress.",
            "Explain A* Search",
        ),
        (
            "Analyze my progress and explain recursion.",
            "explain recursion.",
        ),
        (
            "Define CSP and create my study plan.",
            "Define CSP",
        ),
    ],
)
def test_extract_academic_request(question, expected):
    assert extract_academic_request(question) == expected


@pytest.mark.parametrize(
    "question",
    [
        "Analyze my progress.",
        "Create my personalized study plan.",
        "Explain my quiz performance.",
        "",
        None,
    ],
)
def test_non_academic_request_not_extracted(question):
    assert extract_academic_request(question) is None


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_academic_generation_isolated(provider):

    with patch(
        "services.mixed_response_service.ask_ai",
        return_value="BFS uses a FIFO queue.",
    ) as ask:

        result = generate_academic_explanation(
            "Explain BFS and analyze my progress.",
            provider=provider,
        )

    assert result == "BFS uses a FIFO queue."

    prompt = ask.call_args.args[0]

    assert "Explain BFS" in prompt
    assert "analyze my progress" not in prompt
    assert ask.call_args.kwargs["provider"] == provider


def test_no_provider_call_without_academic_request():

    with patch(
        "services.mixed_response_service.ask_ai"
    ) as ask:

        result = generate_academic_explanation(
            "Analyze my progress."
        )

    ask.assert_not_called()
    assert result is None


@pytest.mark.parametrize("response", ["", "   ", None, 123])
def test_invalid_academic_response(response):

    with patch(
        "services.mixed_response_service.ask_ai",
        return_value=response,
    ):
        result = generate_academic_explanation(
            "Explain BFS and analyze my progress."
        )

    assert result is None


def test_combined_response_preserves_both_sections():

    result = combine_mixed_response(
        "BFS uses a queue.",
        "Verified accuracy: 40.00%",
    )

    assert "Academic Explanation" in result
    assert "BFS uses a queue." in result
    assert "Verified accuracy: 40.00%" in result


def test_missing_academic_response_preserves_learning_results():

    assert combine_mixed_response(
        None,
        "Verified learning results.",
    ) == "Verified learning results."


def fake_personalized_provider(messages, guard):

    guard.cached_results[
        ("get_personalized_recommendations", "{}")
    ] = [
        {
            "topic": "bfs",
            "priority": "High",
            "accuracy": 40.0,
            "recommendation": "Revise graph traversal.",
        }
    ]

    return "Personalized recommendations completed."


@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_agent_combines_mixed_response(provider):

    with patch(
        f"agent.smartstudy_agent.run_{provider}_agent",
        side_effect=fake_personalized_provider,
    ), patch(
        "agent.smartstudy_agent.generate_academic_explanation",
        return_value="A* uses f(n) = g(n) + h(n).",
    ):

        response = run_agent_with_status(
            "Explain A* Search and recommend what I should revise.",
            provider=provider,
        )

    assert response.status == "success"
    assert "Academic Explanation" in response.answer
    assert "f(n) = g(n) + h(n)" in response.answer
    assert "40.00%" in response.answer
    assert "Revise graph traversal." in response.answer


def test_academic_failure_preserves_verified_results():

    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        side_effect=fake_personalized_provider,
    ), patch(
        "agent.smartstudy_agent.generate_academic_explanation",
        side_effect=RuntimeError("Provider unavailable"),
    ):

        response = run_agent_with_status(
            "Explain A* Search and recommend what I should revise."
        )

    assert response.status == "partial"
    assert "40.00%" in response.answer
    assert "Academic Explanation Unavailable" in response.answer


def test_general_request_avoids_additional_provider_call():

    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        return_value="BFS uses a queue.",
    ), patch(
        "agent.smartstudy_agent.generate_academic_explanation"
    ) as academic:

        response = run_agent_with_status("Explain BFS.")

    academic.assert_not_called()
    assert response.status == "success"


def test_personalized_request_avoids_additional_provider_call():

    with patch(
        "agent.smartstudy_agent.run_groq_agent",
        side_effect=fake_personalized_provider,
    ), patch(
        "agent.smartstudy_agent.generate_academic_explanation"
    ) as academic:

        response = run_agent_with_status(
            "What should I revise?"
        )

    academic.assert_not_called()
    assert response.status == "success"

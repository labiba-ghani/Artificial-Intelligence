"""Opt-in live integration tests for SmartStudy providers."""

import os

import pytest

from agent.smartstudy_agent import run_agent


@pytest.mark.skipif(
    os.getenv("SMARTSTUDY_RUN_LIVE_TESTS") != "1",
    reason="Live provider test; enable SMARTSTUDY_RUN_LIVE_TESTS=1",
)
@pytest.mark.parametrize("provider", ["groq", "ollama"])
def test_live_agent_study_tips(provider):

    question = "Give me study tips for DFS."

    response = run_agent(
        question,
        provider=provider,
    )

    print(f"\n========== {provider.upper()} ==========")
    print(response)

    assert isinstance(response, str)
    assert response.strip()
    assert (
        "dfs" in response.lower()
        or "depth-first" in response.lower()
        or "depth first" in response.lower()
    )


if __name__ == "__main__":

    for provider in ["groq", "ollama"]:
        test_live_agent_study_tips(provider)
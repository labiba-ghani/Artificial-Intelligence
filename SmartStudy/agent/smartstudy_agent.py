# ---------------------------------------------------------
# SmartStudy - Personalized Learning Agent
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import os
import logging

from dotenv import load_dotenv
from groq import Groq
from ollama import Client as OllamaClient

from agent.logging_config import configure_agent_logging
from agent.execution_guard import ExecutionGuard
from agent.agent_response import AgentResponse
from agent.response_formatter import (
    build_verified_fallback,
    format_verified_results,
    build_grounded_response,
    describe_workflow_limitations
)
from agent.retry_handler import GroqRetryHandler
from tools.tool_schemas import TOOL_SCHEMAS
from agent.system_prompt import (
    SYSTEM_MESSAGE,
    FINAL_RESPONSE_INSTRUCTION
)

from agent.error_handler import (
    handle_provider_exception,
    ensure_valid_response
)


load_dotenv()

# Centralized provider-level logger.
logger = logging.getLogger(__name__)


# Maximum number of tool execution rounds.
MAX_TOOL_ROUNDS = 5

# Network timeout settings in seconds.
GROQ_TIMEOUT = 60.0
OLLAMA_TIMEOUT = 120.0


# ---------------------------------------------------------
# Groq Multi-Step Agent
# ---------------------------------------------------------

def run_groq_agent(messages, guard=None):
    """
    Execute a multi-step agentic workflow using Groq.

    The agent can request tools, examine their results
    and request additional tools before responding.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    # Initialize the Groq client with a network timeout
    # and disable automatic retries.
    client = Groq(
        api_key=api_key,
        timeout=GROQ_TIMEOUT,
        max_retries=0
    )

    # Create an independent execution guard.
    if guard is None:
        guard = ExecutionGuard()

    # Create a shared retry budget for this workflow.
    retry_handler = GroqRetryHandler()

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        # Record the current agent execution round.
        logger.info(
            "[Groq] Agent round %d",
            round_number
        )

        # Execute the API request through the retry handler.
        response = retry_handler.execute(
            client.chat.completions.create,
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        # Return the final answer when no tools are requested.
        if not assistant_message.tool_calls:
            return assistant_message.content or ""

        # Preserve the assistant's tool requests.
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute every requested tool.
        for tool_call in assistant_message.tool_calls:

            name = tool_call.function.name

            arguments = tool_call.function.arguments

            # Execute through the centralized execution guard.
            # Structured tool logging is handled by the guard.
            result = guard.execute(name, arguments)

            # Preserve the complete tool result for the AI.
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # Stop requesting tools when the budget is exhausted.
        if guard.limit_reached():

            logger.warning(
                "[Groq] Maximum tool-call budget reached."
            )

            break

    # Tool execution has reached the round or tool-call limit.
    logger.info(
        "[Groq] Tool execution finished. "
        "Requesting final response."
    )

    # Request a final answer without providing additional tools.
    messages.append({
        "role": "user",
        "content": FINAL_RESPONSE_INSTRUCTION
    })

    # Apply the same retry budget to the final API request.
    final_response = retry_handler.execute(
        client.chat.completions.create,
        model="openai/gpt-oss-20b",
        messages=messages
    )

    return final_response.choices[0].message.content or ""


# ---------------------------------------------------------
# Ollama Multi-Step Agent
# ---------------------------------------------------------

def run_ollama_agent(messages, guard=None):
    """
    Execute a multi-step agentic workflow using Ollama.

    The local AI model can request tools, examine their
    results and request additional tools before responding.
    """

    # Initialize the local AI client with a network timeout.
    client = OllamaClient(
        timeout=OLLAMA_TIMEOUT
    )

    # Create an independent execution guard.
    if guard is None:
        guard = ExecutionGuard()

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        # Record the current agent execution round.
        logger.info(
            "[Ollama] Agent round %d",
            round_number
        )

        response = client.chat(
            model="qwen2.5:3b",
            messages=messages,
            tools=TOOL_SCHEMAS
        )

        assistant_message = response.message

        # Return the final answer when no tools are requested.
        if not assistant_message.tool_calls:
            return assistant_message.content or ""

        # Preserve the assistant's tool requests.
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute every requested tool.
        for tool_call in assistant_message.tool_calls:

            name = tool_call.function.name

            arguments = tool_call.function.arguments

            # Execute through the centralized execution guard.
            # Structured tool logging is handled by the guard.
            result = guard.execute(name, arguments)

            # Preserve the complete tool result for the AI.
            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result)
            })

        # Stop requesting tools when the budget is exhausted.
        if guard.limit_reached():

            logger.warning(
                "[Ollama] Maximum tool-call budget reached."
            )

            break

    # Tool execution has reached the round or tool-call limit.
    logger.info(
        "[Ollama] Tool execution finished. "
        "Requesting final response."
    )

    # Request a final answer without providing additional tools.
    messages.append({
        "role": "user",
        "content": FINAL_RESPONSE_INSTRUCTION
    })

    final_response = client.chat(
        model="qwen2.5:3b",
        messages=messages
    )

    return final_response.message.content or ""


# ---------------------------------------------------------
# Main Agent Entry Point
# ---------------------------------------------------------

def run_agent_with_status(
    question: str,
    provider: str = "groq"
) -> AgentResponse:
    """Execute the agent and return structured response metadata."""

    configure_agent_logging()

    if provider not in ("groq", "ollama"):
        raise ValueError("Choose 'groq' or 'ollama'.")

    messages = [
        SYSTEM_MESSAGE,
        {"role": "user", "content": question}
    ]

    guard = ExecutionGuard()

    try:

        if provider == "groq":
            response = run_groq_agent(messages, guard)

        else:
            response = run_ollama_agent(messages, guard)

        verified_results = format_verified_results(
            guard.cached_results
        )

        limitations = describe_workflow_limitations(
            guard.cached_results,
            guard.failed_attempts
        )

        valid_provider_response = (
            isinstance(response, str)
            and bool(response.strip())
        )

        grounded_response = build_grounded_response(
            guard.cached_results,
            response,
            guard.failed_attempts
        )

        answer = ensure_valid_response(
            grounded_response,
            provider
        )

        if verified_results:

            status = (
                "partial"
                if limitations or not valid_provider_response
                else "success"
            )

        elif guard.cached_results or guard.failed_attempts:

            status = "failed"

        else:

            status = (
                "success"
                if valid_provider_response
                else "failed"
            )

        return AgentResponse(
            answer=answer,
            provider=provider,
            status=status
        )

    except Exception as exception:

        provider_message = handle_provider_exception(
            provider,
            exception
        )

        verified_results = format_verified_results(
            guard.cached_results
        )

        fallback = build_verified_fallback(
            guard.cached_results,
            provider_message
        )

        limitations = describe_workflow_limitations(
            guard.cached_results,
            guard.failed_attempts
        )

        if limitations:
            fallback += "\n\n" + limitations

        return AgentResponse(
            answer=fallback,
            provider=provider,
            status="partial" if verified_results else "failed"
        )


def run_agent(question: str, provider: str = "groq") -> str:
    """Backward-compatible text response entry point."""

    return run_agent_with_status(
        question=question,
        provider=provider
    ).answer

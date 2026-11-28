# ---------------------------------------------------------
# SmartStudy - Personalized Learning Agent
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import os

from dotenv import load_dotenv
from groq import Groq
from ollama import Client as OllamaClient

from agent.execution_guard import ExecutionGuard
from agent.retry_handler import GroqRetryHandler
from tools.tool_schemas import TOOL_SCHEMAS
from agent.system_prompt import SYSTEM_MESSAGE
from agent.error_handler import (
    handle_provider_exception,
    ensure_valid_response
)

load_dotenv()

# Maximum number of tool execution rounds.
MAX_TOOL_ROUNDS = 5

# Network timeout settings in seconds.
GROQ_TIMEOUT = 60.0
OLLAMA_TIMEOUT = 120.0


# ---------------------------------------------------------
# Groq Multi-Step Agent
# ---------------------------------------------------------

def run_groq_agent(messages):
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
    guard = ExecutionGuard()

    # Create a shared retry budget for this workflow.
    retry_handler = GroqRetryHandler()

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(f"[Groq] Agent round {round_number}")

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
            result = guard.execute(name, arguments)

            print(f"[Groq tool] {name}: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        # Stop requesting tools when the budget is exhausted.
        if guard.limit_reached():
            print("[Groq] Maximum tool-call budget reached.")
            break

    # Tool execution has reached the round or tool-call limit.
    print("[Groq] Tool execution finished.")

    # Request a final answer without providing additional tools.
    messages.append({
        "role": "user",
        "content": (
            "Provide your final answer using the available "
            "tool results. Acknowledge any missing information."
        )
    })

    final_response = retry_handler.execute(
    client.chat.completions.create,
    model="openai/gpt-oss-20b",
    messages=messages
    )

    return final_response.choices[0].message.content or ""


# ---------------------------------------------------------
# Ollama Multi-Step Agent
# ---------------------------------------------------------

def run_ollama_agent(messages):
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
    guard = ExecutionGuard()

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(f"[Ollama] Agent round {round_number}")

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
            result = guard.execute(name, arguments)

            print(f"[Ollama tool] {name}: {result}")

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result)
            })

        # Stop requesting tools when the budget is exhausted.
        if guard.limit_reached():
            print("[Ollama] Maximum tool-call budget reached.")
            break

    # Tool execution has reached the round or tool-call limit.
    print("[Ollama] Tool execution finished.")

    # Request a final answer without providing additional tools.
    messages.append({
        "role": "user",
        "content": (
            "Provide your final answer using the available "
            "tool results. Acknowledge any missing information."
        )
    })

    final_response = client.chat(
        model="qwen2.5:3b",
        messages=messages
    )

    return final_response.message.content or ""


# ---------------------------------------------------------
# Main Agent Entry Point
# ---------------------------------------------------------

def run_agent(question: str, provider: str = "groq") -> str:
    """
    Run the SmartStudy agent using the selected AI provider
    and centralized learning tools.

    Handle provider failures and invalid responses
    without terminating the application.
    """

    # Validate the selected provider.
    if provider not in ("groq", "ollama"):
        raise ValueError("Choose 'groq' or 'ollama'.")

    messages = [
        SYSTEM_MESSAGE,
        {"role": "user", "content": question}
    ]

    try:

        if provider == "groq":
            response = run_groq_agent(messages)

        else:
            response = run_ollama_agent(messages)

        # Ensure the provider returned a meaningful response.
        return ensure_valid_response(response, provider)

    except Exception as exception:

        return handle_provider_exception(
            provider,
            exception
        )
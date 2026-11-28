# ---------------------------------------------------------
# SmartStudy - Personalized Learning Agent
# Phase 12: Advanced Agentic AI Workflows
# ---------------------------------------------------------

import json
import os

from dotenv import load_dotenv
from groq import Groq
from ollama import chat as ollama_chat

from tools.tool_registry import execute_tool
from tools.tool_schemas import TOOL_SCHEMAS
from agent.system_prompt import SYSTEM_MESSAGE

load_dotenv()
# Maximum number of tool execution rounds.
MAX_TOOL_ROUNDS = 5

def run_groq_agent(messages):
    """
    Execute a multi-step agentic workflow using Groq.

    The agent can request tools, examine their results
    and request additional tools before responding.
    """

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY is missing.")

    client = Groq(api_key=api_key)

    for round_number in range(1, MAX_TOOL_ROUNDS + 1):

        print(f"[Groq] Agent round {round_number}")

        response = client.chat.completions.create(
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

            arguments = json.loads(
                tool_call.function.arguments
            )

            result = execute_tool(name, arguments)

            print(f"[Groq tool] {name}: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

    # Stop requesting tools after reaching the round limit.
    print("[Groq] Maximum tool rounds reached.")

    messages.append({
        "role": "user",
        "content": (
            "Provide your final answer using the available "
            "tool results. Acknowledge any missing information."
        )
    })

    final_response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages
    )

    return final_response.choices[0].message.content or ""

def run_agent(question: str, provider: str = "groq") -> str:
    """
    Run the SmartStudy agent using the selected AI provider
    and centralized learning tools.
    """

    messages = [
        SYSTEM_MESSAGE,
        {"role": "user", "content": question}
    ]

    # -----------------------------------------------------
    # Groq Provider
    # -----------------------------------------------------

    if provider == "groq":

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing.")

        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages,
            tools=TOOL_SCHEMAS,
            tool_choice="auto"
        )

        assistant_message = response.choices[0].message

        if not assistant_message.tool_calls:
            return assistant_message.content or ""

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:

            name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            # Execute through the centralized registry.
            result = execute_tool(name, arguments)

            print(f"[Groq tool] {name}: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

        final_response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=messages
        )

        return final_response.choices[0].message.content or ""

    # -----------------------------------------------------
    # Ollama Provider
    # -----------------------------------------------------

    elif provider == "ollama":

        response = ollama_chat(
            model="qwen2.5:3b",
            messages=messages,
            tools=TOOL_SCHEMAS
        )

        assistant_message = response.message

        if not assistant_message.tool_calls:
            return assistant_message.content or ""

        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        for tool_call in assistant_message.tool_calls:

            name = tool_call.function.name

            arguments = tool_call.function.arguments or {}

            # Execute through the centralized registry.
            result = execute_tool(name, arguments)

            print(f"[Ollama tool] {name}: {result}")

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result)
            })

        final_response = ollama_chat(
            model="qwen2.5:3b",
            messages=messages
        )

        return final_response.message.content or ""

    else:
        raise ValueError("Choose 'groq' or 'ollama'.")
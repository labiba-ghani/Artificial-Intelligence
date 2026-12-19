
import os

from dotenv import load_dotenv
from groq import Groq
from ollama import Client

from agent.retry_handler import GroqRetryHandler


load_dotenv()

GROQ_TIMEOUT = 60
OLLAMA_TIMEOUT = 120


def ask_ai(
    question: str,
    provider: str = "groq",
    *,
    response_schema: dict | None = None,
) -> str:

    messages = [
        {
            "role": "system",
            "content": (
                "You are SmartStudy, a helpful AI "
                "learning assistant. Explain concepts "
                "clearly to students."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError("GROQ_API_KEY is missing.")

        client = Groq(
            api_key=api_key,
            timeout=GROQ_TIMEOUT,
            max_retries=0,
        )

        retry_handler = GroqRetryHandler()

        response = retry_handler.execute(
            client.chat.completions.create,
            model="openai/gpt-oss-20b",
            messages=messages,
        )

        return response.choices[0].message.content or ""

    elif provider == "ollama":
        client = Client(timeout=OLLAMA_TIMEOUT)

        generation_options = {}

        if response_schema is not None:
            generation_options["format"] = response_schema
            generation_options["options"] = {
                "temperature": 0.2,
            }

        response = client.chat(
            model="qwen2.5:3b",
            messages=messages,
            **generation_options,
        )

        return response.message.content or ""

    else:
        raise ValueError(
            "Invalid provider. Choose 'groq' or 'ollama'."
        )

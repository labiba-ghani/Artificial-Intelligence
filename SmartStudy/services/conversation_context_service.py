"""Bounded and scope-aware conversational memory."""

import re

from dataclasses import dataclass


MAX_CONTEXT_TURNS = 5
MAX_QUESTION_CHARACTERS = 1000
MAX_ANSWER_CHARACTERS = 2000
MAX_CONTEXT_CHARACTERS = 10000


@dataclass(frozen=True, slots=True)
class ConversationTurn:
    """A usable previous conversational interaction."""

    question: str
    answer: str


def normalize_scope(mode="general", file_ids=None):
    """Identify the academic scope of a conversation."""

    if mode == "general":
        return ("general", ())

    return (
        mode,
        tuple(sorted(set(file_ids or []))),
    )


def collect_recent_context(
    conversation,
    mode="general",
    file_ids=None,
) -> tuple[ConversationTurn, ...]:
    """Collect recent successful turns within the current scope."""

    current_scope = normalize_scope(
        mode,
        file_ids,
    )

    collected = []
    used_characters = 0

    for entry in reversed(conversation or []):

        if not isinstance(entry, dict):
            break

        # Do not cross a study-mode or document boundary.
        entry_scope = normalize_scope(
            entry.get("mode", "general"),
            entry.get("file_ids"),
        )

        if entry_scope != current_scope:
            break

        if entry.get("error"):
            continue

        response = entry.get("response")

        if response is None:
            continue

        # Partial and failed responses are not reliable
        # conversational reference material.
        if getattr(response, "status", None) != "success":
            continue

        if getattr(response, "study_mode", None) != mode:
            continue

        question = entry.get("question")
        answer = getattr(response, "answer", None)

        if not isinstance(question, str):
            continue

        if not isinstance(answer, str):
            continue

        question = question.strip()
        answer = answer.strip()

        if not question or not answer:
            continue

        question = question[:MAX_QUESTION_CHARACTERS]
        answer = answer[:MAX_ANSWER_CHARACTERS]

        turn_size = len(question) + len(answer)

        if used_characters + turn_size > MAX_CONTEXT_CHARACTERS:
            break

        collected.append(
            ConversationTurn(
                question=question,
                answer=answer,
            )
        )

        used_characters += turn_size

        if len(collected) >= MAX_CONTEXT_TURNS:
            break

    return tuple(reversed(collected))


def is_contextual_followup(question: str) -> bool:
    """Identify requests that likely depend on earlier turns."""

    if not isinstance(question, str):
        return False

    text = " ".join(question.casefold().split())

    text = re.sub(
        r"^(?:please|can you|could you|would you)\s+",
        "",
        text,
    )

    text = text.rstrip("?.!")

    if not text:
        return False

    reference_patterns = (
        r"\b(?:explain|describe|define|simplify|summarize)"
        r"\s+(?:it|this|that|them|these|those)\b",

        r"\bcompare\s+(?:it|this|that|them)\b",

        r"\b(?:its|their)\s+"
        r"(?:advantages|disadvantages|limitations|"
        r"properties|applications|complexity|purpose)\b",

        r"\b(?:previous|above|earlier|last)\s+"
        r"(?:answer|example|explanation|question|concept)\b",

        r"\b(?:make|write)\s+(?:it|this|that)\b",

        r"\b(?:how|why)\s+(?:does|is|did|can)\s+"
        r"(?:it|this|that)\b",

        r"^(?:give|show|provide)\s+"
        r"(?:me\s+)?(?:another|an|one|a)\s+"
        r"(?:example|numerical|illustration)"
        r"(?:\s+(?:please|too|again))?$",

        r"^(?:continue|next|go on|why|how|"
        r"more details|explain further|"
        r"explain again|simpler|shorter)$",

        r"^(?:what about|and what about)\b",

        r"^(?:and|what are)\s+(?:the\s+)?"
        r"(?:advantages|disadvantages|limitations)\b",
    )

    return any(
        re.search(pattern, text)
        for pattern in reference_patterns
    )


def build_conversation_messages(
    context: tuple[ConversationTurn, ...],
) -> list[dict]:
    """Convert bounded context into ordinary chat messages."""

    messages = []

    for turn in context:

        messages.append({
            "role": "user",
            "content": turn.question,
        })

        messages.append({
            "role": "assistant",
            "content": turn.answer,
        })

    return messages
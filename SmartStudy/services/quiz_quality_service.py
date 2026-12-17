"""Deterministic quality safeguards for generated quizzes."""

import re
import unicodedata

from difflib import SequenceMatcher

from services.academic_query_service import (
    ACADEMIC_ALIASES,
)
from services.rag_service import normalize_academic_notation
from services.topic_normalization_service import normalize_topic
from services.query_decomposition_service import build_query_variants


def normalize_quiz_text(text: str) -> str:
    """Normalize text while preserving academic notation."""

    text = unicodedata.normalize("NFKC", text)
    text = normalize_academic_notation(text)

    return " ".join(
        re.findall(r"\w+|[+\-*/=<>]", text)
    )


def contains_requested_topic(text: str, topic: str) -> bool:
    """Check for the requested topic or a recognized alias."""

    normalized_text = normalize_quiz_text(text)

    variants = list(build_query_variants(topic))

    canonical_topic = normalize_topic(topic)

    if canonical_topic:
        variants.extend(
            build_query_variants(canonical_topic)
        )

    # Support known singular and plural academic topic forms.
    from services.topic_normalization_service import TOPIC_ALIASES

    if canonical_topic:
        variants.extend(
            alias
            for alias, canonical in TOPIC_ALIASES.items()
            if canonical == canonical_topic
        )

    for variant in dict.fromkeys(variants):

        normalized_topic = normalize_quiz_text(variant)

        if not normalized_topic:
            continue

        pattern = (
            r"(?<!\w)"
            + re.escape(normalized_topic)
            + r"(?!\w)"
        )

        if re.search(pattern, normalized_text):
            return True

    return False


def validate_quiz_quality(
    quiz: dict,
    topic: str | None = None,
) -> None:
    """Reject detectable topic and question-quality problems."""

    question = quiz["question"]
    options = quiz["options"]
    explanation = quiz["explanation"]

    normalized_question = normalize_quiz_text(question)

    if len(normalized_question.split()) < 3:
        raise ValueError("Quiz question is too vague.")

    normalized_options = [
        normalize_quiz_text(option)
        for option in options
    ]

    if len(set(normalized_options)) != 4:
        raise ValueError(
            "Quiz contains equivalent answer options."
        )

    if any(not option for option in normalized_options):
        raise ValueError(
            "Quiz contains an invalid answer option."
        )

    if topic is not None:

        relevant_text = " ".join([
            question,
            options[quiz["correct_answer"]],
        ])

        if not contains_requested_topic(
            relevant_text,
            topic,
        ):
            raise ValueError(
                "Quiz does not assess the requested topic."
            )

    # Detect explicit contradictions in answer labels.
    answer_labels = re.findall(
        r"\b(?:correct answer|correct option)"
        r"\s*(?:is|:)\s*(?:option\s+)?([A-D])\b",
        explanation,
        flags=re.IGNORECASE,
    )

    expected_label = "ABCD"[quiz["correct_answer"]]

    if any(
        label.upper() != expected_label
        for label in answer_labels
    ):
        raise ValueError(
            "Explanation contradicts the selected answer."
        )


def extract_academic_concepts(text: str) -> set[str]:
    """Identify recognized academic concepts in a question."""

    normalized = normalize_quiz_text(text)
    concepts = set()

    for aliases in ACADEMIC_ALIASES:

        for alias in aliases:

            normalized_alias = normalize_quiz_text(alias)

            pattern = (
                r"(?<!\w)"
                + re.escape(normalized_alias)
                + r"(?!\w)"
            )

            if re.search(pattern, normalized):
                concepts.add(aliases[0])
                break

    return concepts


def are_similar_questions(
    first: str,
    second: str,
    threshold: float = 0.90,
) -> bool:
    """Detect exact and closely rephrased questions."""

    first_concepts = extract_academic_concepts(first)
    second_concepts = extract_academic_concepts(second)

    if first_concepts != second_concepts:
        return False

    first = normalize_quiz_text(first)
    second = normalize_quiz_text(second)

    if not first or not second:
        return False

    if first == second:
        return True

    # Preserve differences in numerical questions.
    if re.findall(r"\d+", first) != re.findall(r"\d+", second):
        return False

    # Preserve differences in mathematical operators.
    if re.findall(r"[+\-*/=<>]", first) != re.findall(
        r"[+\-*/=<>]", second
    ):
        return False

    # Avoid merging positive and negative questions.
    negations = {"not", "never", "except", "incorrect"}

    if (
        set(first.split()) & negations
        != set(second.split()) & negations
    ):
        return False

    similarity = SequenceMatcher(
        None,
        first,
        second,
        autojunk=False,
    ).ratio()

    return similarity >= threshold
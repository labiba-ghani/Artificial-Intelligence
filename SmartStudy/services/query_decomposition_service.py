"""Conservative query decomposition for document retrieval."""

import re

from services.academic_query_service import expand_academic_query


MAX_SUBQUERIES = 4


def normalize_query(question: str) -> str:
    """Remove conversational instructions from retrieval queries."""

    question = question.strip()

    question = re.sub(
        r"\b(?:using|from|based on)\s+"
        r"(?:my|the|these|our)\s+"
        r"(?:selected\s+)?(?:books|documents|notes|textbooks)\b",
        "",
        question,
        flags=re.IGNORECASE,
    )

    question = re.sub(
        r"^\s*(?:please\s+)?"
        r"(?:explain|describe|define|discuss|tell me about|"
        r"what is|what are)\s+",
        "",
        question,
        flags=re.IGNORECASE,
    )

    question = re.sub(
        r"\b(?:separately|in detail|briefly|clearly)\b",
        "",
        question,
        flags=re.IGNORECASE,
    )

    question = re.sub(r"\s+", " ", question)

    return question.strip(" .?!,;")


def decompose_query(question: str) -> list[str]:
    """Split explicit multi-topic requests into bounded queries."""

    if not isinstance(question, str):
        raise ValueError("Question must be a string.")

    question = question.strip()

    if not question:
        return []

    # Preserve comparison questions and established compound terms.
    if re.search(
        r"\b(?:difference|compare|comparison|versus|vs\.?|between)\b",
        question,
        flags=re.IGNORECASE,
    ):
        return [normalize_query(question)]

    question = re.sub(
        r"\b(?:explain|describe|discuss)\s+"
        r"(?:both|all)\s+(?:concepts|topics|terms)"
        r".*$",
        "",
        question,
        flags=re.IGNORECASE,
    )

    parts = re.split(
        r"\s+and\s+|\s*;\s*|[?]\s+",
        question,
        flags=re.IGNORECASE,
    )

    queries = []

    for part in parts:

        normalized = normalize_query(part)

        if normalized and normalized not in queries:
            queries.append(normalized)

    if len(queries) > MAX_SUBQUERIES:
        return [normalize_query(question)]

    return queries


def build_query_variants(question: str) -> list[str]:
    """Generate conservative fallback retrieval variants."""

    normalized = normalize_query(question)

    if not normalized:
        return []

    variants = [normalized]

    # Handle common plural forms without changing the
    # original query used for answer generation.
    singular = re.sub(
        r"\b(keys|problems|algorithms|constraints|variables)\b",
        lambda match: match.group(0)[:-1],
        normalized,
        flags=re.IGNORECASE,
    )

    if singular not in variants:
        variants.append(singular)

    # Subject qualifiers can prevent relevant passages
    # from satisfying strict keyword coverage.
    for candidate in tuple(variants):

        shortened = re.sub(
            r"\s+in\s+(?:artificial intelligence|"
            r"computer science|database systems|"
            r"machine learning|mysql|sql)$",
            "",
            candidate,
            flags=re.IGNORECASE,
        ).strip()

        if shortened and shortened not in variants:
            variants.append(shortened)

    # Preserve existing normalized variants and their ordering.
    expanded_variants = list(dict.fromkeys(variants))

    seen = {
        variant.casefold()
        for variant in expanded_variants
    }

    # Add academic aliases after the original variants.
    for variant in variants:
        for expanded in expand_academic_query(variant):
            identity = expanded.casefold()

            if identity not in seen:
                expanded_variants.append(expanded)
                seen.add(identity)

    # Never discard existing variants to accommodate aliases.
    limit = max(24, len(set(variants)))

    return expanded_variants[:limit]

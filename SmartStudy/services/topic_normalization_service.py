"""Deterministic topic normalization for learning analytics."""

import re
import unicodedata


TOPIC_ALIASES = {
    "primarykey": "primary key",
    "primarykeys": "primary key",
    "primary-key": "primary key",
    "primary-keys": "primary key",
    "foreignkey": "foreign key",
    "foreignkeys": "foreign key",
    "foreign-key": "foreign key",
    "foreign-keys": "foreign key",
    "uniquekey": "unique key",
    "uniquekeys": "unique key",
    "unique-key": "unique key",
    "unique-keys": "unique key",
    "primary keys": "primary key",
    "foreign keys": "foreign key",
    "unique keys": "unique key",
    "candidate keys": "candidate key",
    "composite keys": "composite key",
    "superkeys": "superkey",

    "csp": "constraint satisfaction problem",
    "csps": "constraint satisfaction problem",
    "constraint satisfaction problems":
        "constraint satisfaction problem",

    "dfs": "depth-first search",
    "depth first search": "depth-first search",

    "bfs": "breadth-first search",
    "breadth first search": "breadth-first search",

    "a star": "a* search",
    "a star search": "a* search",
    "a*": "a* search",
    "a-star": "a* search",
    "a-star search": "a* search",
    "astar": "a* search",
    "astar search": "a* search",
    "breadthfirst search": "breadth-first search",
    "depthfirst search": "depth-first search",
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "svm": "support vector machine",
    "support vector machines": "support vector machine",
    "knn": "k-nearest neighbors",
    "k nearest neighbors": "k-nearest neighbors",
    "oop": "object-oriented programming",
    "object oriented programming":
        "object-oriented programming",
    "sql": "structured query language",
    "rag": "retrieval-augmented generation",
    "retrieval augmented generation":
        "retrieval-augmented generation",

    "dbms": "database management systems",
    "database management system":
        "database management systems",
}


QUESTION_PATTERN = re.compile(
    r"^(what|which|why|how|when|where|who|"
    r"explain|describe|identify|calculate|"
    r"determine|choose|select)\b",
    re.IGNORECASE,
)


def normalize_topic(topic):
    """Return a canonical topic or None for unsuitable labels."""

    if not isinstance(topic, str):
        return None

    normalized = unicodedata.normalize("NFKC", topic)

    normalized = normalized.replace("\u2013", "-")
    normalized = normalized.replace("\u2014", "-")

    normalized = " ".join(
        normalized.casefold().split()
    )

    if not normalized:
        return None

    if "?" in normalized:
        return None

    if len(normalized) > 120:
        return None

    if len(normalized.split()) > 12:
        return None

    if (
        QUESTION_PATTERN.match(normalized)
        and len(normalized.split()) > 4
    ):
        return None

    return TOPIC_ALIASES.get(
        normalized,
        normalized,
    )


def is_valid_topic(topic):
    """Determine whether a label is suitable for topic analytics."""

    return normalize_topic(topic) is not None

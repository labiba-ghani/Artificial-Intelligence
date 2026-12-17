"""Conservative academic terminology expansion for retrieval."""

import re


ACADEMIC_ALIASES = (
    ('A* Search', 'A Star Search', 'A-star Search', 'A*', 'A Star', 'A-Star'),
    ("BFS", "Breadth First Search", "Breadth-First Search"),
    ("DFS", "Depth First Search", "Depth-First Search"),
    (
        "CSP",
        "Constraint Satisfaction Problem",
        "Constraint Satisfaction Problems",
    ),
    ("DBMS", "Database Management System"),
    ("RDBMS", "Relational Database Management System"),
    ("SQL", "Structured Query Language"),
    ("ML", "Machine Learning"),
    ("AI", "Artificial Intelligence"),
    ("NLP", "Natural Language Processing"),
    ("SVM", "Support Vector Machine"),
    ("KNN", "K Nearest Neighbors", "K-Nearest Neighbors"),
    ("ANN", "Artificial Neural Network"),
    ("CNN", "Convolutional Neural Network"),
    ("RNN", "Recurrent Neural Network"),
    ("OS", "Operating System"),
    ("OOP", "Object Oriented Programming"),
    ("ACID", "Atomicity Consistency Isolation Durability"),
    ("TF-IDF", "Term Frequency Inverse Document Frequency"),
    ("RAG", "Retrieval Augmented Generation"),
)

MAX_VARIANTS = 16


def expand_academic_query(query: str) -> list[str]:
    """Generate bounded variants without replacing the original query."""

    if not isinstance(query, str):
        raise ValueError("Query must be a string.")

    query = query.strip()

    if not query:
        return []

    variants = [query]
    seen = {query.casefold()}

    for aliases in ACADEMIC_ALIASES:
        for alias in sorted(aliases, key=len, reverse=True):

            pattern = (
                r"(?<!\w)"
                + re.escape(alias)
                + r"(?!\w)"
            )

            if not re.search(pattern, query, re.IGNORECASE):
                continue

            for replacement in aliases:

                expanded = re.sub(
                    pattern,
                    lambda _: replacement,
                    query,
                    flags=re.IGNORECASE,
                )

                identity = expanded.casefold()

                if identity not in seen:
                    variants.append(expanded)
                    seen.add(identity)

                if len(variants) >= MAX_VARIANTS:
                    return variants

    return variants


def extract_comparison_topics(query: str) -> list[str]:
    """Identify explicit two-topic comparison requests."""

    if not isinstance(query, str) or not query.strip():
        return []

    patterns = (
        r"^(?:please\s+)?compare\s+(.+?)\s+(?:and|with|to)\s+(.+)$",
        r"^(?:what\s+is\s+the\s+)?difference\s+between\s+(.+?)\s+and\s+(.+)$",
        r"^(.+?)\s+(?:versus|vs\.?)\s+(.+)$",
    )

    cleaned = query.strip().rstrip("?.!")

    for pattern in patterns:

        match = re.match(
            pattern,
            cleaned,
            flags=re.IGNORECASE,
        )

        if match:
            return [
                match.group(1).strip(),
                match.group(2).strip(),
            ]

    return []
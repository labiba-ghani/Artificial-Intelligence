"""Conservative semantic safeguards for generated quiz options."""

import re
import unicodedata

from itertools import combinations


def normalize_option(text: str) -> str:
    """Normalize option text without changing its meaning."""

    text = unicodedata.normalize("NFKC", text).casefold()

    text = text.replace("−", "-")
    text = text.replace("×", "*")
    text = text.replace("÷", "/")

    return " ".join(text.split()).strip()


def canonicalize_formula(text: str) -> str | None:
    """
    Recognize simple additive equations.

    Canonicalize commutative addition without evaluating
    arbitrary model-generated mathematical expressions.
    """

    text = normalize_option(text)
    text = re.sub(r"\s+", "", text)
    text = text.rstrip(".")

    atom = r"(?:[a-z][a-z0-9]*(?:\([a-z0-9]+\))?|\d+)"

    pattern = (
        rf"(?P<left>{atom})="
        rf"(?P<right>{atom}(?:\+{atom})+)"
    )

    match = re.fullmatch(pattern, text)

    if match is None:
        return None

    terms = sorted(match.group("right").split("+"))

    return match.group("left") + "=" + "+".join(terms)


def have_equivalent_formulas(
    first: str,
    second: str,
) -> bool:
    """Detect equivalent simple additive formulas."""

    first_formula = canonicalize_formula(first)
    second_formula = canonicalize_formula(second)

    return (
        first_formula is not None
        and second_formula is not None
        and first_formula == second_formula
    )


def extract_data_structure(option: str) -> str | None:
    """Recognize a data structure explicitly named by an option."""

    option = normalize_option(option)

    pattern = (
        r"^(?:(?:a|an|the)\s+)?"
        r"(priority queue|fifo queue|lifo stack|"
        r"stack|queue|linked list|hash table|"
        r"binary tree|array|heap)"
        r"\b"
    )

    match = re.match(pattern, option)

    if match is None:
        return None

    structure = match.group(1)

    aliases = {
        "fifo queue": "queue",
        "lifo stack": "stack",
    }

    return aliases.get(structure, structure)


def asks_for_data_structure(question: str) -> bool:
    """Recognize questions asking for a data structure."""

    question = normalize_option(question)

    return bool(
        re.search(
            r"\b(?:which|what)\s+data structure\b",
            question,
        )
    )


def is_broad_truth_question(question: str) -> bool:
    """Detect broad statement-selection questions."""

    question = normalize_option(question)

    patterns = (
        r"\bwhich of the following statements is "
        r"(?:true|correct)\b",

        r"\bwhich statement\b.*\bis "
        r"(?:true|correct)\b",

        r"\bwhich of the following is "
        r"(?:true|correct)\b",
    )

    additional_patterns = (
        r"\bwhich of the following statements?\s+"
        r"(?:correctly|accurately)\s+describes?\b",

        r"\bwhich of the following\s+"
        r"(?:correctly|accurately)\s+describes?\b",
    )

    return any(
        re.search(pattern, question)
        for pattern in patterns + additional_patterns
    )



def validate_option_scope(options: list[str]) -> None:
    """Reject options that undermine independent answer selection."""

    for option in options:
        normalized = normalize_option(option).rstrip(".!?")

        if re.fullmatch(
            r"(?:all|none)\s+of\s+(?:the\s+)?above",
            normalized,
        ):
            raise ValueError(
                "Quiz contains an all-or-none-of-the-above option."
            )


def validate_foreign_key_conditions(quiz: dict) -> None:
    """Detect unconditional foreign-key nullability claims."""

    question = normalize_option(quiz["question"])
    correct = normalize_option(
        quiz["options"][quiz["correct_answer"]]
    )

    combined = question + " " + correct

    if not re.search(r"\bforeign keys?\b", combined):
        return

    # Explicit additional constraints can prohibit NULL.
    if re.search(
        r"\b(?:not[\s-]+null|mandatory|primary key|"
        r"non[\s-]+nullable)\b",
        question,
    ):
        return

    # Avoid rejecting explicitly qualified answer statements.
    if re.search(
        r"\b(?:unless|provided that|if declared|"
        r"if constrained|when declared|when constrained)\b",
        correct,
    ):
        return

    patterns = (
        r"\bmust\s+be\s+non[\s\u2010-\u2015-]+null\b",
        r"\b(?:cannot|can not|must not)\s+"
        r"(?:contain|be|have)\s+null\b",
        r"\bnull\s+values?\s+(?:are|is)\s+"
        r"(?:never allowed|prohibited)\b",
    )

    if any(re.search(pattern, correct) for pattern in patterns):
        raise ValueError(
            "Quiz incorrectly treats foreign-key non-nullability "
            "as an unconditional requirement."
        )


def validate_quiz_semantics(quiz: dict) -> None:
    """
    Reject recognizable semantic ambiguity.

    This is a conservative heuristic, not a complete
    mathematical or academic correctness verifier.
    """

    question = quiz["question"]
    options = quiz["options"]

    validate_option_scope(options)
    validate_foreign_key_conditions(quiz)

    # Answer options belong in the options field only.
    if len(re.findall(
        r"(?im)^\s*[a-d][).:]\s+",
        question,
    )) >= 2:
        raise ValueError(
            "Quiz question contains embedded answer options."
        )

    # Detect equivalent additive formulas.
    for first, second in combinations(options, 2):

        if have_equivalent_formulas(first, second):
            raise ValueError(
                "Quiz contains mathematically equivalent "
                "answer options."
            )

    # Broad truth questions are particularly vulnerable
    # to multiple correct statements.
    if is_broad_truth_question(question):
        raise ValueError(
            "Quiz uses a broad truth-selection question. "
            "Ask a specific question about one property."
        )

    # Detect multiple options naming the same structure.
    if asks_for_data_structure(question):

        structures = [
            extract_data_structure(option)
            for option in options
        ]

        recognized = [
            structure
            for structure in structures
            if structure is not None
        ]

        if len(recognized) != len(set(recognized)):
            raise ValueError(
                "Quiz contains ambiguous options naming "
                "the same data structure."
            )
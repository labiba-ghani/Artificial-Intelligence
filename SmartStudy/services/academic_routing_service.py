"""Academic terminology and direct-answer routing support."""

import re

from agent.tool_policy import is_clear_academic_request
from agent.workflow_analyzer import analyze_workflow


ACADEMIC_TERMS = {
    "CSP": "Constraint Satisfaction Problem",
    "BFS": "Breadth-First Search",
    "DFS": "Depth-First Search",
    "DBMS": "Database Management System",
    "RDBMS": "Relational Database Management System",
    "SVM": "Support Vector Machine",
    "KNN": "K-Nearest Neighbors",
    "TF-IDF": "Term Frequency-Inverse Document Frequency",
    "RAG": "Retrieval-Augmented Generation",
    "ACID": "Atomicity, Consistency, Isolation and Durability",
}


ACADEMIC_ANSWER_INSTRUCTION = """
DIRECT ACADEMIC ANSWERING:

Answer the student's actual academic question directly.

- Do not provide unrelated learning statistics or revision advice.
- Use established academic definitions and terminology.
- State assumptions required for theoretical guarantees.
- Check mathematical calculations before presenting results.
- Ensure worked examples support the stated conclusion.
- Distinguish general rules from special cases.
- Correct false premises rather than accepting them.
- Avoid unnecessary examples that introduce factual errors.
- Express uncertainty when the answer cannot be established.
ACADEMIC PRECISION AND UNCERTAINTY:

- Distinguish necessary conditions, sufficient conditions,
  formal requirements and recommended design practices.
- Distinguish search-tree complexity from graph-traversal
  complexity. State the representation and assumptions.
- For A* optimality, distinguish tree search from graph
  search and explain admissibility, consistency and node
  reopening where relevant.
- A candidate key must be a minimal superkey. Do not
  classify a non-minimal superkey as a candidate key.
- Distinguish formal database constraints from desirable
  properties such as identifier stability.
- Verify that examples and tables satisfy the definitions
  and constraints being explained.
- Avoid unnecessary technical claims that introduce errors.
- When future examination questions or other unavailable
  information cannot be known, explain the limitation.
- Offer clearly labelled practice questions or revision
  guidance instead of an unhelpful generic refusal.

""".strip()


def should_answer_directly(question):
    """Determine whether learning tools are unnecessary."""

    intent = analyze_workflow(question)

    return is_clear_academic_request(
        question,
        intent,
    )


def build_terminology_instruction(question):
    """Clarify recognized academic abbreviations."""

    terms = []

    for abbreviation, meaning in ACADEMIC_TERMS.items():

        pattern = (
            r"(?<!\w)"
            + re.escape(abbreviation)
            + r"(?!\w)"
        )

        if re.search(pattern, question, re.IGNORECASE):
            terms.append(
                f"- {abbreviation}: {meaning}"
            )

    if re.search(
        r"(?<!\w)a\s*\*|"
        r"\ba[\s-]+star\b",
        question,
        re.IGNORECASE,
    ):
        terms.append(
            "- A*: A-star Search, using f(n) = g(n) + h(n)"
        )

    if not terms:
        return ""

    return (
        "ACADEMIC TERMINOLOGY GUIDANCE:\n"
        "Use these conventional meanings when appropriate "
        "to the academic context. Explicit definitions "
        "provided by the student take precedence.\n"
        + "\n".join(terms)
    )


def build_direct_academic_messages(messages):
    """Prepare academic messages without mutating the input."""

    prepared = [
        dict(message)
        for message in messages
    ]

    question = next(
        (
            message["content"]
            for message in reversed(prepared)
            if message.get("role") == "user"
        ),
        "",
    )

    instructions = [
        ACADEMIC_ANSWER_INSTRUCTION
    ]

    terminology = build_terminology_instruction(
        question
    )

    if terminology:
        instructions.append(terminology)

    instruction = "\n\n".join(instructions)

    if prepared and prepared[0].get("role") == "system":

        prepared[0]["content"] += (
            "\n\n" + instruction
        )

    else:

        prepared.insert(
            0,
            {
                "role": "system",
                "content": instruction,
            },
        )

    return prepared
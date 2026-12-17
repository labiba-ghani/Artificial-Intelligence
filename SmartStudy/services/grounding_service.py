"""Validate document citations and preserve source provenance."""

import re
from dataclasses import dataclass


CITATION_PATTERN = re.compile(r"\[S([1-9]\d*)\]")

SOURCE_LIKE_PATTERN = re.compile(
    r"\[\s*(?:S\s*\d|Source\b)[^\]\n]*\]",
    flags=re.IGNORECASE,
)


@dataclass(frozen=True, slots=True)
class GroundingValidation:
    valid: bool
    cited_ids: tuple[int, ...] = ()
    reason: str | None = None


def build_source_context(results: list[dict]) -> str:
    """Assign stable identifiers to retrieved passages."""

    sections = []

    for index, item in enumerate(results, 1):
        filename = item.get(
            "filename",
            "Active document",
        )

        sections.append(
            f"[S{index}]\n"
            f"Document: {filename}\n"
            f"Page: {item['page_number']}\n"
            f"Passage:\n{item['text']}"
        )

    return "\n\n".join(sections)


def validate_grounded_answer(
    answer: str,
    source_count: int,
) -> GroundingValidation:
    """Check citation syntax and source identifier validity."""

    if not isinstance(answer, str) or not answer.strip():
        return GroundingValidation(
            valid=False,
            reason="Empty answer.",
        )

    if source_count <= 0:
        return GroundingValidation(
            valid=False,
            reason="No retrieved evidence.",
        )

    for marker in SOURCE_LIKE_PATTERN.findall(answer):
        if not CITATION_PATTERN.fullmatch(marker):
            return GroundingValidation(
                valid=False,
                reason="Malformed source citation.",
            )

    matches = CITATION_PATTERN.findall(answer)

    if not matches:
        return GroundingValidation(
            valid=False,
            reason="No supporting citations.",
        )

    cited_ids = []

    for match in matches:

        if len(match) > len(str(source_count)):
            return GroundingValidation(
                valid=False,
                reason="Unknown source identifier.",
            )

        source_id = int(match)

        if not 1 <= source_id <= source_count:
            return GroundingValidation(
                valid=False,
                reason="Unknown source identifier.",
            )

        if source_id not in cited_ids:
            cited_ids.append(source_id)

    remaining_text = CITATION_PATTERN.sub("", answer)

    if not re.search(r"\w", remaining_text):
        return GroundingValidation(
            valid=False,
            reason="No substantive answer.",
        )

    return GroundingValidation(
        valid=True,
        cited_ids=tuple(cited_ids),
    )


def build_cited_sources(
    results: list[dict],
    cited_ids: tuple[int, ...],
) -> list[dict]:
    """Return metadata only for sources cited in the answer."""

    sources = []

    for source_id in dict.fromkeys(cited_ids):

        if not 1 <= source_id <= len(results):
            raise ValueError("Unknown source identifier.")

        item = results[source_id - 1]

        source = {
            "source_id": f"S{source_id}",
            "page_number": item["page_number"],
            "chunk_id": item["chunk_id"],
            "score": item["score"],
        }

        for key in ("file_id", "filename"):
            if key in item:
                source[key] = item[key]

        sources.append(source)

    return sources

def find_uncited_queries(
    results: list[dict],
    cited_ids: tuple[int, ...],
) -> list[str]:
    """Identify retrieved topics without cited evidence."""

    retrieved_queries = set()
    cited_queries = set()

    for item in results:
        retrieved_queries.update(
            item.get("covered_queries", [])
        )

    for source_id in cited_ids:

        if not 1 <= source_id <= len(results):
            raise ValueError("Unknown source identifier.")

        cited_queries.update(
            results[source_id - 1].get(
                "covered_queries",
                [],
            )
        )

    return sorted(
        retrieved_queries - cited_queries
    )
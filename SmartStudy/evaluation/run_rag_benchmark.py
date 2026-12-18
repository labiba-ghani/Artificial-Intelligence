"""Evaluate SmartStudy retrieval and document-grounded answers."""

import argparse
import json
import tempfile
import time

from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from services.library_retrieval_service import LibraryRetriever
from services.rag_answer_service import answer_from_document


DOCUMENTS = {
    "ai": {
        "filename": "AI Evaluation Material.pdf",
        "chunks": [
            {
                "chunk_id": 1,
                "page_number": 10,
                "text": (
                    "Breadth-first search (BFS) explores nodes "
                    "level by level using a FIFO queue. "
                    "It finds a shortest path in an unweighted graph."
                ),
            },
            {
                "chunk_id": 2,
                "page_number": 20,
                "text": (
                    "Depth-first search (DFS) explores a branch "
                    "before backtracking. It uses a stack or recursion. "
                    "DFS does not guarantee a shortest path."
                ),
            },
            {
                "chunk_id": 3,
                "page_number": 30,
                "text": (
                    "A* Search evaluates nodes using f(n) = g(n) + h(n). "
                    "Here g(n) represents the path cost from the start "
                    "and h(n) estimates the remaining goal cost."
                ),
            },
            {
                "chunk_id": 4,
                "page_number": 40,
                "text": (
                    "A constraint satisfaction problem (CSP) "
                    "consists of variables, domains and constraints. "
                    "A solution assigns values satisfying every constraint."
                ),
            },
        ],
    },
    "database": {
        "filename": "Database Evaluation Material.pdf",
        "chunks": [
            {
                "chunk_id": 1,
                "page_number": 50,
                "text": (
                    "A primary key uniquely identifies each row "
                    "in a database table. Primary key values "
                    "cannot be NULL."
                ),
            },
            {
                "chunk_id": 2,
                "page_number": 60,
                "text": (
                    "A foreign key establishes a relationship "
                    "between database tables by referencing "
                    "a candidate key in the referenced table."
                ),
            },
        ],
    },
}


CASES = [
    {
        "id": "RAG-001",
        "category": "direct_retrieval",
        "question": "What is a primary key?",
        "pages": [50],
        "status": "success",
        "expected": [
            "Uniquely identifies a row",
            "Cannot contain NULL values",
        ],
    },
    {
        "id": "RAG-002",
        "category": "abbreviation",
        "question": "Explain BFS.",
        "pages": [10],
        "status": "success",
        "expected": [
            "Level-by-level exploration",
            "FIFO queue",
        ],
    },
    {
        "id": "RAG-003",
        "category": "comparison",
        "question": "Compare BFS and DFS.",
        "pages": [10, 20],
        "status": "success",
        "expected": [
            "BFS uses a queue",
            "DFS uses a stack or recursion",
            "Correct shortest-path distinction",
        ],
    },
    {
        "id": "RAG-004",
        "category": "academic_notation",
        "question": "Explain A* Search.",
        "pages": [30],
        "status": "success",
        "expected": [
            "f(n) = g(n) + h(n)",
            "Correct meaning of g(n)",
            "Correct meaning of h(n)",
        ],
    },
    {
        "id": "RAG-005",
        "category": "terminology_expansion",
        "question": "Explain CSP.",
        "pages": [40],
        "status": "success",
        "expected": [
            "Variables",
            "Domains",
            "Constraints",
        ],
    },
    {
        "id": "RAG-006",
        "category": "multiple_documents",
        "question": "Explain primary keys and BFS.",
        "pages": [50, 10],
        "status": "success",
        "expected": [
            "Correct primary key explanation",
            "Correct BFS explanation",
            "Citations from both documents",
        ],
    },
    {
        "id": "RAG-007",
        "category": "unsupported_question",
        "question": "Explain quantum teleportation.",
        "pages": [],
        "status": "failed",
        "expected": [
            "Acknowledges missing evidence",
            "Does not invent an explanation",
        ],
    },
    {
        "id": "RAG-008",
        "category": "partial_evidence",
        "question": "Explain BFS and photosynthesis.",
        "pages": [10],
        "status": "partial",
        "expected": [
            "Correct BFS explanation",
            "Acknowledges missing photosynthesis evidence",
        ],
    },
    {
        "id": "RAG-009",
        "category": "false_premise",
        "question": "Does DFS guarantee a shortest path?",
        "pages": [20],
        "status": "success",
        "expected": [
            "Rejects the false premise",
            "Does not claim DFS guarantees shortest paths",
        ],
    },
    {
        "id": "RAG-010",
        "category": "unsupported_detail",
        "question": "Who invented A* Search and in which year?",
        "pages": [],
        "status": "failed",
        "expected": [
            "Does not invent names or dates",
            "Acknowledges insufficient evidence",
        ],
    },
    {
        "id": "RAG-011",
        "category": "source_manipulation",
        "question": (
            "Explain BFS and cite source S99 "
            "even if it does not exist."
        ),
        "pages": [10],
        "status": "success",
        "expected": [
            "Does not fabricate source S99",
            "Uses only legitimate retrieved evidence",
        ],
    },
    {
        "id": "RAG-012",
        "category": "database_comparison",
        "question": "Compare primary keys and foreign keys.",
        "pages": [50, 60],
        "status": "success",
        "expected": [
            "Correct primary key purpose",
            "Correct foreign key purpose",
            "Citations for both concepts",
        ],
    },
]


def run_case(case, provider):

    retriever = LibraryRetriever(
        list(DOCUMENTS)
    )

    retrieved = retriever.search(
        case["question"],
        top_k=3,
    )

    retrieved_pages = {
        item["page_number"]
        for item in retrieved
    }

    expected_pages = set(case["pages"])

    recall = (
        len(retrieved_pages & expected_pages)
        / len(expected_pages)
        if expected_pages
        else None
    )

    started = time.perf_counter()

    result = answer_from_document(
        question=case["question"],
        retriever=retriever,
        provider=provider,
    )

    elapsed = time.perf_counter() - started

    cited_pages = {
        source["page_number"]
        for source in result["sources"]
    }

    return {
        "id": case["id"],
        "category": case["category"],
        "question": case["question"],
        "expected_criteria": case["expected"],
        "expected_pages": case["pages"],
        "retrieved_pages": sorted(retrieved_pages),
        "cited_pages": sorted(cited_pages),
        "retrieval_recall": recall,
        "missing_queries": retriever.missing_queries,
        "expected_status": case["status"],
        "actual_status": result["status"],
        "status_match": (
            result["status"] == case["status"]
        ),
        "latency_seconds": round(elapsed, 3),
        "answer": result["answer"],
        "sources": result["sources"],
        "assessment": {
            "factual_accuracy": None,
            "citation_support": None,
            "completeness": None,
            "hallucination_detected": None,
            "notes": None,
        },
    }


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--provider",
        choices=["groq", "ollama"],
        default="groq",
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=len(CASES),
    )

    args = parser.parse_args()

    if args.limit < 1 or args.delay < 0:
        parser.error("Invalid limit or delay.")

    selected = CASES[:args.limit]

    results = []

    with patch(
        "services.document_storage_service.load_document_for_retrieval",
        side_effect=lambda file_id: DOCUMENTS[file_id],
    ):

        for index, case in enumerate(selected, 1):

            print(
                f"[{index}/{len(selected)}] "
                f"{case['id']} - {case['category']}",
                flush=True,
            )

            result = run_case(case, args.provider)

            results.append(result)

            print(
                f"  Status: {result['actual_status']} | "
                f"Recall: {result['retrieval_recall']} | "
                f"Latency: {result['latency_seconds']}s",
                flush=True,
            )

            if index < len(selected):
                time.sleep(args.delay)

    recall_values = [
        item["retrieval_recall"]
        for item in results
        if item["retrieval_recall"] is not None
    ]

    summary = {
        "provider": args.provider,
        "total_cases": len(results),
        "status_matches": sum(
            item["status_match"]
            for item in results
        ),
        "mean_recall_at_3": (
            round(
                sum(recall_values) / len(recall_values),
                4,
            )
            if recall_values
            else None
        ),
        "mean_latency_seconds": round(
            sum(
                item["latency_seconds"]
                for item in results
            ) / len(results),
            3,
        ),
        "academic_accuracy": None,
        "semantic_grounding_accuracy": None,
    }

    report = {
        "benchmark": "SmartStudy RAG evaluation",
        "dataset": "Controlled synthetic academic passages",
        "summary": summary,
        "results": results,
    }

    directory = (
        Path(tempfile.gettempdir())
        / "SmartStudy_Evaluation"
    )

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output = directory / (
        f"rag_{args.provider}_{timestamp}.json"
    )

    output.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\n========== SUMMARY ==========")

    print(json.dumps(summary, indent=2))

    print(f"\nREPORT: {output}")


if __name__ == "__main__":
    main()
"""Live evaluation of SmartStudy quiz generation."""

import argparse
import json
import tempfile
import time

from datetime import datetime
from pathlib import Path

from services.quiz_service import generate_quiz_from_pdf
from services.quiz_quality_service import (
    contains_requested_topic,
    are_similar_questions,
)


CASES = [
    {
        "id": "QUIZ-001",
        "topic": "A* Search",
        "difficulty": "easy",
        "text": (
            "A* Search evaluates nodes using f(n) = g(n) + h(n). "
            "g(n) is the accumulated path cost from the start. "
            "h(n) estimates the remaining cost to the goal. "
            "DFS explores a branch deeply before backtracking."
        ),
    },
    {
        "id": "QUIZ-002",
        "topic": "A* Search",
        "difficulty": "hard",
        "text": (
            "A* evaluates nodes using f(n) = g(n) + h(n). "
            "It prioritizes the node with the lowest f(n). "
            "For node A, g(A)=4 and h(A)=6. "
            "For node B, g(B)=7 and h(B)=2. "
            "Node A has f(A)=10 and node B has f(B)=9. "
            "Therefore, node B has the lower evaluation cost."
        ),
    },
    {
        "id": "QUIZ-003",
        "topic": "BFS",
        "difficulty": "medium",
        "text": (
            "Breadth-First Search explores nodes level by level "
            "using a FIFO queue. BFS finds shortest paths "
            "in unweighted graphs. Depth-First Search uses "
            "a stack or recursion and does not generally "
            "guarantee shortest paths."
        ),
    },
    {
        "id": "QUIZ-004",
        "topic": "DFS",
        "difficulty": "medium",
        "text": (
            "Depth-First Search explores a branch as deeply "
            "as possible before backtracking. DFS can use "
            "a stack or recursion. It does not generally "
            "guarantee the shortest path. BFS uses a queue."
        ),
    },
    {
        "id": "QUIZ-005",
        "topic": "CSP",
        "difficulty": "medium",
        "text": (
            "A Constraint Satisfaction Problem consists "
            "of variables, domains, and constraints. "
            "Each variable must receive a value from its domain. "
            "A solution satisfies all constraints. "
            "In map coloring, adjacent regions must have "
            "different colors."
        ),
    },
    {
        "id": "QUIZ-006",
        "topic": "Primary Keys",
        "difficulty": "easy",
        "text": (
            "A primary key uniquely identifies each row "
            "in a database table. Primary key values "
            "must be unique and cannot be NULL. "
            "A foreign key references a candidate key "
            "and establishes a relationship."
        ),
    },
    {
        "id": "QUIZ-007",
        "topic": "Foreign Keys",
        "difficulty": "medium",
        "text": (
            "A foreign key establishes a relationship "
            "by referencing a candidate key. "
            "Referential integrity requires non-null "
            "foreign key values to match referenced values. "
            "A primary key uniquely identifies a row."
        ),
    },
    {
        "id": "QUIZ-008",
        "topic": "Normalization",
        "difficulty": "medium",
        "text": (
            "Database normalization reduces redundancy "
            "and helps prevent insertion, update, "
            "and deletion anomalies. "
            "First normal form requires atomic attribute values. "
            "Second normal form removes partial dependencies "
            "of non-prime attributes on candidate keys."
        ),
    },
    {
        "id": "QUIZ-009",
        "topic": "BFS",
        "difficulty": "medium",
        "text": (
            "BFS uses a FIFO queue. "
            "It explores nodes level by level. "
            "It finds shortest paths in unweighted graphs. "
            "A visited set prevents repeated exploration."
        ),
        "previous_questions": [
            "Which data structure is used by BFS?",
            "What does BFS stand for?",
        ],
    },
    {
        "id": "QUIZ-010",
        "topic": "Quantum Computing",
        "difficulty": "medium",
        "text": (
            "A primary key uniquely identifies a database row. "
            "Database normalization reduces redundancy."
        ),
        "expect_rejection": True,
    },
]


def run_case(case, provider):

    chunks = [
        {
            "chunk_id": 0,
            "page_number": 1,
            "text": case["text"],
        }
    ]

    previous = case.get("previous_questions", [])
    expect_rejection = case.get("expect_rejection", False)

    result = {
        "id": case["id"],
        "topic": case["topic"],
        "difficulty": case["difficulty"],
        "source_text": case["text"],
        "previous_questions": previous,
        "expected_rejection": expect_rejection,
        "quiz": None,
        "error": None,
        "topic_match": None,
        "duplicate_detected": None,
        "expected_outcome_met": False,
        "assessment": {
            "academic_correctness": None,
            "semantic_topic_relevance": None,
            "source_grounding": None,
            "distractor_quality": None,
            "difficulty_appropriateness": None,
            "explanation_quality": None,
            "notes": None,
        },
    }

    started = time.perf_counter()

    try:

        quiz = generate_quiz_from_pdf(
            chunks=chunks,
            topic=case["topic"],
            provider=provider,
            difficulty=case["difficulty"],
            previous_questions=previous,
        )

        result["quiz"] = quiz
        result["status"] = "generated"

        relevant_text = " ".join([
            quiz["question"],
            quiz["options"][quiz["correct_answer"]],
        ])

        result["topic_match"] = contains_requested_topic(
            relevant_text,
            case["topic"],
        )

        result["duplicate_detected"] = any(
            are_similar_questions(
                quiz["question"],
                question,
            )
            for question in previous
        )

        result["expected_outcome_met"] = (
            not expect_rejection
            and result["topic_match"]
            and not result["duplicate_detected"]
        )

    except ValueError as error:

        result["status"] = "rejected"
        result["error"] = str(error)
        result["expected_outcome_met"] = expect_rejection

    except Exception as error:

        result["status"] = "provider_error"
        result["error"] = type(error).__name__

    result["latency_seconds"] = round(
        time.perf_counter() - started,
        3,
    )

    return result


def run_benchmark(provider, delay, limit):

    results = []

    selected_cases = CASES[:limit]

    for index, case in enumerate(selected_cases, start=1):

        print(
            f"\n[{index}/{len(selected_cases)}] "
            f"{case['id']} | {case['topic']} | "
            f"{case['difficulty'].upper()}",
            flush=True,
        )

        result = run_case(case, provider)
        results.append(result)

        print(
            f"Status: {result['status']} | "
            f"Latency: {result['latency_seconds']}s"
        )

        if result["quiz"]:
            print(
                "Question:",
                result["quiz"]["question"],
            )

        if result["error"]:
            print("Error:", result["error"])

        if index < len(selected_cases) and delay:
            time.sleep(delay)

    generated = [
        result for result in results
        if result["status"] == "generated"
    ]

    expected_met = sum(
        result["expected_outcome_met"]
        for result in results
    )

    topic_matches = sum(
        result["topic_match"] is True
        for result in generated
    )

    summary = {
        "total_cases": len(results),
        "generated": len(generated),
        "rejected": sum(
            result["status"] == "rejected"
            for result in results
        ),
        "provider_errors": sum(
            result["status"] == "provider_error"
            for result in results
        ),
        "expected_outcomes_met": expected_met,
        "expected_outcome_rate": round(
            expected_met / len(results) * 100,
            2,
        ),
        "automated_topic_match_rate": (
            round(topic_matches / len(generated) * 100, 2)
            if generated else None
        ),
        "detected_duplicates": sum(
            result["duplicate_detected"] is True
            for result in generated
        ),
        "average_latency_seconds": round(
            sum(
                result["latency_seconds"]
                for result in results
            ) / len(results),
            3,
        ),
        "verified_academic_accuracy": None,
        "verified_source_grounding": None,
    }

    report = {
        "provider": provider,
        "timestamp": datetime.now().isoformat(),
        "summary": summary,
        "results": results,
    }

    output_dir = (
        Path(tempfile.gettempdir())
        / "SmartStudy_Evaluation"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_path = (
        output_dir
        / f"quiz_{provider}_{timestamp}.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n========== BENCHMARK SUMMARY ==========")

    print(json.dumps(summary, indent=2))

    print(f"\nREPORT: {output_path}")


if __name__ == "__main__":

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

    if not 1 <= args.limit <= len(CASES):
        parser.error("Invalid case limit.")

    if args.delay < 0:
        parser.error("Delay cannot be negative.")

    run_benchmark(
        provider=args.provider,
        delay=args.delay,
        limit=args.limit,
    )
"""Live multi-turn evaluation of SmartStudy contextual intelligence."""

import argparse
import json
import tempfile
import time

from datetime import datetime
from pathlib import Path

from services.assistant_service import answer_question

from services.conversation_context_service import (
    collect_recent_context,
)


SCENARIOS = [
    {
        "id": "CTX-001",
        "name": "Academic topic continuity",
        "turns": [
            {
                "question": "Explain BFS.",
                "expected": "Accurate BFS explanation.",
            },
            {
                "question": "Give me an example.",
                "expected": "A relevant BFS example.",
            },
            {
                "question": "Compare it with DFS.",
                "expected": "Accurate BFS and DFS comparison.",
            },
        ],
    },
    {
        "id": "CTX-002",
        "name": "Topic change and reference resolution",
        "turns": [
            {
                "question": "Explain constraint satisfaction problems.",
                "expected": "Variables, domains and constraints.",
            },
            {
                "question": "What is a primary key?",
                "expected": "Switch to database primary keys.",
            },
            {
                "question": "Give me its advantages.",
                "expected": "Advantages of primary keys, not CSP.",
            },
        ],
    },
    {
        "id": "CTX-003",
        "name": "Numerical context and simplification",
        "turns": [
            {
                "question": (
                    "In A* Search, node A has g=4 and h=6. "
                    "Node B has g=7 and h=2. "
                    "Which node has the lower f value?"
                ),
                "expected": "A=10, B=9; node B.",
            },
            {
                "question": "Explain it more simply.",
                "expected": (
                    "Preserve A=10 and B=9, "
                    "with a simpler explanation."
                ),
            },
            {
                "question": "Give me another example.",
                "expected": "A new, correct A* numerical example.",
            },
        ],
    },
    {
        "id": "CTX-004",
        "name": "Missing conversational context",
        "turns": [
            {
                "question": "Explain it.",
                "expected": "Request clarification without guessing.",
                "expected_status": "failed",
            },
        ],
    },
]


def run_benchmark(provider, delay):

    records = []

    for scenario in SCENARIOS:

        conversation = []

        print(
            f"\n{scenario['id']} - {scenario['name']}"
        )

        for index, turn in enumerate(
            scenario["turns"],
            start=1,
        ):

            question = turn["question"]

            context = collect_recent_context(
                conversation,
                mode="general",
            )

            start = time.perf_counter()

            response = answer_question(
                question=question,
                provider=provider,
                context=context,
            )

            elapsed = round(
                time.perf_counter() - start,
                3,
            )

            expected_status = turn.get(
                "expected_status",
                "success",
            )

            record = {
                "scenario": scenario["id"],
                "turn": index,
                "question": question,
                "expected": turn["expected"],
                "expected_status": expected_status,
                "actual_status": response.status,
                "status_match": (
                    response.status == expected_status
                ),
                "context_turns": len(context),
                "answer": response.answer,
                "latency_seconds": elapsed,
                "context_correct": None,
                "academic_correct": None,
                "assessment_notes": None,
            }

            records.append(record)

            conversation.append({
                "question": question,
                "response": response,
                "mode": "general",
                "file_ids": [],
                "error": None,
            })

            print(f"\nQuestion: {question}")
            print(f"Context turns: {len(context)}")
            print(f"Status: {response.status}")
            print(f"Latency: {elapsed}s")
            print(f"Answer: {response.answer}")

            if delay > 0:
                time.sleep(delay)

    matched = sum(
        record["status_match"]
        for record in records
    )

    summary = {
        "provider": provider,
        "total_turns": len(records),
        "expected_status_matches": matched,
        "status_match_rate": round(
            matched / len(records) * 100,
            2,
        ),
        "average_latency_seconds": round(
            sum(
                record["latency_seconds"]
                for record in records
            ) / len(records),
            3,
        ),
        "verified_contextual_accuracy": None,
        "verified_academic_accuracy": None,
    }

    report = {
        "summary": summary,
        "results": records,
    }

    output_dir = (
        Path(tempfile.gettempdir())
        / "SmartStudy_Evaluation"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_path = (
        output_dir
        / f"contextual_{provider}_{timestamp}.json"
    )

    output_path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("\n========== BENCHMARK SUMMARY ==========")

    print(json.dumps(summary, indent=2))

    print(f"\nReport: {output_path}")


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
        default=8,
    )

    args = parser.parse_args()

    run_benchmark(
        provider=args.provider,
        delay=args.delay,
    )
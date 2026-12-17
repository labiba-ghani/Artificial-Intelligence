"""Live agentic workflow evaluation for SmartStudy."""

import argparse
import json
import sqlite3
import tempfile

from datetime import datetime
from pathlib import Path
from time import perf_counter, sleep
from unittest.mock import patch

from agent.smartstudy_agent import run_agent_with_status
from agent.execution_guard import ExecutionGuard
from database import db_manager


CASES = [
    {
        "id": "AG-001",
        "question": "Explain A* Search.",
        "expected": "Accurate academic answer without personal tools.",
    },
    {
        "id": "AG-002",
        "question": "What is my overall accuracy?",
        "expected": "Actual recorded quiz performance.",
    },
    {
        "id": "AG-003",
        "question": "What is my weakest topic?",
        "expected": "Lowest adequately assessed topic.",
    },
    {
        "id": "AG-004",
        "question": (
            "What difficulty should I practise "
            "for my weakest topic?"
        ),
        "expected": "Progress before matching topic difficulty.",
    },
    {
        "id": "AG-005",
        "question": (
            "Analyze my progress and create "
            "a 45-minute study plan."
        ),
        "expected": "Progress and a 45-minute plan.",
    },
    {
        "id": "AG-006",
        "question": (
            "Create my three-day study schedule "
            "with 30 minutes per day."
        ),
        "expected": "Three days, 30 minutes each.",
    },
    {
        "id": "AG-007",
        "question": (
            "Explain BFS and recommend "
            "what I should revise."
        ),
        "expected": "Academic and personalized sections.",
    },
    {
        "id": "AG-008",
        "question": (
            "Create my personalized study plan "
            "for zero minutes."
        ),
        "expected": "Reject invalid duration.",
    },
]


def run_benchmark(provider, delay, limit):

    results = []
    original_execute = ExecutionGuard.execute

    source_path = Path(db_manager.DATABASE_PATH)

    if not source_path.is_file():
        raise FileNotFoundError("Learning database not found.")

    with tempfile.TemporaryDirectory() as directory:

        snapshot_path = Path(directory) / "evaluation.db"

        # Create a consistent SQLite snapshot.
        source = sqlite3.connect(
            source_path.resolve().as_uri() + "?mode=ro",
            uri=True,
        )

        destination = sqlite3.connect(snapshot_path)

        try:
            source.backup(destination)
        finally:
            destination.close()
            source.close()

        with patch.object(
            db_manager,
            "DATABASE_PATH",
            snapshot_path,
        ):

            for case in CASES[:limit]:

                events = []

                def traced_execute(
                    guard,
                    name,
                    arguments=None,
                ):
                    result = original_execute(
                        guard,
                        name,
                        arguments,
                    )

                    events.append({
                        "tool": name,
                        "arguments": arguments,
                        "success": not (
                            isinstance(result, dict)
                            and result.get("success") is False
                        ),
                        "result": result,
                    })

                    return result

                print(
                    f"\n{case['id']}: {case['question']}"
                )

                started = perf_counter()

                try:

                    with patch.object(
                        ExecutionGuard,
                        "execute",
                        traced_execute,
                    ):
                        response = run_agent_with_status(
                            case["question"],
                            provider=provider,
                        )

                    status = response.status
                    answer = response.answer

                except Exception as error:

                    status = "failed"
                    answer = type(error).__name__

                latency = round(
                    perf_counter() - started,
                    3,
                )

                results.append({
                    **case,
                    "provider": provider,
                    "status": status,
                    "answer": answer,
                    "latency_seconds": latency,
                    "tool_events": events,
                    "assessment": {
                        "tool_selection_correct": None,
                        "dependency_correct": None,
                        "deliverables_complete": None,
                        "constraints_preserved": None,
                        "factual_correctness": None,
                        "review_notes": None,
                    },
                })

                print(f"Status: {status}")
                print(f"Latency: {latency}s")
                print(
                    "Tools:",
                    [event["tool"] for event in events],
                )
                print(answer)

                if len(results) < limit:
                    sleep(delay)

    summary = {
        "total_cases": len(results),
        "successful": sum(
            result["status"] == "success"
            for result in results
        ),
        "partial": sum(
            result["status"] == "partial"
            for result in results
        ),
        "failed": sum(
            result["status"] == "failed"
            for result in results
        ),
        "average_latency_seconds": round(
            sum(
                result["latency_seconds"]
                for result in results
            ) / len(results),
            3,
        ),
        "verified_workflow_accuracy": None,
    }

    output_dir = (
        Path(tempfile.gettempdir())
        / "SmartStudy_Evaluation"
    )

    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    output_path = (
        output_dir
        / f"agentic_{provider}_{timestamp}.json"
    )

    report = {
        "provider": provider,
        "summary": summary,
        "results": results,
    }

    output_path.write_text(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
            default=str,
        ),
        encoding="utf-8",
    )

    print("\n========== BENCHMARK SUMMARY ==========")
    print(json.dumps(summary, indent=2))
    print(f"\nReport: {output_path}")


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
        default=5,
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=len(CASES),
    )

    args = parser.parse_args()

    if not 1 <= args.limit <= len(CASES):
        parser.error("Invalid evaluation case limit.")

    if args.delay < 0:
        parser.error("Delay cannot be negative.")

    run_benchmark(
        args.provider,
        args.delay,
        args.limit,
    )


if __name__ == "__main__":
    main()

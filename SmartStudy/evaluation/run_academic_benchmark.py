"""Run live academic evaluation outside the regression suite."""

import argparse
import json
import tempfile

from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter, sleep

from agent.smartstudy_agent import run_agent_with_status
from evaluation.academic_cases import ACADEMIC_CASES


def run_benchmark(provider, stage, limit, delay):
    """Collect real AI responses without assigning unverified scores."""

    cases = ACADEMIC_CASES[:limit]
    results = []

    for index, case in enumerate(cases, start=1):
        print(
            f"\n[{index}/{len(cases)}] "
            f"{case['id']} - {case['category']}",
            flush=True,
        )

        started = perf_counter()

        try:
            response = run_agent_with_status(
                question=case["question"],
                provider=provider,
            )

            answer = response.answer
            status = response.status

        except Exception as error:
            answer = ""
            status = "failed"

            print(
                f"Execution error: {type(error).__name__}",
                flush=True,
            )

        elapsed = round(perf_counter() - started, 3)

        result = {
            **case,
            "provider": provider,
            "status": status,
            "latency_seconds": elapsed,
            "answer": answer,
            "assessment": {
                "correctness": None,
                "relevance": None,
                "unsupported_claims": None,
                "review_notes": None,
            },
        }

        results.append(result)

        print(f"Status: {status}")
        print(f"Latency: {elapsed:.2f}s")
        print(f"Answer: {answer}", flush=True)

        if index < len(cases):
            sleep(delay)

    successful = sum(
        item["status"] == "success"
        for item in results
    )

    total = len(results)

    report = {
        "stage": stage,
        "provider": provider,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_cases": total,
        "successful_responses": successful,
        "response_success_rate": round(
            successful / total * 100, 2
        ),
        "average_latency_seconds": round(
            sum(item["latency_seconds"] for item in results)
            / total,
            3,
        ),
        "academic_accuracy": None,
        "results": results,
    }

    output_directory = (
        Path(tempfile.gettempdir())
        / "SmartStudy_Evaluation"
    )

    output_directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    output = output_directory / (
        f"{stage}_{provider}_{timestamp}.json"
    )

    output.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Provider: {provider}")
    print(f"Stage: {stage}")
    print(f"Total cases: {total}")
    print(f"Successful responses: {successful}")
    print(
        "Response success rate: "
        f"{report['response_success_rate']}%"
    )
    print(
        "Average latency: "
        f"{report['average_latency_seconds']}s"
    )
    print("Academic accuracy: Awaiting independent review")
    print(f"Report: {output}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--provider",
        choices=["groq", "ollama"],
        default="groq",
    )

    parser.add_argument(
        "--stage",
        choices=["baseline", "improved", "final"],
        default="baseline",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=len(ACADEMIC_CASES),
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3.0,
    )

    args = parser.parse_args()

    if not 1 <= args.limit <= len(ACADEMIC_CASES):
        parser.error("Invalid evaluation case limit.")

    if args.delay < 0:
        parser.error("Delay cannot be negative.")

    run_benchmark(
        provider=args.provider,
        stage=args.stage,
        limit=args.limit,
        delay=args.delay,
    )


if __name__ == "__main__":
    main()

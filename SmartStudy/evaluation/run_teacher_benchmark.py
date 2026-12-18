"""Teacher evaluation using the existing agentic benchmark runner."""

import argparse
import json
import math
import tempfile

from pathlib import Path
from unittest.mock import patch

from evaluation import run_agentic_benchmark
from evaluation.teacher_cases import TEACHER_CASES


def run_teacher_evaluation(provider, delay, limit):

    # Isolate the generated report so that it cannot be
    # confused with an earlier agentic evaluation.
    with tempfile.TemporaryDirectory(
        prefix="smartstudy_teacher_"
    ) as directory:

        with patch.object(
            run_agentic_benchmark,
            "CASES",
            TEACHER_CASES,
        ), patch.object(
            run_agentic_benchmark.tempfile,
            "gettempdir",
            return_value=directory,
        ):

            run_agentic_benchmark.run_benchmark(
                provider=provider,
                delay=delay,
                limit=limit,
            )

        reports = list(
            Path(directory).rglob("agentic_*.json")
        )

        if len(reports) != 1:
            raise RuntimeError(
                "Expected exactly one evaluation report."
            )

        report = json.loads(
            reports[0].read_text(encoding="utf-8")
        )

        for result in report["results"]:

            expected_status = result["expected_status"]

            result["automated_checks"] = {
                "expected_status_matched": (
                    result["status"] == expected_status
                    if expected_status is not None
                    else None
                ),
                "unexpected_tool_calls": (
                    len(result["tool_events"])
                    if not result["personal_tools_allowed"]
                    else None
                ),
                "answer_present": bool(
                    result["answer"].strip()
                ),
            }

            result["assessment"] = {
                "factual_correctness": None,
                "reasoning_and_calculations": None,
                "relevance": None,
                "completeness": None,
                "tool_selection": None,
                "grounding": None,
                "educational_usefulness": None,
                "review_notes": None,
            }

        results = report["results"]

        status_checks = [
            item["automated_checks"]["expected_status_matched"]
            for item in results
            if item["expected_status"] is not None
        ]

        unexpected_tools = sum(
            item["automated_checks"]["unexpected_tool_calls"] or 0
            for item in results
        )

        report["evaluation_type"] = "teacher_and_student"

        report["summary"].update({
            "expected_status_checks": len(status_checks),
            "expected_status_passed": sum(status_checks),
            "unexpected_tool_calls": unexpected_tools,
            "independent_accuracy_score": None,
            "weighted_quality_score": None,
        })

        output_dir = (
            Path(tempfile.gettempdir())
            / "SmartStudy_Evaluation"
        )

        output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        output = output_dir / reports[0].name.replace(
            "agentic_",
            "teacher_",
            1,
        )

        output.write_text(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

    print("\n========== TEACHER EVALUATION ==========")

    print(f"Provider: {provider}")
    print(f"Cases evaluated: {len(results)}")

    print(
        f"Expected status checks: "
        f"{sum(status_checks)}/{len(status_checks)}"
    )

    print(f"Unexpected tool calls: {unexpected_tools}")

    print(
        "Academic correctness: Awaiting manual review"
    )

    print(f"Report: {output}")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--provider",
        choices=["groq", "ollama"],
        default="groq",
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=len(TEACHER_CASES),
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=3.0,
    )

    args = parser.parse_args()

    if not 1 <= args.limit <= len(TEACHER_CASES):
        parser.error("Invalid evaluation case limit.")

    if not math.isfinite(args.delay) or args.delay < 0:
        parser.error("Delay must be finite and non-negative.")

    run_teacher_evaluation(
        provider=args.provider,
        delay=args.delay,
        limit=args.limit,
    )


if __name__ == "__main__":
    main()
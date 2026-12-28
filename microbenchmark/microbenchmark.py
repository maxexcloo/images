#!/usr/bin/env python3
"""Run microBenchmark's generate, run and report steps as one command."""

import argparse
import json
import sys
import tempfile
from pathlib import Path

from microbenchmark.dataset import generate, read, write
from microbenchmark.metrics import report
from microbenchmark.runner import DEFAULT_SEEDS, run

# A task the model has no room or time for is a wrong answer; any other error is the endpoint's.
UNANSWERED = ("RuntimeError: HTTP 400", "RuntimeError: HTTP 413", "TimeoutError")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    options = commands.add_parser(
        "run",
        help="run the extreme suite and write its JSON report",
        epilog="OPENCAST_BENCH_KEY holds the endpoint's API key.",
    )
    options.add_argument("--endpoint", required=True, help="OpenAI-compatible base URL")
    options.add_argument("--model", required=True)
    options.add_argument("--out", required=True, type=Path)
    options.add_argument("--concurrency", default=4, type=int)
    options.add_argument(
        "--quick", action="store_true", help="run one seed instead of all"
    )
    options.add_argument(
        "--text-only", action="store_true", help="leave out image tasks"
    )
    args = parser.parse_args()

    with tempfile.TemporaryDirectory(dir=args.out.absolute().parent) as directory:
        tasks, traces, scored = (
            Path(directory, name) for name in ("tasks", "traces", "scored")
        )
        # A run stops if its first requests all fail, so the prompts a model may lack room for go last.
        write(
            tasks,
            sorted(
                generate(include_vision=not args.text_only),
                key=lambda task: len(task["prompt"]),
            ),
        )
        # The second pass retries only retryable errors, not prompts the model lacked room or time for.
        last_error = None
        for attempt in range(2):
            result = run(
                tasks,
                traces,
                args.model,
                args.endpoint,
                args.model,
                allow_exec=True,
                resume=True,
                seeds=DEFAULT_SEEDS[:1] if args.quick else DEFAULT_SEEDS,
                timeout=3600,
                workers=args.concurrency,
            )
            rows = {(row["id"], row["sample_seed"]): row for row in read(traces)}
            for row in rows.values():
                if row["error"] and row["error"].startswith(UNANSWERED):
                    last_error = last_error or row["error"]
                    row["error"] = None
            errors = [row["error"] for row in rows.values() if row["error"]]
            if not errors:
                break
            if attempt == 0:
                traces.unlink()
                write(traces, rows.values())
        if errors or len(rows) < result["total"]:
            reason = (
                errors[0]
                if errors
                else last_error or f"{len(rows)} of {result['total']} tasks ran"
            )
            sys.exit(f"the run is incomplete: {reason}")
        write(scored, rows.values())
        results = report(scored)
    source = json.loads(Path("/app/source.json").read_text())
    results["microbenchmark_version"] = source["revision"][:7]
    args.out.write_text(json.dumps(results))


if __name__ == "__main__":
    main()

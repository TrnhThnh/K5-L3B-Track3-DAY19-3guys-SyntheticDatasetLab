"""Generate study schedules with Ollama and filter the scored JSONL log."""

import argparse
import json
from http.client import HTTPException
from pathlib import Path
from typing import TextIO
from urllib.request import Request, urlopen

from env import StudyScheduleEnv, render_prompt
from verifier import verify


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
TEMPERATURE = 0.6
MAX_TOKENS = 128


def call_model(model: str, prompt: str, timeout: float) -> str:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": TEMPERATURE, "num_predict": MAX_TOKENS},
    }
    request = Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=timeout) as response:
        result = json.load(response)
    if not isinstance(result, dict) or not isinstance(result.get("response"), str):
        raise ValueError("Ollama response is missing generated text")
    return result["response"]


def write_row(file: TextIO, row: dict) -> None:
    file.write(json.dumps(row) + "\n")


def run_batch(args: argparse.Namespace) -> Path:
    args.out.mkdir(parents=True, exist_ok=False)
    raw_path = args.out / "raw.jsonl"
    env = StudyScheduleEnv(verify)
    with raw_path.open("x", encoding="utf-8", newline="\n") as log:
        for seed in args.seeds:
            for attempt in range(1, args.attempts + 1):
                task = env.reset(seed)
                prompt = render_prompt(task)
                try:
                    raw_output = call_model(args.model, prompt, args.timeout)
                except (OSError, HTTPException, ValueError) as error:
                    raw_output = None
                    status = "ERROR"
                    reason = f"{type(error).__name__}: {error}"
                else:
                    verdict = env.step(raw_output)
                    status = "PASS" if verdict["passed"] else "FAIL"
                    reason = verdict["reason"]
                write_row(log, {
                    "task_id": task["task_id"],
                    "seed": seed,
                    "attempt": attempt,
                    "model": args.model,
                    "task": task,
                    "prompt": prompt,
                    "raw_output": raw_output,
                    "status": status,
                    "reason": reason,
                })
                log.flush()
                print(f"{task['task_id']} attempt {attempt}: {status}", flush=True)
    return raw_path


def filter_log(raw_path: Path) -> dict[str, int]:
    output = raw_path.parent
    export_paths = [output / name for name in ("kept.jsonl", "rejected.jsonl", "summary.json")]
    if any(path.resolve() == raw_path.resolve() for path in export_paths):
        raise ValueError("The raw log must be separate from the filtered outputs")

    by_status: dict[str, list[dict]] = {"PASS": [], "FAIL": [], "ERROR": []}
    with raw_path.open(encoding="utf-8") as log:
        for line_number, line in enumerate(log, 1):
            try:
                row = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"Invalid JSON on line {line_number} of {raw_path}: {error.msg}") from error
            status = row.get("status") if isinstance(row, dict) else None
            if not isinstance(status, str) or status not in by_status:
                raise ValueError(f"Invalid status on line {line_number} of {raw_path}")
            by_status[status].append(row)

    passed = by_status["PASS"]
    failed = by_status["FAIL"]
    errors = len(by_status["ERROR"])
    generated = len(passed) + len(failed)
    summary = {
        "calls": generated + errors,
        "generated": generated,
        "kept": len(passed),
        "rejected": len(failed),
        "errors": errors,
    }
    for path, rows in zip(export_paths[:2], (passed, failed)):
        with path.open("w", encoding="utf-8", newline="\n") as dataset:
            for row in rows:
                write_row(dataset, row)
    export_paths[2].write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Generate, score, and filter a new batch.")
    run.add_argument("--model", default="qwen2.5:3b")
    run.add_argument("--seeds", type=int, nargs="+", required=True)
    run.add_argument("--attempts", type=int, default=3)
    run.add_argument("--timeout", type=int, default=120)
    run.add_argument("--out", type=Path, required=True, help="New output directory.")
    filter_command = commands.add_parser("filter", help="Recount and export from a scored log.")
    filter_command.add_argument("log", type=Path)
    args = parser.parse_args(argv)

    try:
        if args.command == "run":
            if args.attempts < 1 or args.timeout < 1:
                run.error("--attempts and --timeout must be positive")
            if len(set(args.seeds)) != len(args.seeds):
                run.error("--seeds must not contain duplicates")
            raw_path = run_batch(args)
        else:
            raw_path = args.log
        print(json.dumps(filter_log(raw_path), indent=2))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()

"""Environment for assigning study sessions to time slots."""

import argparse
import json
from collections.abc import Callable
from copy import deepcopy
from random import Random
from typing import TypedDict


class Task(TypedDict):
    task_id: str
    sessions: list[str]
    slots: list[int]
    allowed_slots: dict[str, list[int]]
    prerequisites: list[tuple[str, str]]


class Verdict(TypedDict):
    passed: bool
    reason: str


def make_task(seed: int) -> tuple[Task, dict[str, int]]:
    """Return the public task and a witness schedule for local checks."""
    rng = Random(seed)
    sessions = list("ABCDE")
    slots = list(range(1, 8))
    reference = dict(zip(sessions, rng.sample(slots, len(sessions))))
    allowed_slots = {
        session: sorted([slot, *rng.sample([s for s in slots if s != slot], 2)])
        for session, slot in reference.items()
    }
    ordered_sessions = sorted(sessions, key=reference.__getitem__)
    possible_edges = [
        (before, after)
        for index, before in enumerate(ordered_sessions)
        for after in ordered_sessions[index + 1 :]
    ]
    task: Task = {
        "task_id": f"study-{seed}",
        "sessions": sessions,
        "slots": slots,
        "allowed_slots": allowed_slots,
        "prerequisites": rng.sample(possible_edges, 3),
    }
    return task, reference


def render_prompt(task: Task) -> str:
    return (
        "Assign each study session exactly once to an allowed slot. "
        "Each slot can contain at most one session. For every prerequisite "
        "[before, after], place before in a strictly earlier slot than after. "
        "Slots are listed in chronological order. Return only a JSON object "
        'with a schedule mapping session IDs to integer slots, e.g. {"schedule":{"X":1}}.\n'
        f"Task:\n{json.dumps(task, indent=2)}"
    )


class StudyScheduleEnv:
    def __init__(self, verify: Callable[[Task, str], Verdict]) -> None:
        self._verify = verify
        self._task: Task | None = None

    def reset(self, seed: int) -> Task:
        self._task, _ = make_task(seed)
        return deepcopy(self._task)

    def step(self, raw_output: str) -> Verdict:
        if self._task is None:
            raise RuntimeError("Call reset(seed) before submitting an answer.")
        task = self._task
        self._task = None
        return self._verify(task, raw_output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int)
    parser.add_argument("--reference", action="store_true", help="Print the witness schedule instead of the prompt.")
    args = parser.parse_args()
    task, reference = make_task(args.seed)
    print(json.dumps({"schedule": reference}) if args.reference else render_prompt(task))

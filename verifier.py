"""Check one JSON study schedule against the public task constraints."""

import json

from env import Task, Verdict


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    """Reject repeated keys before json.loads can silently overwrite them."""
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _invalid_constant(value: str) -> None:
    raise ValueError(f"non-JSON number: {value}")


def verify(task: Task, raw_output: str) -> Verdict:
    """Return a PASS/FAIL verdict; malformed model output is a FAIL."""
    if not isinstance(raw_output, str):
        return {"passed": False, "reason": "output must be a JSON string"}

    try:
        answer = json.loads(
            raw_output,
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        return {"passed": False, "reason": f"invalid JSON: {exc}"}

    if not isinstance(answer, dict) or set(answer) != {"schedule"}:
        return {"passed": False, "reason": "expected an object with only 'schedule'"}
    schedule = answer["schedule"]
    if not isinstance(schedule, dict):
        return {"passed": False, "reason": "schedule must be an object"}

    expected = set(task["sessions"])
    actual = set(schedule)
    missing = sorted(expected - actual)
    extra = sorted(actual - expected)
    if missing or extra:
        return {
            "passed": False,
            "reason": f"session IDs mismatch: missing={missing}, extra={extra}",
        }

    slot_order = {slot: index for index, slot in enumerate(task["slots"])}
    occupied: dict[int, str] = {}
    for session in task["sessions"]:
        slot = schedule[session]
        if type(slot) is not int:
            return {"passed": False, "reason": f"{session}: slot must be an integer"}
        if slot not in slot_order or slot not in task["allowed_slots"][session]:
            return {"passed": False, "reason": f"{session}: slot {slot} is not allowed"}
        if slot in occupied:
            return {
                "passed": False,
                "reason": f"slot {slot} is shared by {occupied[slot]} and {session}",
            }
        occupied[slot] = session

    for before, after in task["prerequisites"]:
        if slot_order[schedule[before]] >= slot_order[schedule[after]]:
            return {
                "passed": False,
                "reason": f"prerequisite violated: {before} must be before {after}",
            }

    return {"passed": True, "reason": "ok"}

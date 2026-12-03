"""Hand-checked schedules and adversarial outputs for the study verifier.

The duplicate-key case hides an invalid A=2 behind A=6. Ordinary json.loads
keeps the latter and would accept the answer. Observed verifier verdict:
{"passed": False, "reason": "invalid JSON: duplicate JSON key: A"}.
The fix is _unique_object in verifier.py, applied while parsing every JSON object.
Run: python -m unittest discover -s tests -v
"""

import json
import unittest

from env import StudyScheduleEnv, make_task
from verifier import verify


class VerifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.task, cls.reference = make_task(19)

    def check_fail(self, raw: str, reason_fragment: str) -> None:
        verdict = verify(self.task, raw)
        self.assertFalse(verdict["passed"], verdict)
        self.assertIn(reason_fragment, verdict["reason"])

    def test_reference_and_different_valid_schedule(self) -> None:
        self.assertEqual(
            verify(self.task, json.dumps({"schedule": self.reference})),
            {"passed": True, "reason": "ok"},
        )
        alternate = {**self.reference, "A": 4}
        self.assertEqual(
            verify(self.task, json.dumps({"schedule": alternate})),
            {"passed": True, "reason": "ok"},
        )

    def test_prerequisite(self) -> None:
        self.check_fail(json.dumps({"schedule": {**self.reference, "A": 2}}), "prerequisite")

    def test_duplicate_key_attack(self) -> None:
        raw = '{"schedule":{"A":2,"A":6,"B":1,"C":5,"D":7,"E":3}}'
        self.assertEqual(json.loads(raw)["schedule"], self.reference)
        self.assertEqual(
            verify(self.task, raw),
            {"passed": False, "reason": "invalid JSON: duplicate JSON key: A"},
        )

    def test_duplicate_top_level_key(self) -> None:
        raw = '{"schedule":{},"schedule":{"A":6,"B":1,"C":5,"D":7,"E":3}}'
        self.check_fail(raw, "duplicate JSON key: schedule")

    def test_invalid_json_and_non_json_number(self) -> None:
        self.check_fail('{"schedule":', "invalid JSON")
        self.check_fail('{"schedule":{"A":NaN}}', "non-JSON number")

    def test_wrong_shape_and_ids(self) -> None:
        self.check_fail("[]", "expected an object")
        self.check_fail('{"schedule":{},"answer":1}', "only 'schedule'")
        self.check_fail('{"schedule":[]}', "schedule must be an object")
        self.check_fail(json.dumps({"schedule": {k: v for k, v in self.reference.items() if k != "A"}}), "missing=['A']")
        self.check_fail(json.dumps({"schedule": {**self.reference, "X": 2}}), "extra=['X']")

    def test_slot_type_allowed_and_collision(self) -> None:
        self.check_fail(json.dumps({"schedule": {**self.reference, "A": True}}), "must be an integer")
        self.check_fail(json.dumps({"schedule": {**self.reference, "A": 6.0}}), "must be an integer")
        self.check_fail(json.dumps({"schedule": {**self.reference, "A": 99}}), "not allowed")
        self.check_fail(json.dumps({"schedule": {**self.reference, "B": 6}}), "shared by")

    def test_environment_integration(self) -> None:
        env = StudyScheduleEnv(verify)
        task = env.reset(19)
        self.assertEqual(task, self.task)
        self.assertTrue(env.step(json.dumps({"schedule": self.reference}))["passed"])
        with self.assertRaises(RuntimeError):
            env.step(json.dumps({"schedule": self.reference}))

        attack = '{"schedule":{"A":2,"A":6,"B":1,"C":5,"D":7,"E":3}}'
        env.reset(19)
        self.assertIn("duplicate JSON key: A", env.step(attack)["reason"])

    def test_other_seed_witnesses(self) -> None:
        for seed in (0, 42):
            with self.subTest(seed=seed):
                task, reference = make_task(seed)
                self.assertEqual(
                    verify(task, json.dumps({"schedule": reference})),
                    {"passed": True, "reason": "ok"},
                )


if __name__ == "__main__":
    unittest.main()

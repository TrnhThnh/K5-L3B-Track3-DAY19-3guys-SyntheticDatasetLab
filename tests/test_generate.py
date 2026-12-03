import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from env import make_task


class DatasetTests(unittest.TestCase):
    def test_batch_preserves_raw_output_and_filters_by_verdict(self):
        script = Path(__file__).resolve().parents[1] / "generate.py"
        self.assertTrue(script.is_file(), "the batch runner must exist")
        from generate import main

        _, reference = make_task(19)
        valid = '  ' + json.dumps({"schedule": reference}) + '\n'
        invalid = '```json\n{}\n```'
        responses = [valid, invalid, TimeoutError("model timed out")]

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "batch"
            with patch("generate.call_model", side_effect=responses) as model:
                main(["run", "--seeds", "19", "--attempts", "3", "--out", str(output)])
            self.assertEqual(model.call_count, 3)

            def read_rows(name):
                return [json.loads(line) for line in (output / name).read_text(encoding="utf-8").splitlines()]

            log = read_rows("raw.jsonl")
            self.assertEqual([row["status"] for row in log], ["PASS", "FAIL", "ERROR"])
            self.assertEqual([row["raw_output"] for row in log], [valid, invalid, None])
            self.assertEqual([row["attempt"] for row in log], [1, 2, 3])
            self.assertEqual(read_rows("kept.jsonl"), log[:1])
            self.assertEqual(read_rows("rejected.jsonl"), log[1:2])
            summary = json.loads((output / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summary, {"calls": 3, "generated": 2, "kept": 1, "rejected": 1, "errors": 1})

            main(["filter", str(output / "raw.jsonl")])
            self.assertEqual(read_rows("kept.jsonl"), log[:1])

    def test_filter_reports_line_number_for_invalid_status(self):
        from generate import filter_log

        with tempfile.TemporaryDirectory() as directory:
            log = Path(directory) / "raw.jsonl"
            log.write_text('{"status":[]}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid status on line 1"):
                filter_log(log)

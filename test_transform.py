import csv
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("transform.py")


class TransformTests(unittest.TestCase):
    def run_job(self, directory, name, rows, scenarios="8"):
        input_path = Path(directory) / f"{name}-input.csv"
        output_path = Path(directory) / f"{name}-output.csv"
        with input_path.open("w", newline="") as source:
            writer = csv.writer(source)
            writer.writerow(["product", "price", "quantity"])
            writer.writerows(rows)
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            env={
                **os.environ,
                "JOB_INPUT_PATH": str(input_path),
                "JOB_OUTPUT_PATH": str(output_path),
                "JOB_SCENARIOS": scenarios,
            },
            capture_output=True,
            text=True,
        )
        if result.returncode:
            return result, []
        with output_path.open(newline="") as output:
            return result, list(csv.DictReader(output))

    def test_chunks_match_whole_and_repeated_rows(self):
        rows = [
            ["Widget", "10.25", "3"],
            ["Gadget, special\n edition", "4.50", "2"],
            ["Widget", "10.25", "3"],
        ]
        with tempfile.TemporaryDirectory() as directory:
            _, whole = self.run_job(directory, "whole", rows)
            _, first = self.run_job(directory, "first", rows[:1])
            _, second = self.run_job(directory, "second", rows[1:])
        self.assertEqual(whole, first + second)
        self.assertEqual(whole[0], whole[2])
        self.assertEqual(whole[0]["revenue"], "30.75")
        self.assertGreaterEqual(float(whole[0]["loss_probability"]), 0)
        self.assertLessEqual(float(whole[0]["loss_probability"]), 1)

    def test_empty_input_produces_header(self):
        with tempfile.TemporaryDirectory() as directory:
            result, rows = self.run_job(directory, "empty", [])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(rows, [])
            self.assertEqual(
                (Path(directory) / "empty-output.csv").read_text().strip(),
                "product,revenue,estimated_profit,loss_probability",
            )

    def test_scenario_count_must_be_positive(self):
        with tempfile.TemporaryDirectory() as directory:
            result, _ = self.run_job(directory, "invalid", [], scenarios="0")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("JOB_SCENARIOS must be a positive integer", result.stderr)


if __name__ == "__main__":
    unittest.main()
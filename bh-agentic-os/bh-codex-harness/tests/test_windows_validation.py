"""Portable negative controls for the Windows report. Native execution is a separate stage."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import validate_windows as validation
sys.path.pop(0)


class Validation(unittest.TestCase):
    def test_missing_or_duplicate_tests_block_promotion(self):
        original = {f"original-{i}" for i in range(validation.BASELINE)}
        result = unittest.TestResult()
        result.testsRun = len(original)
        names = sorted(original)
        for inventory in [names[1:], names + names[:1], names[1:] + ["other"]]:
            _, row = validation.summarize(inventory, original, result)
            self.assertEqual(row["status"], "FAIL")
        _, row = validation.summarize(names, original, result)
        self.assertEqual(row["original"], {"PASS": 113})

    def test_separate_groups_and_skips(self):
        original = {f"original-{i}" for i in range(validation.BASELINE)}
        result = unittest.TestResult()
        result.testsRun = len(original) + 1
        result.addSkip(self, "capability absent")
        rows, counts = validation.summarize([*original, self.id()], original, result)
        self.assertEqual(len(rows), 114)
        self.assertEqual(counts["added"], {"SKIPPED": 1})
        self.assertEqual(counts["original"], {"PASS": 113})
        self.assertEqual(counts["status"], "BLOCKED")

    def test_conservative_disposition(self):
        phases = {k: {"status": "PASS"} for k in
                  ("release", "host", "suite", "windows_controls", "upgrade_check", "browser", "source")}
        self.assertEqual(validation.disposition(phases), "GO")
        for key in phases:
            for failure in ["BLOCKED", "FAIL", "ERROR", "SKIPPED"]:
                self.assertEqual(validation.disposition({**phases, key: {"status": failure}}), "HOLD")
            self.assertEqual(validation.disposition({k: v for k, v in phases.items() if k != key}), "HOLD")

    def test_evidence_recheck_detects_drift(self):
        with tempfile.TemporaryDirectory() as scratch:
            out = Path(scratch)
            (out / "proof").write_bytes(b"private")
            self.assertEqual(validation.seal(out), 1)
            with patch.object(validation, "sha", side_effect=["a" * 64, "b" * 64]):
                with self.assertRaisesRegex(ValueError, "changed"):
                    validation.seal(out)


if __name__ == "__main__":
    unittest.main()

"""Exercise the fleet measurement contract without a native compiler."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
from pathlib import Path
import unittest
from unittest.mock import patch

PILOT = Path(__file__).resolve().parents[1] / "examples/fleet/run.py"
spec = importlib.util.spec_from_file_location("fleet_lab", PILOT)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)


def output(mode="clean"):
    return "\n".join(pilot.expected(mode)) + "\n"


class Fleet(unittest.TestCase):
    def test_clean_matrix_and_idle_tick(self):
        rows = output().splitlines()
        self.assertEqual(rows[0], "spawn 0 0 0")
        self.assertEqual(len(rows), 11)
        self.assertEqual(rows[2], "nearest headless 100 80 0 1 0 0 90 80 1 0 -1 -1 90 80 1 0 100")
        self.assertEqual(rows[9], "weakest culled 100 80 0 2 1 0 100 70 1 0 100 70 100 70 1 0 100")
        self.assertEqual(rows[10], "weakest late 100 80 0 2 0 0 100 70 1 0 100 70 100 70 1 0 100")
        pilot.compare("clean", 0, output().replace("\n", "\r\n"))

    def test_exact_fault_scope(self):
        expected = {
            "unknown_type": [0], "unstable_tie": [1, 6], "wrong_policy": [7, 8, 9, 10],
            "shared_damage": [2, 3, 4, 5, 7, 8, 9, 10], "cull_shot": [4, 9],
            "hud_authority": [2, 5, 7, 10], "stale_hud": [5, 10],
            "repeated_hit": [2, 3, 4, 5, 7, 8, 9, 10],
        }
        self.assertEqual(list(pilot.FAULTS), list(expected))
        for fault, affected in expected.items():
            clean, changed = pilot.expected("clean"), pilot.expected(fault)
            self.assertEqual([i for i, (a, b) in enumerate(zip(clean, changed, strict=True))
                              if a != b], affected, fault)

    def test_no_substitute_or_unexercised_mutation(self):
        for fault in ("clean", *pilot.FAULTS):
            for actual in ("clean", *pilot.FAULTS):
                if fault != actual:
                    with self.assertRaises(AssertionError):
                        pilot.compare(fault, 0, output(actual))
            with self.assertRaises(AssertionError):
                pilot.compare(fault, 0, output(fault).replace(" 100\n", " 999\n", 1))

    def test_abnormal_exit_and_incomplete_results(self):
        for code, text in ((1, output()), (-1, output()), (0, ""), (0, output() + "extra\n"),
                           (0, output().split("\n", 1)[1])):
            with self.assertRaises(ValueError):
                pilot.compare("clean", code, text)

    def test_driver_isolation_and_disposition(self):
        def run(response):
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()), patch.object(
                    pilot.cpp, "tool", return_value=("fake", "hash")), patch.object(
                    pilot, "exercise", side_effect=response) as exercise:
                status = pilot.main(["--compiler", "g++"])
                self.assertFalse(exercise.call_args.args[1].exists())
                return status

        self.assertEqual(run(None), 0)
        self.assertEqual(run(AssertionError("missed")), 1)
        self.assertEqual(run(pilot.cpp.Unavailable("no tool")), 2)
        self.assertEqual(run(ValueError("invalid")), 3)


if __name__ == "__main__":
    unittest.main()

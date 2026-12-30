"""Offline contract tests. The optional native/Wasm demonstration compiles separately."""
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

PILOT = Path(__file__).resolve().parents[1] / "examples/parity"
sys.path.insert(0, str(PILOT))
import parity
spec = importlib.util.spec_from_file_location("parity_run", PILOT / "run.py")
driver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(driver)
sys.path.pop(0)


class Replay(unittest.TestCase):
    def setUp(self):
        self.case = parity.scenario()
        self.states = parity.expected(self.case)

    def test_boundary_and_release(self):
        self.assertEqual(self.states[0], [0, -4, 3, 0])
        self.assertEqual(self.states[1], [1, -4, 2, 10])
        self.assertEqual(self.states[-2:], [[10, 4, 2, 10], [11, 4, 1, 20]])
        self.assertEqual(parity.expected(dict(seed=0, masks=[5, 6, 0]))[-1], [3, -8, 2, 10])

    def test_scenario_is_bounded_ordered_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plan"
            plan = dict(version=1, seed=3, ticks=4, inputs=[[0, "left"]])
            for change in [dict(seed=True), dict(version=2), dict(ticks=129), dict(clock="wall"),
                           dict(inputs=[[1, "left"], [1, "right"]]), dict(inputs=[[4, "fire"]]),
                           dict(inputs=[[0, "exec"]]), dict(inputs=[[False, "right"]])]:
                path.write_text(json.dumps(plan | change))
                with self.assertRaises(ValueError):
                    parity.scenario(path)
            path.write_text('{"version": 2,' + json.dumps(plan)[1:])
            with self.assertRaisesRegex(ValueError, "duplicate"):
                parity.scenario(path)

    def test_hello_cleanup_and_membership(self):
        case = dict(seed=21, masks=[4], scenario_sha256="a" * 64)
        session, digest = "b" * 32, "c" * 64
        raw = (f"HELLO 1 native {session} {digest} 15\n"
               "BEGIN 21 0 -4 3 0\nSTEP 4 1 -4 2 10\nEND 1\n")

        def decode(data):
            return parity.decode(data.encode(), "native", session, digest, case)

        self.assertTrue(all(parity.checks(decode(raw), case).values()))
        for key, replacement in [("HELLO 1", "HELLO 2"), ("native", "wasm"), (session, "stale"),
                                 (digest, "other"), (" 15", " 13"), ("21", "12"), ("END 1", "END 0"),
                                 ("STEP 4", "STEP -1"), ("END 1", "END 1\nEXTRA")]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                decode(raw.replace(key, replacement))

    def test_separate_failures(self):
        trace = dict(states=self.states, consumed=self.case["masks"])
        for key, index, field in [("initial", 0, 1), ("ticks", 4, 0), ("intermediate", 6, 3),
                                  ("final", -1, 2), ("consumed", 3, None)]:
            copy = deepcopy(trace)
            if field is None:
                copy[key][index] = 0
            else:
                copy["states"][index][field] += 1
            self.assertFalse(parity.checks(copy, self.case)[key])

    def sessions(self):
        rows = {}
        for name in ("native", "wasm", "native-repeat", "wasm-repeat", "wasm-late"):
            rows[name] = dict(session=name, target=name.split("-")[0], cleanup=True,
                              seed=self.case["seed"], scenario_sha256=self.case["scenario_sha256"],
                              states=deepcopy(self.states), consumed=list(self.case["masks"]),
                              build_sha256=name.removesuffix("-repeat"))
        rows["wasm-late"]["states"][-1] = [11, 4, 2, 10]
        return rows

    def test_exact_mutation_and_independent_oracle(self):
        rows = self.sessions()
        self.assertEqual(driver.compare(rows, self.case)["status"], "PASS")
        for final in [self.states[-1], [11, 4, 2, 11]]:
            rows["wasm-late"]["states"][-1] = final
            self.assertEqual(driver.compare(rows, self.case)["status"], "FAIL")
        rows = self.sessions()
        for row in rows.values():
            row["states"][2][1] = 99
        result = driver.compare(rows, self.case)
        self.assertTrue(result["clean_match"])
        self.assertEqual(result["status"], "FAIL")

    def test_repeats_are_new_sessions_on_the_same_build(self):
        for change in [dict(session="native"), dict(build_sha256="other"), dict(cleanup=False),
                       dict(target="wasm"), dict(scenario_sha256="other"), dict(seed=22)]:
            traces = self.sessions()
            traces["native-repeat"].update(change)
            with self.assertRaises(ValueError):
                driver.compare(traces, self.case)
        traces = self.sessions()
        del traces["wasm-late"]
        with self.assertRaises(ValueError):
            driver.compare(traces, self.case)

    def test_wrong_pin_and_missing_runtime_cannot_launch(self):
        build = PILOT / "sim.cpp"
        with patch.object(parity.subprocess, "run") as launch:
            with self.assertRaisesRegex(ValueError, "build changed"):
                parity.observe("native", build, "0" * 64, self.case)
            with patch.object(parity.shutil, "which", return_value=None), self.assertRaises(FileNotFoundError):
                parity.observe("wasm", build, parity.sha(build), self.case)
            launch.assert_not_called()


if __name__ == "__main__":
    unittest.main()

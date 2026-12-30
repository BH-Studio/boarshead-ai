"""No local compiler or profiler is required to test the diagnostic contract."""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

PILOT = Path(__file__).resolve().parents[1] / "examples/engineering/run.py"
spec = importlib.util.spec_from_file_location("cpp_fixture", PILOT)
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
cpp = pilot.cpp


class Engineering(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.enterContext(patch.object(cpp.common, "ROOT", self.root))
        self.enterContext(patch.dict(os.environ))
        os.environ.pop("BH_RUN", None)
        self.source = self.root / "Ship.cpp"
        self.source.write_text(pilot.CLEAN)
        tool = self.root / "mock-tool"
        tool.write_bytes(b"mock")
        self.compiler = (str(tool), cpp.common.sha(tool))

    def call(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = cpp.main(list(args))
        return status, out.getvalue().splitlines(), err.getvalue()

    def test_literal_compiler_and_tidy_options(self):
        with patch.object(cpp, "tool", return_value=self.compiler), patch.object(
                cpp, "invoke", side_effect=[(0, ""), (0, " ".join(cpp.CHECKS)), (0, "")]) as launch:
            status, labels, log = self.call("Ship.cpp", "--tidy")
        self.assertEqual((status, labels), (0, ["cpp.warnings", "cpp.tidy"]))
        self.assertIn(cpp.common.sha(self.source), log)
        command, listing, tidy = [c.args[0] for c in launch.call_args_list]
        self.assertIn("-Werror", command)
        self.assertEqual(command[-2:], ["-fsyntax-only", str(self.source)])
        self.assertIn("--list-checks", listing)
        self.assertIn("--config={}", tidy)
        self.assertEqual(tidy[-3:], [str(self.source), "--", "-std=c++17"])
        self.assertIn("--warnings-as-errors=*", tidy)

    def test_blocked_and_drift_are_distinct(self):
        with patch.dict(os.environ, PATH=""), patch.object(cpp, "invoke") as launch:
            self.assertEqual(self.call("Ship.cpp")[:2], (2, []))
            with patch.dict(os.environ, BH_RUN=str(self.root)):
                self.assertEqual(self.call("Ship.cpp")[:2], (3, []))
            launch.assert_not_called()
        with patch.object(cpp, "tool", return_value=(self.compiler[0], "0" * 64)), patch.object(
                cpp, "invoke") as launch:
            self.assertEqual(self.call("Ship.cpp")[:2], (3, []))
            launch.assert_not_called()

    def test_unknown_tidy_check_cannot_pass(self):
        with patch.object(cpp, "tool", return_value=self.compiler), patch.object(
                cpp, "invoke", side_effect=[(0, ""), (0, " ".join(cpp.CHECKS[:-1]))]):
            self.assertEqual(self.call("Ship.cpp", "--tidy")[:2], (2, []))

    def test_changed_input_rejected(self):
        def rewrite(_):
            self.source.write_text(pilot.CAST)
            return 0, ""
        with patch.object(cpp, "tool", return_value=self.compiler), patch.object(cpp, "invoke", rewrite):
            self.assertEqual(self.call("Ship.cpp")[:2], (3, []))

    def test_data_cannot_extend_flags_or_escape(self):
        with patch.object(cpp, "tool", return_value=self.compiler), patch.object(cpp, "invoke") as launch:
            for path in ("../Ship.cpp", "@bad.cpp", "Ship.cpp -x", "missing.cpp", "/Ship.cpp"):
                self.assertEqual(self.call(path)[:2], (3, []))
            for content in (b"", b"x" * (2**20 + 1)):
                self.source.write_bytes(content)
                self.assertEqual(self.call("Ship.cpp")[:2], (3, []))
            launch.assert_not_called()

    def test_compiler_failure_and_timeout(self):
        with patch.object(cpp, "tool", return_value=self.compiler), patch.object(
                cpp, "invoke", side_effect=[(1, "Ship.cpp:1:2: error: unused parameter"),
                                          (1, ""), (-1, "crash"), (1, "tool failed"),
                                          (0, "Ship.cpp:2:1: warning: unexpected"), subprocess.TimeoutExpired("test", 1)]):
            self.assertEqual(self.call("Ship.cpp")[:2], (1, ["cpp.failed.warnings"]))
            for _ in range(5):
                self.assertEqual(self.call("Ship.cpp")[:2], (3, []))

    def test_controls_reject_unrelated_failure_or_silent_mutant(self):
        for response in [(None, ""), ("warnings", "different warning")]:
            with patch.object(cpp, "inspect_unit", return_value=("digest", *response)):
                with self.assertRaises(AssertionError):
                    pilot.diagnostic(self.source, pilot.UNUSED, self.compiler,
                                     expected="warnings", marker="unused-parameter")

    def test_runtime_controls_require_named_diagnostic(self):
        for bad in ((1, "other fault"), (0, "")):
            with patch.object(cpp, "invoke", side_effect=[(0, ""), (0, ""), (0, ""), bad]):
                with self.assertRaises(AssertionError):
                    pilot.sanitizer(self.root, self.compiler, "undefined")


if __name__ == "__main__":
    unittest.main()

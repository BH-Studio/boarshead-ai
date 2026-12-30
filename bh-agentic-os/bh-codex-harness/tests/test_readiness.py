"""Readiness is local and advisory. Test the protocol without installed optional tools."""
import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import readiness as ready
sys.path.pop(0)


class Readiness(unittest.TestCase):
    def test_pwsh_minimum_and_redacted_failure(self):
        for value, state in [("7.7.1.0", "PASS"), ("7.2.0", "PASS"), ("7.1.9", "BLOCKED"),
                             ("5.1", "BLOCKED"), ("private-diagnostic", "ERROR")]:
            with self.subTest(value=value), patch.object(ready.shutil, "which", return_value="pwsh.exe"), \
                    patch.object(ready, "command", return_value=(0, value)) as run:
                row = ready.tool("pwsh")
                self.assertEqual(row["status"], state)
                self.assertNotIn("private-diagnostic", row["detail"])
                args = run.call_args.args[0]
                self.assertIn("-NoProfile", args)
                self.assertIn("-NonInteractive", args)
                self.assertNotIn("-ExecutionPolicy", args)

    def test_absent_command_and_timeout(self):
        with patch.object(ready.shutil, "which", return_value=None), patch.object(ready, "command") as run:
            self.assertEqual(ready.tool("pwsh")["status"], "BLOCKED")
            run.assert_not_called()
        with patch.object(ready, "command", side_effect=subprocess.TimeoutExpired("private", 1)):
            row = ready.probe(ready.package, "Pillow")
            self.assertEqual(row["status"], "ERROR")
            self.assertNotIn("private", row["detail"])

    def test_permission_error_does_not_suppress_other_results(self):
        exc = OSError("private-file")
        exc.winerror = 1314
        ok = ready.result("PASS", "fixture")
        with patch.object(ready, "tool", return_value=ok), patch.object(ready, "package", return_value=ok), \
                patch.object(ready, "filesystem", side_effect=[ok, exc, ok]):
            report = ready.assess(sys.executable)
        self.assertFalse(report["ready"])
        self.assertEqual(report["checks"]["symlink"]["status"], "BLOCKED")
        self.assertIn("1314", report["checks"]["symlink"]["detail"])
        self.assertEqual(report["checks"]["chromium"]["status"], "PASS")
        self.assertNotIn("private-file", json.dumps(report))

    def test_versions_and_chromium_discovery(self):
        with patch.object(ready, "command", return_value=(0, "1.62.0")):
            self.assertEqual(ready.package("playwright")["status"], "PASS")
            self.assertEqual(ready.package("Pillow")["status"], "BLOCKED")
        with patch.object(ready, "command", return_value=(1, "13.0.0")):
            self.assertEqual(ready.package("Pillow")["status"], "BLOCKED")
        with patch.object(ready, "command", return_value=(0, sys.executable)) as run:
            self.assertEqual(ready.chromium(None, False)["status"], "BLOCKED")
            self.assertEqual(ready.chromium("relative", True)["status"], "BLOCKED")
            run.assert_not_called()
            self.assertEqual(ready.chromium(None, True)["status"], "PASS")
            script = run.call_args.args[0][-1]
            self.assertIn("chromium.executable_path", script)
            self.assertNotIn("launch", script)

    def test_command_limits_environment_and_output(self):
        completed = subprocess.CompletedProcess([], 0, b"7.7.1\n", b"private")
        with patch.dict(os.environ, BH_NAKAMA_TEST_KEY="fixture", GITHUB_TOKEN="fixture"), \
                patch.object(ready.subprocess, "run", return_value=completed) as run:
            self.assertEqual(ready.command(["pwsh.exe"]), (0, "7.7.1"))
        options = run.call_args.kwargs
        self.assertNotIn("BH_NAKAMA_TEST_KEY", options["env"])
        self.assertNotIn("GITHUB_TOKEN", options["env"])
        self.assertFalse(options.get("shell"))
        self.assertGreater(options["timeout"], 0)

    def test_json_exit_codes(self):
        for passed, code in [(True, 0), (False, 2)]:
            report = {"ready": passed, "checks": {}}
            out = io.StringIO()
            with patch.object(ready, "assess", return_value=report), contextlib.redirect_stdout(out):
                self.assertEqual(ready.main(["--json"]), code)
            self.assertEqual(json.loads(out.getvalue()), report)


if __name__ == "__main__":
    unittest.main()

"""Offline driver contract tests. No login, network, compiler or model required."""
import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import raven


class RavenTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.cli = self.base / "Codex Desktop" / "codex.exe"
        self.cli.parent.mkdir()
        self.cli.write_bytes(b"native stand-in")
        self.cxx = self.base / "clang++.exe"
        self.cxx.write_bytes(b"compiler stand-in")
        self.check = self.base / "verified"
        self.check.mkdir()
        self.record = dict(mode="codex", model=raven.MODEL, executable=str(self.cli),
                           version="0.180.0-alpha.5.1", sha256=raven.digest(self.cli),
                           efforts=["low", "medium", "high"], auth="chatgpt", catalog="bundled",
                           probe=None, extraneous="do not copy")
        self.commands = []

    def fake(self, root, *args, **kw):
        self.commands.append(args)
        if "preview" in args:
            return json.dumps({"token": "confirm-only-this"})
        if "apply" in args:
            path = self.check / raven.MANAGED
            path.parent.mkdir(parents=True)
            path.write_text(json.dumps({"preflight": self.record}), encoding="utf-8")
        return "stub 1.0"

    def install(self, direct=True, probe=False):
        if probe:
            self.record["probe"] = dict(complete=True, input_tokens=10, output_tokens=2, total_tokens=12)
        with patch.object(raven, "run", side_effect=self.fake), patch.object(
                raven, "snapshot", return_value=self.base), patch.object(
                raven, "frozen_kit", return_value=(self.base, self.base)), patch.object(
                raven.shutil, "which", return_value=str(self.cxx)), contextlib.redirect_stdout(io.StringIO()):
            raven.preflight(self.check, str(self.cli) if direct else None, str(self.cxx), probe)
        return raven.read(self.check / "environment.json")

    def test_install_selects_binary_and_preserves_local_metadata(self):
        env = self.install()
        preview, apply = self.commands[-2:]
        self.assertEqual(preview[3], "preview")
        self.assertEqual(apply[3], "apply")
        self.assertEqual(preview[4:], apply[4:-2])
        self.assertEqual(apply[-2:], ("--confirm", "confirm-only-this"))
        self.assertIn("--synthetic", preview)
        self.assertEqual(preview[preview.index("--codex") + 1], str(self.cli))
        self.assertFalse(any("--probe" in args for args in self.commands))
        self.assertEqual(env["codex"], self.record["version"])
        self.assertEqual(env["codex_executable"], str(self.cli))
        self.assertEqual(env["codex_sha256"], raven.digest(self.cli))
        self.assertEqual(env["tree"], raven.TREE)
        self.assertEqual(env["installer_tree"], raven.TREE_121)
        self.assertIsNone(env["probe"])
        self.assertNotIn("do not copy", json.dumps(env))

    def test_optional_probe_authorized_only_in_installer(self):
        env = self.install(direct=False, probe=True)
        self.assertEqual(env["probe"]["total_tokens"], 12)
        self.assertEqual([c[3] for c in self.commands if "--probe" in c], ["preview", "apply"])
        self.assertTrue(all("--auto-codex" in c and "--codex" not in c for c in self.commands[-2:]))
        self.assertFalse(any("exec" in c for c in self.commands))

    def test_rejects_incompatible_preflight(self):
        self.record["efforts"].remove("high")
        with self.assertRaisesRegex(ValueError, "Incomplete automation"):
            self.install()
        self.assertFalse((self.check / "environment.json").exists())

    def test_fails_without_receipt_or_on_executable_drift(self):
        with self.assertRaisesRegex(ValueError, "Missing installation"):
            raven.checked_environment(self.check)
        env = self.install()
        with patch.object(raven.subprocess, "run") as sub:
            self.assertEqual(raven.checked_environment(self.check), env)
            sub.assert_not_called()
        for path in [self.cli, self.cxx]:
            data = path.read_bytes()
            path.write_bytes(b"replaced")
            with self.assertRaisesRegex(ValueError, "executable changed"):
                raven.checked_environment(self.check)
            path.write_bytes(data)
        file = self.check / "environment.json"
        file.write_text(json.dumps(dict(env, codex="0.154.0")), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "CLI path, version"):
            raven.checked_environment(self.check)
        (self.check / raven.MANAGED).write_text("{}", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "receipt changed"):
            raven.checked_environment(self.check)

    def test_unsafe_flag_combinations_rejected(self):
        start = ["--out", str(self.base / "new")]
        live = ["--live", "--budget", "100", "--checked", str(self.check)]
        for option in (["--live"], ["--live", "--budget", "100"], ["--check", "--budget", "100"],
                       ["--check", "--codex", "relative.exe"], live + ["--probe"],
                       live + ["--codex", str(self.cli)], live + ["--cxx", str(self.cxx)]):
            with self.subTest(args=option), self.assertRaises(ValueError):
                raven.arguments(start + option)

    def test_actionable_install_failure_without_logs(self):
        error = subprocess.CompletedProcess([], 2, b"raw output", b"private raw logs\nSTOP CLI too old\n")
        with patch.object(subprocess, "run", return_value=error):
            with self.assertRaisesRegex(ValueError, r"^Installation preview failed. STOP CLI too old$"):
                raven.run(self.base, *raven.PY, "install.py", "preview", installer=True)

    def test_nine_trials_use_one_cached_selection_and_exclude_probe(self):
        env = self.install(probe=True)
        live = self.base / "live"
        args = ["raven.py", "--live", "--checked", str(self.check), "--out", str(live), "--budget", "90"]
        self.commands.clear()

        def inspect(folder, task, remaining, checked):
            self.assertEqual(env, checked)
            return dict(task=task, plan=folder.name, comparable=True, total=10, phase="REVIEW",
                        advisory="PASS", worker=6, review=4, agent_ms=1), []

        with patch.object(sys, "argv", args), patch.dict(os.environ), patch.object(
                raven, "frozen_kit", return_value=(self.base, self.base)), patch.object(
                raven, "inspect", side_effect=inspect), patch.object(raven, "run", side_effect=self.fake), patch.object(
                raven.shutil, "which", return_value="git"), contextlib.redirect_stdout(io.StringIO()):
            raven.main()
        self.assertEqual(len(self.commands), 9)
        self.assertEqual(raven.read(live / "environment.json"), env)
        for i, command in enumerate(self.commands):
            self.assertIn("run.py", command)
            self.assertEqual(command[command.index("--codex") + 1], str(self.cli))
            self.assertEqual(command[command.index("--cxx") + 1], str(self.cxx))
            self.assertEqual(command[command.index("--budget") + 1], str(90 - i * 10))
            self.assertNotIn("--probe", command)


if __name__ == "__main__":
    unittest.main()

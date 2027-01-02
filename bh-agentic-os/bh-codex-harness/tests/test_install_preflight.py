"""Offline installation controls. No network, account, or model needed."""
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

import test_harness as lab
sys.path.insert(0, str(lab.DIST))
import codex_install as gate
import install


def completed(output=b"", error=b"", code=0):
    return subprocess.CompletedProcess([], code, output, error)


def catalog(model=gate.MODEL, levels=gate.EFFORTS):
    return json.dumps({"models": [{"slug": model, "supported_reasoning_levels":
                                   [{"effort": x} for x in levels]}]}).encode()


class Compatibility(unittest.TestCase):
    def test_release_threshold(self):
        for version in ("0.154.0", "0.170.9", "0.171.0-alpha.1", "malformed", "1.2"):
            with self.subTest(version=version), self.assertRaises(ValueError):
                gate.version_number("codex-cli " + version)
        for version in ("0.171.0", "0.180.0-alpha.5.1", "1.0.0"):
            self.assertEqual(gate.version_number("codex-cli " + version), version)

    def test_catalog_profile(self):
        gate.check_catalog(catalog())
        gate.check_catalog(b'[{"slug":"gpt-6.2-sol","supported_reasoning_levels":["low","medium","high"]}]')
        for raw in [b'not JSON', b'{}', b'null', catalog("other"), catalog(levels=["medium", "low"]),
                    catalog(levels=["high"]), catalog(levels=[])]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                gate.check_catalog(raw)

    def test_inventory_is_deduplicated_and_requires_a_choice(self):
        with tempfile.TemporaryDirectory() as tmp:
            name = "codex.exe" if os.name == "nt" else "codex"
            paths = [Path(tmp).resolve() / k / name for k in ("cli", "desktop")]
            for p in paths:
                p.parent.mkdir()
                p.write_bytes(b"fixture")
                p.chmod(0o755)
            value = os.pathsep.join(str(p.parent) for p in paths + paths)
            with patch.dict(os.environ, PATH=value), patch.object(gate, "windows_desktop", return_value=[]):
                self.assertEqual(gate.discover(), paths)
                with self.assertRaisesRegex(ValueError, "multiple Codex"):
                    gate.choose(None)
                self.assertEqual(gate.choose(paths[1]), (paths[1], [str(paths[0])]))
                with self.assertRaisesRegex(ValueError, "absolute"):
                    gate.choose(Path("codex"))
                with self.assertRaisesRegex(ValueError, "native"):
                    gate.choose(Path(sys.executable))

    def test_provider_error_is_redacted(self):
        with patch.object(gate.subprocess, "run", return_value=completed(
                b'model_not_in_accessible_catalog', b'private diagnostic', 1)) as run, \
                patch.dict(os.environ, OPENAI_API_KEY="example", BH_NAKAMA_TEST_KEY="lab"):
            with self.assertRaisesRegex(ValueError, "Service rejected") as err:
                gate.invoke("codex", ["exec", "--json"], Path.cwd(), live=True)
            self.assertNotIn("private", str(err.exception))
            self.assertNotIn("OPENAI_API_KEY", run.call_args.kwargs["env"])
            self.assertNotIn("BH_NAKAMA_TEST_KEY", run.call_args.kwargs["env"])
            run.assert_called_once()


class Installer(unittest.TestCase):
    def setUp(self):
        self.g = lab.Harness()
        self.addCleanup(self.g.doCleanups)
        self.g.setUp()
        name = "codex.exe" if os.name == "nt" else "codex"
        self.cli = self.g.tmp / name
        self.cli.write_bytes(b"fixture")
        self.cli.chmod(0o755)
        self.path = self.g.root / ".bh/install/managed.json"
        self.args = ["--codex", str(self.cli)]
        self.version = "0.180.0-alpha.5.1"
        self.login = b"Logged in using ChatGPT\n"
        self.catalog = catalog()
        self.events = [dict(type="turn.started"),dict(type="turn.completed", usage=dict(
            input_tokens=60,output_tokens=10,cached_input_tokens=55,reasoning_output_tokens=4))]
        self.marker = b"MODEL_TEST_SUCCESS\n"
        self.live = 0
        self.pairs = []
        self.help_text = (b"--ephemeral --json --sandbox --no-read-memories --ignore-user-config "
                          b"--output-schema --output-last-message --skip-git-repo-check")
        self.invoked = []
        p = patch.object(gate, "invoke", side_effect=self.invoke)
        p.start()
        self.addCleanup(p.stop)
        p = patch.object(gate, "discover", return_value=[self.cli])
        p.start()
        self.addCleanup(p.stop)

    def invoke(self, path, args, cwd, *, live=False):
        self.assertEqual(path, self.cli)
        self.assertNotEqual(Path(cwd), self.g.root)
        self.invoked.append(args[0])
        if args==["--version"]:
            return completed(("codex-cli " + self.version).encode())
        if args==["login","status"]:
            return completed(error=self.login)
        if args==["debug","models","--bundled"]:
            return completed(self.catalog)
        if args==["exec","--help"]:
            return completed(self.help_text)
        self.assertTrue(live)
        self.assertEqual(args[:3], ["exec","--ephemeral","--json"])
        model = args[args.index("--model")+1]
        effort = next(a.split('"')[1] for a in args if a.startswith("model_reasoning_effort="))
        self.pairs.append((model, effort))
        self.assertEqual(args[args.index("--sandbox")+1], "read-only")
        if "--no-read-memories" not in args:
            self.assertEqual((model, effort), ("gpt-6.2-sol", "medium"))
        self.assertIn('features.multi_agent=false', args)
        self.assertEqual(list(p.name for p in Path(cwd).iterdir()),[".git"])
        self.live += 1
        Path(args[args.index("--output-last-message")+1]).write_bytes(self.marker)
        return completed(b"\n".join(json.dumps(e).encode() for e in self.events))

    def call(self, mode, *args):
        out=io.StringIO()
        with contextlib.redirect_stdout(out), patch.object(sys,"argv",
               ["install.py",mode,"--target",str(self.g.root),"--project","Lab",*args]):
            install.main()
        return json.loads(out.getvalue().splitlines()[0]) if mode=="preview" else out.getvalue()

    def test_cli_too_old_before_any_write(self):
        self.version="0.154.0"
        with self.assertRaisesRegex(ValueError, "0.171.0"):
            self.call("preview")
        self.assertEqual(self.invoked, ["--version"])
        self.assertFalse((self.g.root/".bh").exists())

    def test_login_and_missing_effort_stop_before_probe(self):
        self.login=b"Logged in using an API key"
        with self.assertRaisesRegex(ValueError,"ChatGPT"):
            self.call("preview",*self.args,"--probe")
        self.login=b"Logged in using ChatGPT"
        self.catalog=catalog(levels=["low","medium"])
        with self.assertRaisesRegex(ValueError,"high"):
            self.call("preview",*self.args,"--probe")
        self.assertEqual(self.live,0)
        self.assertFalse(self.path.exists())

    def test_approval_binds_executable_and_live_request(self):
        p=self.call("preview",*self.args)
        with self.assertRaisesRegex(ValueError,"stale"):
            self.call("apply",*self.args,"--probe","--confirm",p["token"])
        self.cli.write_bytes(b"changed fixture")
        with self.assertRaisesRegex(ValueError,"stale"):
            self.call("apply",*self.args,"--confirm",p["token"])
        self.assertFalse(self.path.exists())
        self.assertEqual(self.live,0)

    def test_single_probe_and_local_receipt(self):
        options=[*self.args,"--probe","--synthetic"]
        p=self.call("preview",*options)
        self.assertTrue(p["probe_requested"])
        self.assertEqual(self.live,0)
        self.call("apply",*options,"--confirm",p["token"])
        record=lab.read(self.path)["preflight"]
        self.assertEqual(self.live,1)
        self.assertEqual(record["probe"]["total_tokens"],70)
        self.assertTrue(record["probe"]["complete"])
        self.assertEqual(record["sha256"],gate.fingerprint(self.cli))
        self.assertNotIn("MODEL_TEST_SUCCESS",self.path.read_text())
        self.assertNotIn("Logged in",self.path.read_text())
        self.assertFalse((self.g.root/"Tools/BH/codex_install.py").exists())
        self.g.commit()
        self.g.bh("preflight")
        self.g.bh("inventory")
        self.assertEqual(self.g.git("ls-files",".bh/install"),"")
        self.assertEqual(self.live,1)
        with self.assertRaisesRegex(ValueError,"stale"):
            self.call("apply",*options,"--confirm",p["token"])
        self.assertEqual(self.live,1)

    def test_exclude_conditional_max_explicitly(self):
        self.catalog = catalog("gpt-6.3-astra", ["high", "xhigh"])
        args = [*self.args, "--profile", "enhanced", "--no-max", "--probe"]
        preview = self.call("preview", *args)
        self.assertEqual(preview["preflight"]["probe_calls"], 2)
        self.assertNotIn("escalation", preview["preflight"]["routes"])
        self.assertEqual(self.live, 0)
        with self.assertRaisesRegex(ValueError, "--no-max"):
            self.call("preview", *self.args, "--profile", "release", "--no-max")

    def test_enhanced_probes_are_explicit_and_deduplicated(self):
        args = [*self.args, "--profile", "enhanced", "--probe"]
        self.catalog = catalog("gpt-6.3-astra", ["high", "xhigh", "max"])
        preview = self.call("preview", *args)
        self.assertEqual(preview["preflight"]["probe_calls"], 3)
        self.assertEqual(self.live, 0)
        self.call("apply", *args, "--confirm", preview["token"])
        record = lab.read(self.path)["preflight"]
        self.assertEqual(self.pairs, [("gpt-6.3-astra", level) for level in ("high", "xhigh", "max")])
        self.assertEqual(record["probe"]["total_tokens"], 210)
        self.assertEqual(len(record["probe"]["routes"]), 3)
        self.assertTrue(record["probe"]["complete"])

    def test_enhanced_does_not_downgrade_or_probe_on_denial(self):
        args = [*self.args, "--profile", "enhanced", "--probe"]
        self.catalog = catalog("gpt-6.3-astra", ["high", "xhigh"])
        with self.assertRaisesRegex(ValueError, "max"):
            self.call("preview", *args)
        self.catalog = catalog("gpt-6.3-astra", ["high", "xhigh", "max"])
        self.help_text = self.help_text.replace(b"--no-read-memories", b"")
        with self.assertRaisesRegex(ValueError, "no-read-memories"):
            self.call("preview", *args)
        self.assertEqual(self.live, 0)
        self.assertFalse(self.path.exists())

    def test_enhanced_wrong_reported_model_stops_immediately(self):
        args = [*self.args, "--profile", "enhanced", "--probe"]
        self.catalog = catalog("gpt-6.3-astra", ["high", "xhigh", "max"])
        preview = self.call("preview", *args)
        self.events[0]["model"] = gate.MODEL
        with self.assertRaisesRegex(ValueError, "unexpected model"):
            self.call("apply", *args, "--confirm", preview["token"])
        self.assertEqual(self.live, 1)
        self.assertFalse(self.path.exists())

    def test_bad_probe_never_mutates_target(self):
        p=self.call("preview",*self.args,"--probe")
        valid=self.events
        for self.marker,self.events in [(b"NO",valid),(b"MODEL_TEST_SUCCESS",[]),
                (b"MODEL_TEST_SUCCESS",valid*2),
                (b"MODEL_TEST_SUCCESS",valid+[dict(type="item.completed",item=dict(type="command_execution"))]),
                (b"MODEL_TEST_SUCCESS",valid+[dict(type="thread.started",model="other")])]:
            with self.assertRaises(ValueError):
                self.call("apply",*self.args,"--probe","--confirm",p["token"])
            self.assertFalse((self.g.root/".bh").exists())
            self.assertFalse((self.g.root/"AGENTS.md").exists())

    def test_no_automatic_probe_and_offline_rollback(self):
        p=self.call("preview")
        self.call("apply","--confirm",p["token"])
        self.assertIsNone(lab.read(self.path)["preflight"]["probe"])
        self.assertEqual(self.live,0)
        self.assertEqual(self.call("preview")["changes"],[])
        self.invoked.clear()
        self.call("rollback","--confirm",p["token"])
        self.assertFalse(self.invoked)

    def test_manual_and_lab_modes(self):
        for opts in (["--manual"],["--synthetic"]):
            p=self.call("preview",*opts)
            self.assertEqual(p["preflight"],{"mode":"manual"})
            with self.assertRaisesRegex(ValueError,"needs a Codex install"):
                self.call("preview",*opts,"--probe")
        self.assertFalse(self.invoked)
        p=self.call("preview","--synthetic","--auto-codex")
        self.assertEqual(p["preflight"]["executable"],str(self.cli))

    def test_metadata_only_reselection_preserves_rollback(self):
        p=self.call("preview","--manual")
        self.call("apply","--manual","--confirm",p["token"])
        self.assertEqual(lab.read(self.path)["preflight"]["mode"],"manual")
        later=self.call("preview",*self.args)
        self.assertEqual(later["changes"],[])
        self.call("apply",*self.args,"--confirm",later["token"])
        self.assertEqual(lab.read(self.path)["preflight"]["mode"],"codex")
        self.call("rollback","--confirm",p["token"])
        self.assertFalse((self.g.root/"AGENTS.md").exists())

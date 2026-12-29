"""Nakama design coverage, routing, local bindings and installed overlay. No services."""
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import common
import nakama_contract as nk
import rules
import runners

EXAMPLE = DIST / "examples/nakama/package.json"


class Nakama(unittest.TestCase):
    def setUp(self):
        self.m = common.read(EXAMPLE)
        self.cfg = dict(project="NakamaLab", synthetic=True, targets=["native"],
                        protected=[], review="advisory")
        self.page = nk.selected(self.m)[0]
        self.n = common.parse(self.page["text"])

    def validate(self, profile):
        self.page["text"] = json.dumps(profile)
        return rules.validate(self.m, self.cfg)

    def test_dedicated_and_unmarked(self):
        self.assertEqual(len(self.n["proof"]), 16)
        self.assertIs(rules.validate(self.m, self.cfg), self.m)
        self.m["knowledge"].remove(self.page)
        self.assertIs(rules.validate(self.m, self.cfg), self.m)

    def test_other_topologies(self):
        for mode, runtime, additions in [("nakama", "typescript", ["match_handler", "authority", "results"]),
                                          ("nakama", "lua", ["match_handler", "authority", "results"]),
                                          ("relayed", "none", ["host_loss"])]:
            with self.subTest(mode=mode, runtime=runtime):
                profile = copy.deepcopy(self.n)
                profile.update(topology=mode, runtime=runtime, services=[])
                topics = sorted(nk.COMMON) + ["target/native"] + additions
                if runtime != "none":
                    topics.append("runtime")
                profile["proof"] = {key: "Play" for key in topics}
                check = self.m["checks"][-1]
                check.update(kind="junit", expect=["nakama." + key for key in topics], minimum=len(topics))
                self.assertIs(self.validate(profile), self.m)
                del profile["proof"][additions[0]]
                with self.assertRaisesRegex(ValueError, "missing Nakama integration proof"):
                    self.validate(profile)

    def test_slice_requires_a_deferred_list_and_relevant_check(self):
        self.n.update(scope="slice", proof={"identity": "SignIn"})
        with self.assertRaisesRegex(ValueError, "deferrals"):
            self.validate(self.n)
        self.n.update(deferred=["Gameplay and service proof in M02"])
        self.assertIs(self.validate(self.n), self.m)
        for proof in ({}, {"identity": "Access"}, {"host_loss": "Play"}):
            with self.subTest(proof=proof), self.assertRaises(ValueError):
                self.validate(dict(self.n, proof=proof))

    def test_reject_ambiguous_or_unsupported_design(self):
        cases = [dict(topology="hybrid"), dict(runtime="cpp"), dict(topology="nakama", runtime="none"),
                 dict(provider="Headless"), dict(scope="partial"), dict(profile="nakama/2"),
                 dict(clients={}), dict(clients={"native": "latest"}), dict(server_pin="nakama:latest"),
                 dict(services=["rpc", "rpc"]), dict(services=["fiction"]), dict(entry="  "),
                 dict(unknown=True), dict(deferred=["not yet verified"]), dict(proof={"identity": "Missing"})]
        for change in cases:
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.validate(dict(self.n, **change))
        del self.n["recovery"]
        with self.assertRaisesRegex(ValueError, "missing or unknown"):
            self.validate(self.n)

    def test_every_proof_topic_is_required(self):
        for topic in self.n["proof"]:
            n = copy.deepcopy(self.n)
            del n["proof"][topic]
            with self.subTest(topic=topic), self.assertRaisesRegex(ValueError, "missing Nakama integration proof"):
                self.validate(n)
        self.n["services"].append("chat")
        with self.assertRaisesRegex(ValueError, "proof chat"):
            self.validate(self.n)

    def test_acceptance_requires_real_runner_contract(self):
        check = self.m["checks"][-1]
        for change in (dict(kind="output"), dict(runner="NakamaRelayProbe"),
                       dict(expect=["other"]), dict(expect=check["expect"][:-1])):
            with self.subTest(change=change), patch.dict(check, change), self.assertRaises(ValueError):
                self.validate(self.n)
        with patch.dict(self.m, profile="feature"):
            checks = rules.index(self.m["checks"])
            with self.assertRaisesRegex(ValueError, "milestone checks"):
                nk.validate_nakama(self.m, checks, {"NakamaOnline": "create"})

    def test_dedicated_requires_server_and_host(self):
        checks = rules.index(self.m["checks"])
        for layer in ("server", "adapter"):
            placements = [p for p in self.m["placements"] if p["module"]["layer"] != layer]
            with self.subTest(layer=layer), patch.dict(self.m, placements=placements), \
                    self.assertRaisesRegex(ValueError, "placement|adapter"):
                nk.validate_nakama(self.m, checks, {"NakamaOnline": "create"})

    def test_malformed_or_duplicate_page(self):
        for raw in ('{"a":1,"a":2}', '[]', 'NaN', 'not-json'):
            with self.subTest(raw=raw), patch.dict(self.page, text=raw), self.assertRaises(ValueError):
                rules.validate(self.m, self.cfg)
        with patch.dict(self.page, name="nakamaintegration"), self.assertRaisesRegex(ValueError, "exact"):
            rules.validate(self.m, self.cfg)
        self.m["knowledge"].append(copy.deepcopy(self.page))
        with self.assertRaisesRegex(ValueError, "duplicate knowledge"):
            rules.validate(self.m, self.cfg)

    def test_worker_and_review_routing(self):
        with tempfile.TemporaryDirectory() as d, patch.object(runners, "RUN", Path(d)), \
                patch.object(runners, "safe", side_effect=lambda p: p), \
                patch.object(runners, "bindings", return_value={"codex": {"args": []}}), \
                patch.object(runners, "launch", return_value=2) as run:
            for role in ("worker", "verdict"):
                with self.assertRaisesRegex(ValueError, "Codex invocation failed"):
                    runners.agent(role, self.m, "U1", "evidence", 30)
                prompt = run.call_args.args[-1]
                self.assertIn("bh-nakama-verify", prompt)
                self.assertIn("Never start services", prompt)
                self.assertIn("read-only" if role == "verdict" else "workspace-write", run.call_args.args[1])

    def test_lab_key_is_scoped(self):
        with patch.dict(os.environ, BH_NAKAMA_TEST_KEY="fake"), tempfile.TemporaryDirectory() as d:
            for i, (name, prompt, want) in enumerate([("codex", "review", False), ("Build", None, False),
                                                      ("NakamaRelayProbe", None, False)]):
                exe = Path(sys.executable).resolve()
                item = dict(name=name, exe=str(exe), sha256=common.sha(exe), inputs=[], timeout=10,
                            args=["-B", "-c", "import os;print('BH_NAKAMA_TEST_KEY' in os.environ)"])
                folder = Path(d) / str(i)
                folder.mkdir()
                self.assertEqual(runners.launch(item, [], folder, 10, prompt), 0)
                self.assertEqual((folder / "stdout").read_text().strip(), str(want))

    def test_installed_import_and_binding(self):
        def call(*argv):
            result = subprocess.run(argv, cwd=root, capture_output=True, text=True, timeout=90)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            return result.stdout

        with tempfile.TemporaryDirectory(dir=DIST.parent) as d:
            root = Path(d)
            call("git", "init", "-q", "-b", "lab")
            python = [sys.executable, "-B"]
            install = [*python, DIST / "install.py"]
            options = ["--target", root, "--project", "NakamaLab", "--synthetic", "--platform", "native"]
            token = json.loads(call(*install, "preview", *options))["token"]
            call(*install, "apply", *options, "--confirm", token)
            cli = [*python, "Tools/BH/bh.py"]
            self.assertEqual(call(*cli, "--version").strip(), common.read(DIST / "release.json")["version"])
            for name in ("client", "server", "verify"):
                self.assertTrue((root / f".agents/skills/bh-nakama-{name}/SKILL.md").is_file())
            call(*cli, "validate", EXAMPLE)
            call(*cli, "import", EXAMPLE)
            saved = root / "Docs/BH/Architecture/M01/r1/NakamaIntegration.md"
            self.assertEqual(common.read(saved), self.n)
            self.assertEqual(common.read(root / "Docs/BH/Milestones/M01/r1/package.json"), self.m)
            if shutil.which("pwsh"):
                script = "Tools/BH/Test-NakamaRelay.ps1"
                call(*cli, "bind", "NakamaRelayProbe", "pwsh", "--input", script, "--timeout", "120",
                     "--", "-NoProfile", "-NonInteractive", "-File", script, "-ConfirmDisposable", "-Port", "7350")
                binding = common.read(root / ".bh/local.json")["bindings"][0]
                self.assertEqual(binding["inputs"][0]["sha256"], common.sha(root / script))
                self.assertIn("-ConfirmDisposable", binding["args"])
            self.assertFalse(json.loads(call(*install, "preview", *options))["changes"])

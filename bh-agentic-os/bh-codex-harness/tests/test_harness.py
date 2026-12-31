"""Disposable integration and rejection tests. Never contact a model or network."""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

DIST = Path(__file__).resolve().parents[1]
LAB = DIST / "examples/lab"
PY = [sys.executable, "-B"]
TOOLS = Path("Tools/BH")
CLI = PY + [TOOLS / "bh.py"]
PACK = Path("Docs/BH/Milestones/M01/r1/package.json")
WHO = ["--by", "FixtureProducer", "--source", "fixture-only"]


def read(path):
    return json.loads(path.read_bytes())


def write(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(json.dumps(data), encoding="utf8")


class Harness(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=DIST.parent)
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.root = self.tmp / "Game With Spaces"
        self.root.mkdir()
        self.git("init", "-q", "-b", "lab")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.longpaths", "true")
        self.git("config", "commit.gpgsign", "false")
        self.pkg = self.tmp / "input.json"
        self.m = read(LAB / "package.json")
        self.install = ["--target", self.root, "--project", "Lab", "--synthetic"]

    def call(self, *args, bad=False):
        r = subprocess.run([str(x) for x in args], cwd=self.root, capture_output=True,
                           text=True, timeout=60)
        self.assertEqual(r.returncode, 2 if bad else 0, f"{args}\n{r.stdout}\n{r.stderr}")
        return r.stdout + r.stderr

    def git(self, *args):
        return self.call("git", *args).strip()

    def bh(self, *args, **kw):
        return self.call(*CLI, *args, **kw)

    def setup_tool(self, mode, *args, **kwargs):
        return self.call(*PY, DIST / "install.py", mode, *self.install, *args, **kwargs)

    def installed(self):
        preview = json.loads(self.setup_tool("preview"))
        self.assertFalse((self.root / "AGENTS.md").exists())
        self.setup_tool("apply", "--confirm", preview["token"])
        return preview["token"]

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    @property
    def data(self):
        return read(self.root / ".bh/runtime/active.json")["data"]

    @property
    def s(self):
        return self.data["state"]

    def configure(self, simulated=False):
        self.installed()
        write(self.pkg, self.m)
        self.bh("validate", self.pkg)
        self.bh("import", self.pkg)
        shutil.copy(LAB / "probe.py", self.root / "probe.py")
        for runner, key in [("ReadMarker", "first"), ("ReadPolicy", "second")]:
            self.bh("bind", runner, sys.executable, "--input", "probe.py", "--", "-B", "probe.py", key)
        if simulated:
            self.bh("bind", "codex", sys.executable, "--", "-B", DIST / "tests/simulated_agent.py")
        self.commit()
        self.bh("preflight")

    def start(self, simulated=False):
        self.configure(simulated)
        self.bh("plan", PACK)
        self.bh("approve", "--plan", self.s["plan"], *WHO)
        if not simulated:
            self.bh("begin")

    def marker(self, second=False, value=None):
        path = self.root / ("Game/Policy/marker.txt" if second else "Modules/Actions/marker.txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value or ("title" if second else "lifecycle"))

    def test_install_idempotence_collision_and_rollback(self):
        token = self.installed()
        self.assertFalse(json.loads(self.setup_tool("preview"))["changes"])
        policy = self.root / ".bh/modules.json"
        original = policy.read_bytes()
        policy.write_text("edited")
        self.assertFalse(json.loads(self.setup_tool("preview"))["changes"])
        self.assertIn("preserving", self.setup_tool("rollback", "--confirm", token, bad=True))
        # The installer normalizes the template to LF. Restore exactly what was installed.
        policy.write_bytes(original)
        self.setup_tool("rollback", "--confirm", token)
        self.assertFalse((self.root / "AGENTS.md").exists())
        (self.root / "AGENTS.md").write_text("existing")
        self.assertIn("collision", self.setup_tool("preview", bad=True))

    def test_crlf_source_does_not_waive_edited_file_protection(self):
        # Exercise an actual CRLF release even on hosts that check out only LF.
        dist = self.tmp / "CRLF release"
        shutil.copytree(DIST / "project-template", dist / "project-template",
                        ignore=shutil.ignore_patterns("__pycache__"))
        for name in ("install.py", "codex_install.py", "release.json"):
            shutil.copyfile(DIST / name, dist / name)
        source = dist / "project-template/.bh/modules.json"
        raw = source.read_bytes().replace(b"\r\n", b"\n")
        source.write_bytes(raw.replace(b"\n", b"\r\n"))
        self.assertNotEqual(raw, source.read_bytes())
        tool = [*PY, dist / "install.py"]
        token = json.loads(self.call(*tool, "preview", *self.install))["token"]
        self.call(*tool, "apply", *self.install, "--confirm", token)
        installed = self.root / ".bh/modules.json"
        original = installed.read_bytes()
        self.assertEqual(original, raw)
        # Even a newline-only change to the installed file must block rollback.
        shutil.copyfile(source, installed)
        rollback = [*tool, "rollback", *self.install, "--confirm", token]
        self.assertIn("preserving edited file .bh/modules.json", self.call(*rollback, bad=True))
        self.assertEqual(installed.read_bytes(), source.read_bytes())
        self.assertTrue((self.root / "AGENTS.md").exists())
        installed.write_bytes(original)
        self.call(*rollback)
        self.assertFalse(installed.exists())

    def test_preview_lease(self):
        preview = json.loads(self.setup_tool("preview"))
        self.install.append("--platform")
        self.install.append("other")
        self.assertIn("stale", self.setup_tool("apply", "--confirm", preview["token"], bad=True))

    def test_installation_inventory(self):
        self.installed()
        for key in ("project-template/.bh/bh.schema.json", "contracts/bh.schema.json"):
            self.assertEqual(read(DIST / key), read(self.root / ".bh/bh.schema.json"))
        inbound = read(DIST / "chatgpt-project/Knowledge/K13_MILESTONE.schema.json")
        for key, definition in inbound["$defs"].items():
            self.assertEqual(definition, read(DIST / "contracts/bh.schema.json")["$defs"][key])
        roles = list(self.root.glob(".codex/agents/*.toml"))
        self.assertEqual(len(roles), 10)
        for path in roles:
            self.assertEqual(tomllib.loads(path.read_text())["name"], path.stem)
        skills = list(self.root.glob(".agents/skills/*/SKILL.md"))
        self.assertEqual(len(skills), 18)
        self.assertIn(self.root / ".agents/skills/bh-coordination/SKILL.md", skills)
        for path in skills:
            self.assertIn("name: " + path.parent.name, path.read_text(encoding="utf8"))

    def test_contract_rejections(self):
        self.installed()
        for path, value in [
            (["version"], "0.9"), (["project"], "Elsewhere"), (["synthetic"], False),
            (["revision"], True), (["knowledge"], []), (["checks", 0, "minimum"], 0),
            (["units", 0, "paths"], ["../outside"]), (["units", 0, "paths"], [".bh/project.json"]),
            (["protected"], ["Modules"]), (["placements", 0, "portable"], False),
            (["placements", 0, "title_policy"], True), (["placements", 0, "purpose"], "host"),
            (["placements", 0, "module", "depends"], ["Policy"]),
            (["placements", 0, "module", "depends"], ["Actions"]),
            (["placements", 1, "module", "capabilities"], ["Lifecycle"]),
            (["placements", 1, "module", "verified_targets"], ["linux"]),
            (["checks", 0, "after"], ["Second"]), (["checks", 1, "criterion"], "Neutral"),
            (["checks", 1, "runner"], "codex"), (["units", 0, "after"], ["U2"]),
            (["unknown"], "unsafe"), (["placements", 1, "action"], "promote")]:
            with self.subTest(path=path, value=value):
                data = read(LAB / "package.json")
                d = data
                for k in path[:-1]:
                    d = d[k]
                d[path[-1]] = value
                write(self.pkg, data)
                self.assertIn("STOP", self.bh("validate", self.pkg, bad=True))
        self.pkg.write_text('{"id":1,"id":2}')
        self.assertIn("duplicate", self.bh("validate", self.pkg, bad=True))

    def test_producer_gates_and_immutable_intake(self):
        self.configure()
        self.m["objective"] += " altered"
        write(self.pkg, self.m)
        self.assertIn("immutable", self.bh("import", self.pkg, bad=True))
        self.bh("plan", PACK)
        self.bh("begin", bad=True)
        self.bh("approve", "--plan", "0"*64, *WHO, bad=True)
        self.bh("accept", "--candidate", self.s["candidate"], *WHO, bad=True)
        self.bh("archive", "--cancel", "demonstration complete")
        self.assertFalse((self.root / ".bh/runtime/active.json").exists())

    def test_unbound_and_missing_evidence(self):
        self.configure()
        (self.root / ".bh/local.json").unlink()
        self.assertIn("bind required", self.bh("plan", PACK, bad=True))

    def test_manual_cycle_and_reconciliation(self):
        self.start()
        self.marker()
        self.bh("verify", "--profile", "fast")
        self.assertEqual(self.s["unit"], 0)
        self.bh("verify")
        self.bh("pause")
        self.bh("resume", *WHO)
        self.marker(True)
        self.bh("verify")
        self.bh("verify")
        self.assertEqual(self.s["phase"], "REVIEW")
        candidate = self.s["candidate"]
        self.bh("review", LAB / "verdict.json", "--candidate", candidate, *WHO)
        self.bh("return")
        pointer = next(self.root.glob("Docs/BH/State/**/latest.json"))
        self.assertEqual(read(pointer)["phase"], "READY_FOR_HUMAN_REVIEW")
        for key, proof in read(pointer)["files"].items():
            self.assertEqual(hashlib.sha256((self.root / key).read_bytes()).hexdigest(), proof)
        self.bh("reconcile", "--commit", self.commit())
        self.bh("inspect-return", pointer.relative_to(self.root).as_posix(), "--commit", self.git("rev-parse", "HEAD"))
        self.bh("accept", "--candidate", candidate, *WHO, bad=True)
        self.bh("accept", "--candidate", candidate, *WHO, "--observations", LAB / "observations.json")
        self.bh("return")
        self.assertEqual(read(pointer)["phase"], "ACCEPTED")
        self.bh("reconcile", "--commit", self.commit())
        self.bh("adopt", "--candidate", candidate)
        result = json.loads(self.bh("classify", "Lifecycle", "--purpose", "capability", "--title-policy"))
        self.assertEqual(result["layers"], ["module", "game"])
        self.assertEqual(result["candidates"][0][1], "Actions")
        self.assertEqual(len(read(self.root / ".bh/modules.json")["modules"]), 2)
        self.assertFalse(self.git("ls-files", ".bh/runtime", ".bh/local.json", ".bh/install"))

    def test_simulated_agent_and_stale_candidate(self):
        self.start(True)
        self.bh("auto", "--review")
        self.assertEqual(self.s["phase"], "READY_FOR_HUMAN_REVIEW")
        self.assertEqual(len(self.data["attempts"]), 2)
        self.marker(value="silent edit")
        self.assertIn("stale", self.bh("return", bad=True))

    def test_independence_and_artifact_integrity(self):
        self.m["review"] = "independent"
        self.start(True)
        self.bh("auto", "--review")
        self.assertEqual(self.s["phase"], "REVIEW")
        args = ("review", LAB / "verdict.json", "--candidate", self.s["candidate"], *WHO)
        self.bh(*args, bad=True)
        self.bh(*args, "--independent")
        evidence = self.data["evidence"][-1]["artifacts"]
        (self.root / ".bh/runtime" / evidence[0]["path"]).write_text("changed")
        self.assertIn("altered", self.bh("check", bad=True))

    def test_failed_repair_fingerprint(self):
        self.start()
        self.marker(value="red")
        self.bh("verify", bad=True)
        self.assertEqual(self.s["phase"], "FAILED")
        self.bh("repair")
        self.bh("verify", bad=True)
        self.assertEqual(self.s["phase"], "BLOCKED")
        self.bh("repair", bad=True)
        self.bh("return")

    def test_out_of_scope_and_frozen_runner(self):
        self.start()
        self.marker(True)
        self.assertIn("outside current unit", self.bh("check", bad=True))
        local = self.root / ".bh/local.json"
        config = read(local)
        config["bindings"][0]["args"].append("changed")
        write(local, config)
        self.assertIn("binding change", self.bh("verify", bad=True))

    def test_local_git_publication_and_readback(self):
        self.install.remove("--synthetic")
        self.install.append("--manual")  # Exercise real Git transport without a Codex login.
        self.m["synthetic"] = False
        self.configure()
        remote = self.tmp / "bare.git"
        self.git("init", "--bare", "-q", remote)
        self.git("remote", "add", "origin", remote)
        probe = subprocess.run(["git", "ls-remote", "origin"], cwd=self.root, capture_output=True)
        if probe.returncode and b"NtCreateDirectoryObject" in probe.stderr:
            self.skipTest("Windows sandbox blocks the Git MSYS local transport")
        self.assertEqual(probe.returncode, 0, probe.stderr)
        self.bh("plan", PACK, bad=True)
        sha = self.git("rev-parse", "HEAD")
        self.bh("publish", "--branch", "lab", "--commit", sha, "--expected", "new")
        self.bh("publish", "--branch", "lab", "--commit", sha, "--expected", "new", bad=True)
        self.bh("plan", PACK)
        self.assertEqual(self.data["plan"]["base"], sha)

    @unittest.skipUnless(shutil.which("pwsh"), "PowerShell 7 absent")
    def test_powershell(self):
        import os
        from unittest.mock import patch
        self.installed()
        self.commit()
        with patch.dict(os.environ, {"BH_PYTHON": sys.executable}):
            self.assertIn("Lab", self.call("pwsh", "-NoProfile", "-File", TOOLS / "Invoke-BH.ps1", "preflight"))
            self.call("pwsh", "-NoProfile", "-File", TOOLS / "Invoke-BH.ps1", "begin", bad=True)


if __name__ == "__main__":
    unittest.main()

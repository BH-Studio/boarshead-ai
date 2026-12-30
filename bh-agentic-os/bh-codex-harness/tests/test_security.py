"""Offline policy, routing and redacted result tests. No host accounts or credentials."""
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
EXAMPLE = DIST / "examples/security"
TOOLS = DIST / "project-template/Tools/BH"
sys.path.insert(0, str(TOOLS))
import common
import security


class LocalPolicy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve() / "Lab With Spaces"
        self.policy = self.root / security.POLICY
        self.policy.parent.mkdir(parents=True)
        self.out = self.root / ".bh/runtime/runs/lab/SecurityPolicy"
        self.out.mkdir(parents=True)
        self.result = self.out / "result"
        for module in [security, common]:
            ctx = patch.object(module, "ROOT", self.root)
            ctx.start()
            self.addCleanup(ctx.stop)
        self.m = common.read(EXAMPLE / "package.json")
        (self.root / ".bh/project.json").write_text(json.dumps(self.m), encoding="utf8")
        for name in ("authority.py", "requirements.txt", "Dockerfile", "policy.json"):
            shutil.copyfile(EXAMPLE / name, self.policy.parent / name)
        scripts = self.root / "Tools/BH"
        scripts.mkdir(parents=True)
        for name in ("common.py", "security.py"):
            shutil.copyfile(TOOLS / name, scripts / name)
        self.files = {p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()}
        self.binding = {"name": security.NAME, "exe": str(Path(sys.executable).resolve()),
                        "args": ["-B", security.SCRIPT], "inputs": [
                            {"path": s, "sha256": common.sha(self.root / s)}
                            for s in (security.SCRIPT, security.POLICY)]}
        self.target = self.policy.with_name("requirements.txt")

    def enforce(self, m=None, files=None):
        return security.enforce(m or self.m, {security.NAME: self.binding},
                                self.files if files is None else files)

    def run_check(self, code, findings=None, script=security.SCRIPT):
        self.result.unlink(missing_ok=True)
        p = subprocess.run([sys.executable, "-B", script], cwd=self.root, timeout=10,
                           capture_output=True, env=dict(os.environ, BH_RESULT=str(self.result),
                                                         BH_RUN=str(self.out)))
        self.assertEqual((p.returncode, p.stdout, p.stderr), (code, b"", b""))
        self.assertEqual(list(self.out.iterdir()), [self.result] if findings is not None else [])
        if findings is not None:
            self.assertEqual(common.read(self.result), {"observations": list(findings)})

    def test_opt_in_only(self):
        self.policy.unlink()
        lab = common.read(DIST / "examples/lab/package.json")
        self.assertFalse(security.report(lab)["active"])
        security.check_paths(lab, ["Game/Account.py"])
        self.assertFalse(security.enforce(lab, lambda: self.fail("unexpected binding read")))
        with self.assertRaises(common.Stop):
            self.enforce()
        self.run_check(2)

    def test_plan_does_not_read_targets_or_launch(self):
        self.target.unlink()
        plan = security.report(self.m)
        self.assertTrue(plan["ready"])
        self.assertEqual(plan["required"], ["Authority", "SecurityPolicy"])
        self.assertEqual(set(plan["risks"]), set(security.HINTS))
        self.assertNotIn("Fixture producer", str(plan))
        self.assertNotIn("ledger", str(plan))
        self.assertFalse(self.result.exists())
        self.run_check(2)

    def test_sensitive_work_requires_routes_even_when_not_listed_in_always(self):
        data = common.read(self.policy)
        data["always"] = []
        data["routes"]["authorization"] = []
        self.policy.write_text(json.dumps(data), encoding="utf8")
        self.assertTrue(security.report(self.m)["ready"])
        self.m["units"][0]["paths"] = ["Game/Server/AccountReward.cpp"]
        plan = security.report(self.m)
        self.assertEqual(set(plan["risks"]), set(security.HINTS))
        self.assertFalse(plan["ready"])
        with self.assertRaisesRegex(common.Stop, "coverage"):
            self.enforce()
        self.m["units"][0]["paths"] = ["Game/Other.cpp"]
        self.m["placements"][1]["module"]["layer"] = "online"
        self.assertFalse(security.report(self.m)["ready"])

    def test_gate_contract(self):
        self.assertTrue(self.enforce())
        for field, value in [("id", "Renamed"), ("runner", "Other"), ("after", []),
                             ("expect", ["other"]), ("kind", "output"), ("minimum", 2)]:
            with self.subTest(field=field), self.assertRaises(common.Stop):
                m = copy.deepcopy(self.m)
                m["checks"][-1][field] = value
                self.enforce(m)
        self.m["protected"] = []
        with self.assertRaises(common.Stop):
            self.enforce()

    def test_paths_and_approved_assertions(self):
        security.check_paths(self.m, ["Game/Policy/marker.txt"])
        for path in ("Game/Policy/requirements.txt", "Game/Policy/package.json", "Game/Policy/service.py"):
            with self.subTest(path=path), self.assertRaises(common.Stop):
                security.check_paths(self.m, [path])
        self.m["checks"][-2]["expect"] = ["some-test"]
        with self.assertRaises(common.Stop):
            self.enforce()

    def test_tracking_and_runner_pins(self):
        for name in (security.POLICY, security.SCRIPT, "Tools/Tests/Security/requirements.txt"):
            with self.subTest(name=name), self.assertRaisesRegex(common.Stop, "untracked"):
                self.enforce(files=self.files - {name})
        for key, val in [("exe", "other"), ("args", ["extra"]), ("inputs", [])]:
            with patch.dict(self.binding, {key: val}), self.assertRaises(common.Stop):
                self.enforce()
        self.policy.write_bytes(self.policy.read_bytes() + b" ")
        with self.assertRaisesRegex(common.Stop, "pin"):
            self.enforce()

    def test_bad_policy_fields_block_without_echo(self):
        for field, value in [("approval", "private-sentinel"), ("threat_model", {}),
                             ("synthetic", False), ("project", "other"), ("routes", {}),
                             ("always", ["unknown"]), ("version", "security/2")]:
            p = common.read(EXAMPLE / "policy.json")
            p[field] = value
            self.policy.write_text(json.dumps(p), encoding="utf8")
            with self.subTest(field=field), self.assertRaisesRegex(common.Stop, "^security policy missing, unsafe, unapproved or malformed$"):
                self.enforce()
        self.run_check(2)

    def test_scope_and_duplicate_fields(self):
        for path in ("../outside", ".bh/project.json", "Secrets/keys", "Tools/Tests/Security/policy.json",
                     "Tools/Tests/Security/AUTHORITY.py", "Game/unclassified.py"):
            p = common.read(EXAMPLE / "policy.json")
            p["files"]["text"] = [path]
            self.policy.write_text(json.dumps(p), encoding="utf8")
            with self.subTest(path=path), self.assertRaises(common.Stop):
                security.report(self.m)
        self.policy.write_text('{"project":"a","project":"b"}', encoding="utf8")
        with self.assertRaises(common.Stop):
            security.report(self.m)

    def test_input_bounds(self):
        for data in (b"", b"\xff", b"\0", b"a" * 8193, b"x\n" * 20001, b" " * 1048577):
            self.target.write_bytes(data)
            self.run_check(2)

    def test_linked_inputs_block(self):
        self.target.unlink()
        try:
            self.target.symlink_to(self.policy)
        except OSError:
            self.skipTest("symlink creation unavailable")
        self.run_check(2)

    def test_hard_linked_inputs_block(self):
        self.target.unlink()
        os.link(self.policy, self.target)
        self.run_check(2)

    def test_dependency_failure_then_verified_fix(self):
        self.target.write_text("ExampleLib>=1.0\n", encoding="utf8")
        self.run_check(1, ["DEP-PIN"])
        shutil.copyfile(EXAMPLE / self.target.name, self.target)
        self.run_check(0, [security.PASS])

    def test_redacted_rule_ids(self):
        self.target.with_name("authority.py").write_text(
            'password = "private-sentinel"\nassert False\n', encoding="utf8")
        self.target.with_name("Dockerfile").write_text("FROM unpinned\nUSER 0\n", encoding="utf8")
        self.run_check(1, ["IMAGE-PIN", "IMAGE-USER", "PY-ASSERT", "SECRET-LITERAL"])
        self.assertNotIn("private-sentinel", self.result.read_text())
        self.assertEqual(security.inspect("python", "if:"), {"PY-SYNTAX"})
        self.assertIn("IMAGE-FORMAT", security.inspect("dockerfile", "FROM image\nUSER 1\nUSER 0"))
        self.assertIn("SECRET-LITERAL", security.inspect("text", "-----BEGIN PRIVATE KEY-----"))

    def test_toy_ledger_separate_check_and_negative_control(self):
        target = self.policy.with_name("authority.py")
        self.run_check(0, ["cross-account-denied", "durable-once"], target)
        original = target.read_text()
        for old, new in [('actor != requested', 'False'), ("10) ", "11) ")]:
            mutated = original.replace(old, new)
            self.assertNotEqual(original, mutated)
            target.write_text(mutated, encoding="utf8")
            self.run_check(1, [], target)


if __name__ == "__main__":
    unittest.main()

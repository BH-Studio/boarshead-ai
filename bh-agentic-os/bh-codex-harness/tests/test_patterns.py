"""Routing and contract regression for the on-demand gameplay guidance."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import runners
import testplan
from rules import cpp_scope
sys.path.pop(0)


class Patterns(unittest.TestCase):
    def setUp(self):
        self.package = lab.read(lab.LAB / "package.json")

    def test_cpp_scope_follows_only_explicit_paths(self):
        for suffix in ("cpp", "cxx", "CC", "hpp", "H", "inl", "ixx", "cppm"):
            self.assertTrue(cpp_scope([dict(paths=["Src/Actor." + suffix])]))
        self.assertFalse(cpp_scope([dict(paths=["Assets/file.cpp.txt", "Docs/header.hpp/notes.md"])]))

    def test_hints_are_advisory_and_scoped(self):
        before = testplan.build(self.package)
        self.assertNotIn("CPP.md", str(before["focus"]))
        self.assertNotIn("GAMEPLAY.md", str(before["focus"]))
        self.package["units"][0]["paths"] = ["Modules/Actions/Fire.cpp"]
        self.package["criteria"][0]["expected"] = "Consumes a shot at tick 10."
        after = testplan.build(self.package)
        self.assertIn("CPP.md", str(after["focus"]))
        self.assertIn("GAMEPLAY.md", str(after["focus"]))
        for field in ("defaults", "units", "final_checks", "authority"):
            self.assertEqual(before[field], after[field])

    def test_writer_only_sees_own_route_and_reviewer_sees_all(self):
        unit, other = self.package["units"]
        unit["paths"] = ["Modules/Actions/Fire.cpp"]
        prompts = []

        def collect(item, args, folder, seconds, prompt):
            prompts.append(prompt)
            if "read-only" in args:
                verdict = dict(verdict="PASS", findings=[], criteria=["Neutral", "Specific", "Inspect"],
                               evidence=["Specification checked", "Quality checked"])
            else:
                verdict = dict(outcome="IMPLEMENTED", summary="Fixture", limitations=[])
            lab.write(folder / "response.json", verdict)
            return 0

        with tempfile.TemporaryDirectory() as work, patch.object(runners, "bindings",
                return_value={"codex": dict(args=[])}), patch.object(runners, "safe", side_effect=lambda p: p), \
                patch.object(runners, "launch", side_effect=collect):
            for i, (role, scope) in enumerate([("worker", unit), ("worker", other),
                                               ("worker", unit["id"]), ("verdict", {})]):
                runners.agent(role, self.package, scope, {}, 10, folder=Path(work) / str(i))
        self.assertEqual(["bh-game-programming-patterns" in p for p in prompts], [True, False, True, True])
        self.assertTrue(all("No Git writes" in p for p in prompts))

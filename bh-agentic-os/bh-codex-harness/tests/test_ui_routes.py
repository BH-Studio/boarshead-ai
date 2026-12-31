"""Routing and contract regression for the on-demand UI guidance."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import runners
sys.path.insert(0, str(lab.DIST))
import validate_windows
from examples.ui import run as pilot
sys.path.pop(0)
import testplan
from rules import interface_scope
sys.path.pop(0)


class InterfaceHints(unittest.TestCase):
    def setUp(self):
        self.package = lab.read(lab.LAB / "package.json")

    def test_windows_report_must_involve_all_clean_audits(self):
        audits = {case: {step: {"violations": [], "incomplete": []}
                  for step in ("start", "menu", "preferences")}
                  for case in ("clean", "portrait", "wide", "repeat")}
        data = dict(status="PASS", cases=pilot.EXPECTED, captures_rechecked=True, model_calls=0,
                    captures=90, browser_sha256="browser", packages=pilot.PACKAGES,
                    client_sha256=pilot.fixture_hash(), driver_sha256=pilot.sha(Path(pilot.driver.__file__)),
                    axe_checked=True, axe_sha256=pilot.AXE_SHA256, traces=dict.fromkeys(pilot.EXPECTED),
                    audits=audits)
        self.assertTrue(validate_windows.ui_valid(data, "browser"))
        for field, wrong in (("captures", 89), ("axe_checked", False), ("axe_sha256", "0"*64),
                             ("driver_sha256", "changed"), ("cases", {}), ("model_calls", 1)):
            self.assertFalse(validate_windows.ui_valid(dict(data, **{field: wrong}), "browser"))
        del audits["portrait"]["menu"]
        self.assertFalse(validate_windows.ui_valid(data, "browser"))

    def test_scope_uses_segments_not_free_text(self):
        for path in ("Flight/HUDRoot.js", "Art/ui/", "src/PauseMenu.ts", "Client/Layout.css", "Samples/Hud.ts"):
            self.assertEqual(interface_scope([dict(paths=[path])]), (True, False))
        self.assertEqual(interface_scope([dict(paths=["Input/Actions.cpp"])]), (False, True))
        self.assertEqual(interface_scope([dict(paths=["Guide/Fluid.cpp"], text="HUD UI input")]), (False, False))

    def test_ui_advisory_does_not_change_authority(self):
        before = testplan.build(self.package)
        self.assertNotIn("UI.md", str(before["focus"]))
        self.package["units"][0]["paths"] = ["Host/FlightHUD.ts"]
        after = testplan.build(self.package)
        self.assertIn("UI.md", str(after["focus"]))
        for field in ("defaults", "units", "final_checks", "authority"):
            self.assertEqual(before[field], after[field])

    def test_knowledge_stays_in_existing_contract(self):
        root = lab.DIST / "chatgpt-project"
        names = sorted((root / "Knowledge").glob("K*"))
        self.assertEqual(len(names), 14)
        self.assertIn("Design/Interface", names[11].read_text(encoding="utf8"))
        self.assertLessEqual(len((root / "INSTRUCTIONS.md").read_text(encoding="utf8")), 8000)

    def test_writer_only_sees_own_route_and_reviewer_sees_all(self):
        unit, other = self.package["units"]
        unit["paths"] = ["Host/HUD/Flight.js"]
        other["paths"] = ["Host/Input/Device.js"]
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
        self.assertEqual(["bh-game-ui" in p for p in prompts], [True, False, True, False])
        self.assertEqual(["bh-ui-verify" in p for p in prompts], [False, False, False, True])
        self.assertEqual(["bh-input-systems" in p for p in prompts], [False, True, False, True])
        self.assertTrue(all("No Git writes" in p for p in prompts))

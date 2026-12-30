"""Test scenario, evidence and release gates without installing browser packages."""
from copy import deepcopy
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

DIST = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("bh_combat", DIST / "examples/combat/run.py")
combat = module_from_spec(spec)
spec.loader.exec_module(combat)
sys.path[:0] = [str(DIST), str(DIST / "project-template/Tools/BH")]
import testplan
import validate_windows as validation
from common import read, sha
del sys.path[:2]


class Combat(unittest.TestCase):
    def test_hidden_projectile_survives_and_hud_reads_committed_result(self):
        steps = combat.checkpoints()
        combat.driver.validate(steps)
        self.assertEqual([s["state"]["tick"] for s in steps], [0, 2, 3, 3, 4, 4, 4, 5, 0])
        self.assertEqual([s["pixels"]["bar"] for s in steps], [100, 100, 100, 100, 90, 0, 90, 90, 100])
        self.assertEqual(steps[2]["state"], steps[3]["state"])
        self.assertTrue(steps[3]["state"]["active"])
        self.assertTrue(steps[2]["pixels"]["tracer"])
        self.assertFalse(steps[3]["pixels"]["tracer"])
        self.assertEqual([s["state"]["hits"] for s in steps], [0, 0, 0, 0, 1, 1, 1, 1, 0])
        for group in ("state", "camera", "pixels"):
            self.assertEqual(steps[0][group], steps[-1][group])

    def test_camera_motion_is_independent_of_world_motion(self):
        start, move = combat.checkpoints()[:2]
        self.assertEqual(move["state"]["x"] - start["state"]["x"], 32)
        self.assertEqual(move["camera"]["x"] - start["camera"]["x"], 16)
        self.assertEqual(move["pixels"]["ship"] - start["pixels"]["ship"], 16)
        self.assertEqual(move["pixels"]["target"] - start["pixels"]["target"], -16)
        self.assertTrue(all(s.endswith(".pixels") for s in combat.EXPECTED["frozen"]))

    def test_release_rejects_incomplete_or_incorrect_results(self):
        summary = dict(status="PASS", cases=combat.EXPECTED, captures_rechecked=True, captures=63,
                       model_calls=0, browser_sha256="b"*64, packages=combat.PACKAGES,
                       client_sha256=sha(combat.CLIENT), driver_sha256=sha(Path(combat.driver.__file__)),
                       traces={k: {} for k in combat.EXPECTED})
        self.assertTrue(validation.combat_valid(summary, "b"*64))
        for change in (dict(captures=62), dict(traces={}), dict(browser_sha256="c"*64),
                       dict(captures_rechecked=False), dict(driver_sha256="d"*64),
                       dict(model_calls=1), dict(cases=dict(combat.EXPECTED, frozen=[])),
                       dict(cases=dict(combat.EXPECTED, stale=["restart.state"]))):
            with self.subTest(change=change):
                self.assertFalse(validation.combat_valid(dict(summary, **change), "b"*64))

    def test_recheck_rejects_extra_deleted_or_replaced_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for s in combat.checkpoints():
                (root / ("frame-" + s["id"] + ".png")).write_bytes(b"x")
            trace = root / "trace.json"
            trace.write_bytes(b"{}")
            original = sha(trace)
            with patch.object(combat.driver, "evaluate", return_value="checked"):
                self.assertEqual(combat.recheck(root, {}, original), "checked")
                trace.write_bytes(b"[]")
                with self.assertRaisesRegex(ValueError, "changed combat trace"):
                    combat.recheck(root, {}, original)
                extra = root / "unexpected"
                extra.touch()
                with self.assertRaisesRegex(ValueError, "membership"):
                    combat.recheck(root, {}, original)
                extra.unlink()
                (root / "frame-move.png").unlink()
                with self.assertRaisesRegex(ValueError, "membership"):
                    combat.recheck(root, {}, original)

    def test_web_plan_guidance_does_not_change_checks_or_authority(self):
        m = read(DIST / "examples/lab/package.json")
        original = testplan.build(m)
        web = deepcopy(m)
        web["targets"] = ["web"]
        revised = testplan.build(web)
        self.assertNotIn("BROWSER.md", str(original["focus"]))
        self.assertIn("BROWSER.md", str(revised["focus"]))
        for name in ("authority", "units", "final_checks", "defaults"):
            self.assertEqual(original[name], revised[name])

    def test_pattern_coverage_and_five_solid_checks(self):
        folder = DIST / "project-template/.agents/skills/bh-game-programming-patterns"
        docs = "\n".join(p.read_text(encoding="utf8") for p in folder.rglob("*.md"))
        for label in ("Factory", "Type Object", "Flyweight", "Strategy", "Adapter", "Decorator",
                      "Double Buffer", "Model View Presenter", "Single responsibility", "Open-closed",
                      "Liskov substitution", "Interface segregation", "Dependency inversion"):
            with self.subTest(label=label):
                self.assertIn(label, docs)


if __name__ == "__main__":
    unittest.main()

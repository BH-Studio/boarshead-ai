"""Offline fixture and evidence checks. Browser execution is an explicit pilot."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = spec_from_file_location("bh_ui_pilot", ROOT / "examples/ui/run.py")
pilot = module_from_spec(spec)
spec.loader.exec_module(pilot)


class FlightDeck(unittest.TestCase):
    def test_hull_is_separate_from_simulation_value(self):
        plan = {step["id"]: step for step in pilot.checkpoints()}
        self.assertEqual(plan["impact"]["checks"]["text"], ["text", "status", "Hull", "90%"])
        self.assertEqual(plan["impact"]["checks"]["value"], ["state", "hull", 90])
        self.assertEqual(pilot.EXPECTED["stale"], ["impact.text"])
        self.assertEqual(plan["preferences"]["checks"]["shots"], plan["impact"]["checks"]["shots"])
        self.assertEqual(plan["reload"]["actions"][0], ["reload"])
        self.assertEqual(plan["resume"]["checks"]["focus"], ["focus", "button", "Fire", True])

    def test_controls_and_viewports(self):
        needs = pilot.driver.validate(pilot.checkpoints())
        self.assertTrue({"press", "click", "hover", "pad", "state", "inside", "separate", "reload"} <= needs)
        self.assertEqual(pilot.viewport("clean"), pilot.viewport("repeat"))
        self.assertLess(pilot.viewport("portrait")["width"], pilot.viewport("portrait")["height"])
        wide = pilot.viewport("wide")
        self.assertGreater(wide["width"], 2 * wide["height"])
        self.assertEqual({name for name, errors in pilot.EXPECTED.items() if not errors},
                         {"clean", "repeat", "portrait", "wide"})
        labels = {step["id"] + "." + check for step in pilot.checkpoints() for check in step["checks"]}
        self.assertEqual(len(labels), 28)
        failures = [label for case in pilot.EXPECTED.values() for label in case]
        self.assertTrue(set(failures) <= labels)
        self.assertEqual(len(failures), 8)

    def test_scanner_pinned_and_only_adds_checks(self):
        self.assertEqual(pilot.AXE_SHA256, pilot.driver.AXE_SHA256)
        full = pilot.checkpoints(axe=True)
        self.assertIn("axe", pilot.driver.validate(full))
        audited = [row["id"] for row in full if row["checks"].pop("axe", None) == ["axe", 0]]
        self.assertEqual(audited, ["start", "menu", "preferences"])
        self.assertEqual(full, pilot.checkpoints())

    def test_fixture_digest_covers_css_and_javascript(self):
        original = pilot.fixture_hash()
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for name in pilot.FILES:
                (folder / name).write_bytes((pilot.HERE / name).read_bytes())
            with patch.object(pilot, "HERE", folder):
                self.assertEqual(original, pilot.fixture_hash())
                for name in ("index.html", "flight.css", "flight.js"):
                    file = folder / name
                    data = file.read_bytes()
                    file.write_bytes(data + b" ")
                    self.assertNotEqual(original, pilot.fixture_hash())
                    file.write_bytes(data)

    def test_recheck_rejects_membership_and_trace_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            request = {"axe_sha256": None}
            for step in pilot.checkpoints():
                (root / ("frame-" + step["id"] + ".png")).write_bytes(b"placeholder")
            trace = root / "trace.json"
            trace.write_bytes(b"{}")
            pin = pilot.sha(trace)
            with patch.object(pilot.driver, "evaluate", side_effect=AssertionError("unexpected scan")):
                trace.write_bytes(b"[]")
                with self.assertRaisesRegex(ValueError, "changed UI trace"):
                    pilot.recheck(root, request, pin)
                trace.write_bytes(b"{}")
                extra = root / "extra"
                extra.touch()
                with self.assertRaisesRegex(ValueError, "membership"):
                    pilot.recheck(root, request, pin)
                extra.unlink()
                (root / "frame-impact.png").unlink()
                with self.assertRaisesRegex(ValueError, "membership"):
                    pilot.recheck(root, request, pin)

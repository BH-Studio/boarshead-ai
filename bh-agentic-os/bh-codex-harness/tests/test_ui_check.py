"""Offline tests of the installed UI adapter. The separate UI pilot uses actual Chromium."""
from copy import deepcopy
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import zlib

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import common
import evidence
import targets
import ui_check as ui
sys.path.pop(0)

STEPS = [
    dict(id="hud", actions=[], checks=dict(hull=["text", "status", "Hull", "Hull 90%"])),
    dict(id="menu", actions=[["press", "Escape"]], checks=dict(
        focus=["focus", "button", "Resume", True], shots=["state", "shots", 0])),
]
REQUEST = dict(session="a" * 32, build="b" * 64)
LABELS = ["hud.hull", "menu.focus", "menu.shots"]


def png(color):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 10, 10, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress((b"\0" + bytes([color]) * 10) * 10)) + chunk(b"IEND", b""))


class Page:
    viewport_size = dict(width=10, height=10)
    url = "about:blank"

    def __init__(self):
        self.keyboard = Mock()
        self.reload = Mock()
        self.screenshot = Mock(side_effect=[png(1), png(2)])
        self.elements = {}
        for name, x in (("Hull", 0), ("Resume", 5)):
            node = self.elements[name] = Mock()
            node.count.return_value = 1
            node.is_visible.return_value = node.evaluate.return_value = True
            node.inner_text.return_value = "Hull 90%"
            node.bounding_box.return_value = dict(x=x, y=1, width=5, height=4)

    def get_by_role(self, role, *, name, exact):
        if not exact:
            raise AssertionError("inexact UI locator")
        return self.elements[name]

    def drive(self, steps=STEPS, request=REQUEST, **kwargs):
        kwargs.setdefault("read", lambda: {"shots": 0})
        return ui.drive(self, steps, request, **kwargs)


def encode(data):
    return json.dumps(data).encode()


class UserInterface(unittest.TestCase):
    def test_named_labels_and_stale_text(self):
        page = Page()
        result = ui.evaluate(STEPS, REQUEST, *page.drive())
        self.assertEqual(result.passed, LABELS)
        page.keyboard.press.assert_called_once_with("Escape")
        page = Page()
        page.elements["Hull"].inner_text.return_value = "Hull 100%"
        result = ui.evaluate(STEPS, REQUEST, *page.drive())
        self.assertEqual(result.failed, ["hud.hull"])
        self.assertEqual(result.metrics["values"]["hud.hull"], "Hull 100%")

    def test_preflight_rejects_unsafe_or_unbounded_plans_before_actions(self):
        bad = [dict(id="hud"), dict(id="../menu"), dict(id="X"), dict(actions=None),
               dict(extra=0), dict(actions=[["press", "Tab"]] * 33), dict(checks={}),
               dict(checks={"check": ["visible", "button", "Resume", 1]}),
               dict(checks={"check": ["text", "button", "", "Resume"]}),
               dict(checks={"check": ["state", "hull", 1.5]}),
               dict(checks={"check": ["axe", 1]}),
               dict(checks={"check": ["style", "button", "Resume", True]}),
               dict(checks={"check": ["separate", "button", "A", "button", "A", True]})]
        for action in (["eval", "noop"], ["press", "Control+W"], ["reload", "url"], ["click", "css", "#abc"],
                       ["pad", "script"], ["fill", "button", "A", "text"], ["drag", "button", "A"], []):
            bad.append(dict(actions=[action]))
        for change in bad:
            page = Page()
            steps = deepcopy(STEPS)
            steps[0]["actions"] = [["press", "Tab"]]
            steps[1].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                page.drive(steps)
            page.keyboard.press.assert_not_called()
            page.screenshot.assert_not_called()
        for steps in ([], STEPS * 17, None):
            with self.assertRaises(ValueError):
                ui.validate(steps)

    def test_router_uses_only_bound_controls(self):
        page, pad = Page(), Mock()
        steps = deepcopy(STEPS)
        steps[1]["actions"] = [
            ["pad", "down"], ["press", "Shift+Tab"], ["hover", "button", "Resume"],
            ["click", "button", "Resume"], ["tap", "button", "Resume"],
            ["fill", "textbox", "Hull", "test"], ["select", "combobox", "Hull", "opt"],
            ["drag", "button", "Resume", "status", "Hull"], ["reload"]]
        page.drive(steps, pad=pad)
        pad.assert_called_once_with("down")
        page.keyboard.press.assert_called_once_with("Shift+Tab")
        for action in ("hover", "click", "tap", "drag_to"):
            getattr(page.elements["Resume"], action).assert_called_once()
        page.elements["Hull"].fill.assert_called_once_with("test", timeout=ui.TIMEOUT)
        page.elements["Hull"].select_option.assert_called_once_with(value="opt", timeout=ui.TIMEOUT)
        page.reload.assert_called_once()

    def test_redirect_or_failed_interaction_invalidates_trace(self):
        page = Page()
        page.reload.side_effect = lambda **kw: setattr(page, "url", "different")
        with self.assertRaises(ValueError):
            page.drive([dict(STEPS[0], actions=[["reload"]])])
        page.elements["Resume"].click.side_effect = RuntimeError("blocked")
        with self.assertRaisesRegex(RuntimeError, "blocked"):
            page.drive([dict(STEPS[0], actions=[["click", "button", "Resume"]])])
        page.screenshot.assert_not_called()

    def test_missing_adapters_checked_before_first_input(self):
        for action, check in ((["pad", "back"], ["axe", 0]), (["pad", "up"], ["text", "status", "Hull", "Hull"]),
                              (["press", "Tab"], ["state", "shots", 1]), (["press", "Tab"], ["axe", 0])):
            page = Page()
            with self.assertRaises(ValueError):
                page.drive([dict(id="a", actions=[action], checks={"check": check})], read=None)
            page.keyboard.press.assert_not_called()

    def test_geometry_bounds_and_overlaps_are_independent(self):
        checks = dict(bounds=["inside", "button", "Resume", True],
                      clear=["separate", "button", "Resume", "status", "Hull", True])
        steps = [dict(STEPS[0], checks=checks)]
        for x, failed in ((5, []), (4, ["hud.clear"]), (6, ["hud.bounds"])):
            page = Page()
            page.elements["Resume"].bounding_box.return_value["x"] = x
            self.assertEqual(ui.evaluate(steps, REQUEST, *page.drive(steps)).failed, failed)

    def test_absent_hidden_and_ambiguous_controls(self):
        checks = dict(gone=["visible", "button", "Resume", False],
                      disabled=["enabled", "button", "Resume", False])
        steps = [dict(STEPS[0], checks=checks)]
        for count, visible in ((0, False), (1, False), (2, True)):
            page = Page()
            button = page.elements["Resume"]
            button.count.return_value = count
            button.is_visible.return_value = visible
            outcome = ui.evaluate(steps, REQUEST, *page.drive(steps))
            self.assertIn("hud.disabled", outcome.failed)
            self.assertEqual("hud.gone" in outcome.failed, count > 1)

    def test_field_states_and_strict_boolean_types(self):
        steps = [dict(STEPS[0], checks=dict(active=["checked", "checkbox", "Resume", True],
                                           health=["value", "slider", "Hull", "90"],
                                           shots=["state", "shots", 0]))]
        page = Page()
        page.elements["Resume"].is_checked.return_value = False
        page.elements["Hull"].input_value.return_value = "90"
        result = ui.evaluate(steps, REQUEST, *page.drive(steps, read=lambda: {"shots": False}))
        self.assertEqual(result.failed, ["hud.active", "hud.shots"])
        self.assertEqual(result.passed, ["hud.health"])

    def test_capture_rejects_state_drift_and_missing_state(self):
        for read in (Mock(side_effect=[{"shots": 0}, {"shots": 1}]), lambda: {}, lambda: {"shots": []}):
            with self.assertRaises(ValueError):
                Page().drive(read=read)

    def test_replay_rejects_wrong_identity_shapes_and_duplicate_keys(self):
        raw, images = Page().drive()
        with self.assertRaises(ValueError):
            ui.evaluate(STEPS, dict(REQUEST, session="x"), raw, images)
        steps = deepcopy(STEPS)
        steps[1]["actions"] = [["press", "Enter"]]
        with self.assertRaises(ValueError):
            ui.evaluate(steps, REQUEST, raw, images)
        for mutate in (lambda d: d.update(version=True), lambda d: d["frames"].reverse(),
                       lambda d: d["frames"][0]["values"].clear(), lambda d: d["frames"][1].update(status="ok"),
                       lambda d: d["frames"][1]["values"].update(shots=None), lambda d: d.update(axe_sha256="x"),
                       lambda d: d["viewport"].update(width=1), lambda d: d.update(extra=1)):
            data = json.loads(raw)
            mutate(data)
            with self.assertRaises(ValueError):
                ui.evaluate(STEPS, REQUEST, encode(data), images)
        with self.assertRaises(ValueError):
            ui.evaluate(STEPS, REQUEST, b'{"version":1,' + raw[1:], images)

    def test_capture_set_signature_and_hash(self):
        raw, images = Page().drive()
        for changed in ({}, dict(images, extra=png(1)), dict(images, **{"frame-hud.png": png(2)})):
            with self.assertRaises(ValueError):
                ui.evaluate(STEPS, REQUEST, raw, changed)
        data = json.loads(raw)
        data["frames"][0]["sha256"] = common.digest(b"invalid")
        images["frame-hud.png"] = b"invalid"
        with self.assertRaises(ValueError):
            ui.evaluate(STEPS, REQUEST, encode(data), images)

    def test_axe_pin_and_rule_outcomes(self):
        steps = [dict(STEPS[0], checks=dict(audit=["axe", 0]))]
        page = Page()
        # A matching caller-supplied digest alone must never authorize a different script.
        with self.assertRaises(ValueError):
            page.drive(steps, axe=b"wrong", axe_sha256=common.digest(b"wrong"))
        page.screenshot.assert_not_called()
        page.add_script_tag = Mock()
        page.evaluate = Mock(return_value=dict(violations=["button-name"], incomplete=["color-contrast"]))
        with patch.object(ui, "digest", side_effect=lambda v: ui.AXE_SHA256 if v == b"stub" else common.digest(v)):
            raw, images = page.drive(steps, axe=b"stub", axe_sha256=ui.AXE_SHA256)
        result = ui.evaluate(steps, REQUEST, raw, images)
        self.assertEqual(result.failed, ["hud.audit"])
        self.assertEqual(result.metrics["audits"]["hud"]["incomplete"], ["color-contrast"])
        with self.assertRaises(ValueError):
            ui.evaluate(steps, REQUEST, encode(dict(json.loads(raw), axe_sha256="f" * 64)), images)
        data = json.loads(raw)
        data["frames"][0]["audit"] = None
        with self.assertRaises(ValueError):
            ui.evaluate(steps, REQUEST, encode(data), images)


class UIEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.build = root / "client.inventory"
        self.build.write_bytes(b"test")
        run = root / ".bh/runtime"
        subject = dict(run="a" * 32, candidate="b" * 64, plan="c" * 64)
        folder = self.folder = run / "runs" / subject["run"] / "WebUI"
        folder.mkdir(parents=True)
        for name in ("stdout", "stderr"):
            (folder / name).touch()
        self.spec = dict(target="browser", build=self.build.name, build_sha256=common.sha(self.build),
                         files=["report.dat", "measurement.json", "frame-hud.png", "frame-menu.png"])
        self.env = evidence.context(self.spec, subject, "WebUI")
        self.env.update(BH_RUN=str(folder), BH_RESULT=str(folder / "result"))
        self.enterContext(patch.object(common, "ROOT", root))
        self.enterContext(patch.object(evidence, "ROOT", root))
        self.enterContext(patch.object(evidence, "RUN", run))
        self.enterContext(patch.dict(os.environ, self.env))
        self.request = targets.challenge(self.build, "web-ui", ["roles", "png"])
        self.raw, self.images = Page().drive(request=self.request)
        self.receipt = dict(self.request, cleaned=True, report_sha256=common.digest(self.raw))

    def publish(self):
        return ui.publish(STEPS, self.request, self.receipt, self.build, self.raw, self.images)

    def test_publish_then_detect_changed_capture(self):
        self.assertEqual(self.publish(), 0)
        self.assertEqual(common.read(self.folder / "result")["observations"], LABELS)
        evidence.collect(self.folder, {"kind": "observations"}, self.spec, self.env)
        (self.folder / "frame-menu.png").write_bytes(png(1))
        with self.assertRaises(ValueError):
            evidence.collect(self.folder, {"kind": "observations"}, self.spec, self.env)

    def test_failed_observation_retains_proof(self):
        self.raw, self.images = Page().drive(request=self.request, read=lambda: {"shots": 1})
        self.receipt["report_sha256"] = common.digest(self.raw)
        self.assertEqual(self.publish(), 1)
        evidence.collect(self.folder, {"kind": "observations"}, self.spec, self.env)
        self.assertEqual(common.read(self.folder / "measurement.json")["failed"], ["menu.shots"])

    def test_no_publication_without_correct_build_report_and_cleanup(self):
        for change in (dict(cleaned=1), dict(cleaned=False), dict(report_sha256="a" * 64)):
            with self.assertRaises(ValueError):
                ui.publish(STEPS, self.request, dict(self.receipt, **change), self.build, self.raw, self.images)
        self.build.write_bytes(b"different")
        with self.assertRaises(ValueError):
            self.publish()
        self.assertEqual({f.name for f in self.folder.iterdir()}, {"stdout", "stderr"})


if __name__ == "__main__":
    unittest.main()

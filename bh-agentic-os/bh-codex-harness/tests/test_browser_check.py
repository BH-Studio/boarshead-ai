"""Offline contract tests for the installed keyboard, capture and publication helpers."""
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import browser_check as browser
import common
import evidence
import targets
sys.path.pop(0)


STEPS = [
    dict(id="move", actions=[["down", "w"], ["step", 1]], input=dict(held=True, shots=0),
         state=dict(tick=1, x=1), camera=dict(offset=0), pixels=dict(marker=11)),
    dict(id="fire", actions=[["up", "w"], ["press", "Space"], ["step", 2]],
         input=dict(held=False, shots=1), state=dict(tick=3, x=1),
         camera=dict(offset=1), pixels=dict(marker=12)),
]
REQUEST = dict(session="a" * 32, build="b" * 64)
LABELS = ["move.input", "move.state", "move.camera", "move.pixels",
          "fire.input", "fire.state", "fire.camera", "fire.pixels"]

# Only the transport is under test. The fake camera encodes a marker after the PNG signature.
PNG = b"\x89PNG\r\n\x1a\n"


def pixels(raw):
    return dict(marker=raw[-1])


class Page:
    """Small deterministic keyboard adapter independent of the expected checkpoint data."""
    def __init__(self):
        self.keyboard = self
        self.held = set()
        self.events = []
        self.shots = self.tick = self.x = 0

    def down(self, key):
        self.events.append(("down", key))
        self.held.add(key)

    def up(self, key):
        self.events.append(("up", key))
        self.held.remove(key)

    def press(self, key):
        self.events.append(("press", key))
        self.shots += int(key == "Space")

    def advance(self, ticks):
        self.events.append(("step", ticks))
        self.tick += ticks
        if "w" in self.held:
            self.x += ticks

    def read(self):
        return dict(input=dict(held="w" in self.held, shots=self.shots),
                    state=dict(tick=self.tick, x=self.x), camera=dict(offset=self.tick // 2))

    def screenshot(self, *, type):
        self.events.append(("capture", type))
        return PNG + bytes([10 + self.x + self.shots])

    def drive(self, steps=STEPS, request=REQUEST):
        return browser.drive(self, steps, request, advance=self.advance, read=self.read)


class BrowserCheck(unittest.TestCase):
    def test_keyboard_order_and_checkpoint_results(self):
        page = Page()
        raw, images = page.drive()
        self.assertEqual(page.events, [("down", "w"), ("step", 1), ("capture", "png"),
                                       ("up", "w"), ("press", "Space"), ("step", 2), ("capture", "png")])
        self.assertFalse(page.held)
        self.assertEqual((raw, images), Page().drive())
        outcome = browser.evaluate(STEPS, REQUEST, raw, images, pixels)
        self.assertEqual(outcome.passed, LABELS)
        self.assertEqual(outcome.metrics["pixels"], {"move": {"marker": 11}, "fire": {"marker": 12}})

    def test_reused_read_buffer_preserves_earlier_samples(self):
        page = Page()
        buffer = page.read()
        decoded = {}

        def read():
            for name, values in page.read().items():
                buffer[name].update(values)
            return buffer

        def measure(data):
            decoded.update(pixels(data))
            return decoded

        raw, images = browser.drive(page, STEPS, REQUEST, advance=page.advance, read=read)
        outcome = browser.evaluate(STEPS, REQUEST, raw, images, measure)
        self.assertEqual(outcome.passed, LABELS)
        self.assertEqual(outcome.metrics["pixels"]["move"]["marker"], 11)

    def test_invalid_final_step_cannot_issue_any_input(self):
        invalid = [dict(id="move"), dict(id="../x"), dict(extra=1), dict(input={}),
                   dict(state=dict(x=2**53)), dict(camera=dict(x=1.25)), dict(pixels=dict(value=None))]
        for action in (["up", "s"], ["down", "w"], ["press", "w"], ["press", "Exit"],
                       ["evaluate", "x"], ["step", True], ["step", 0], ["step", 257], ["down"]):
            invalid.append(dict(actions=[action, ["up", "w"]]))
        invalid.extend([dict(actions=[]), dict(actions=[["up", "w"]] + [["step", 256]] * 16)])
        for change in invalid:
            steps = deepcopy(STEPS)
            steps[-1].update(change)
            page = Page()
            with self.subTest(change=change), self.assertRaises(ValueError):
                page.drive(steps)
            self.assertEqual(page.events, [])

    def test_capture_exception_releases_held_keys_in_reverse_order(self):
        steps = deepcopy(STEPS)
        steps[0]["actions"].append(["down", "a"])
        steps[1]["actions"].insert(0, ["up", "a"])
        page = Page()
        page.screenshot = Mock(side_effect=RuntimeError("lost context"))
        with self.assertRaisesRegex(RuntimeError, "lost context"):
            page.drive(steps)
        self.assertEqual(page.events[-2:], [("up", "a"), ("up", "w")])
        self.assertFalse(page.held)

    def test_capture_rejects_tick_plan_and_request_drift(self):
        for change in ("state", "plan", "request"):
            steps = deepcopy(STEPS)
            request = dict(REQUEST)
            page = Page()

            def screenshot(**kwargs):
                if change == "state":
                    page.tick += 1
                elif change == "request":
                    request["session"] = "d" * 32
                else:
                    steps[0]["pixels"]["marker"] = 99
                return PNG + b"x"

            page.screenshot = screenshot
            with self.subTest(change=change), self.assertRaises(ValueError):
                page.drive(steps, request)
            self.assertFalse(page.held)

    def test_independent_observations_include_bool_vs_integer(self):
        raw, images = Page().drive()
        for group, key, value in [("input", "held", 1), ("state", "tick", True),
                                  ("camera", "offset", 1), ("pixels", "marker", 99)]:
            with self.subTest(group=group):
                report = json.loads(raw)
                if group != "pixels":
                    report["frames"][0]["sample"][group][key] = value

                def measure(data):
                    return {key: value} if group == "pixels" and data == images["frame-move.png"] else pixels(data)

                result = browser.evaluate(STEPS, REQUEST, json.dumps(report).encode(), images, measure)
                self.assertEqual(result.failed, ["move." + group])
                self.assertEqual(result.passed, [label for label in LABELS if label not in result.failed])

    def test_report_structure_and_measurements_are_strict(self):
        raw, images = Page().drive()
        for mutate in (lambda r: r.update(version=True), lambda r: r["frames"].pop(),
                       lambda r: r["frames"].reverse(), lambda r: r["frames"][1].update(extra=1),
                       lambda r: r["frames"][0]["sample"].pop("camera"),
                       lambda r: r["frames"][0]["sample"]["state"].pop("tick"),
                       lambda r: r["frames"][0]["sample"]["input"].update(shots=[])):
            data = json.loads(raw)
            mutate(data)
            with self.assertRaises(ValueError):
                browser.evaluate(STEPS, REQUEST, json.dumps(data).encode(), images, pixels)
        for data in (b'{"version":1,' + raw[1:], b" " * (browser.MAX_REPORT + 1), b""):
            with self.assertRaises(ValueError):
                browser.evaluate(STEPS, REQUEST, data, images, pixels)
        with self.assertRaises(ValueError):
            browser.evaluate(STEPS, REQUEST, raw, images, lambda _: {"other": 1})

    def test_capture_membership_digest_and_signature(self):
        raw, images = Page().drive()
        name = "frame-move.png"
        for changed in ({}, dict(images, extra=PNG), {**images, name: images["frame-fire.png"]}):
            with self.assertRaises(ValueError):
                browser.evaluate(STEPS, REQUEST, raw, changed, pixels)
        report = json.loads(raw)
        report["frames"][0]["sha256"] = common.digest(b"bad")
        with self.assertRaises(ValueError):
            browser.evaluate(STEPS, REQUEST, json.dumps(report).encode(), {**images, name: b"bad"}, pixels)

    def test_session_build_and_scenario_pins(self):
        raw, images = Page().drive()
        changed = deepcopy(STEPS)
        changed[0]["actions"][1][1] = 2
        for steps, request in [(changed, REQUEST), (STEPS, dict(REQUEST, session="c" * 32)),
                               (STEPS, dict(REQUEST, build="d" * 64))]:
            with self.assertRaises(ValueError):
                browser.evaluate(steps, request, raw, images, pixels)


class Publication(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name).resolve()
        self.build = root / "game.html"
        self.build.write_bytes(b"fixture")
        run = root / ".bh/runtime"
        subject = dict(run="a" * 32, candidate="b" * 64, plan="c" * 64)
        folder = self.folder = run / "runs" / subject["run"] / "Flight"
        folder.mkdir(parents=True)
        for name in ("stdout", "stderr"):
            (folder / name).touch()
        self.spec = dict(target="browser", build=self.build.name, build_sha256=common.sha(self.build),
                         files=["report.dat", "measurement.json", "frame-move.png", "frame-fire.png"])
        self.env = evidence.context(self.spec, subject, "Flight")
        self.env.update(BH_RUN=str(folder), BH_RESULT=str(folder / "result"))
        self.enterContext(patch.object(common, "ROOT", root))
        self.enterContext(patch.object(evidence, "ROOT", root))
        self.enterContext(patch.object(evidence, "RUN", run))
        self.enterContext(patch.dict(os.environ, self.env))
        self.request = targets.challenge(self.build, "fixture", ["keyboard", "png"])
        self.raw, self.images = Page().drive(request=self.request)
        self.receipt = dict(self.request, cleaned=True, report_sha256=common.digest(self.raw))

    def publish(self, measure=pixels, **changes):
        return browser.publish(STEPS, self.request, dict(self.receipt, **changes),
                               self.build, self.raw, self.images, measure)

    def collect(self):
        return evidence.collect(self.folder, {"kind": "observations"}, self.spec, self.env)

    def test_publish_and_recheck_report_and_captures(self):
        self.assertEqual(self.publish(), 0)
        self.assertEqual(common.read(self.folder / "result")["observations"], LABELS)
        self.assertEqual((self.folder / "report.dat").read_bytes(), self.raw)
        self.collect()
        for name in self.spec["files"]:
            path = self.folder / name
            original = path.read_bytes()
            path.write_bytes(original + b"x")
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.collect()
            path.write_bytes(original)

    def test_failed_pixel_measurement_retains_proof(self):
        self.assertEqual(self.publish(lambda _: {"marker": 11}), 1)
        self.collect()
        summary = common.read(self.folder / "measurement.json")
        self.assertEqual(summary["failed"], ["fire.pixels"])
        self.assertEqual(common.read(self.folder / "result")["observations"], LABELS[:-1])

    def test_unconfirmed_cleanup_wrong_trace_or_build_cannot_publish(self):
        for change in (dict(cleaned=False), dict(cleaned=1), dict(session="d"*32), dict(report_sha256="e"*64)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.publish(**change)
            self.assertEqual({p.name for p in self.folder.iterdir()}, {"stdout", "stderr"})
        self.build.write_bytes(b"other")
        with self.assertRaises(ValueError):
            self.publish()
        self.assertFalse((self.folder / "result").exists())


if __name__ == "__main__":
    unittest.main()

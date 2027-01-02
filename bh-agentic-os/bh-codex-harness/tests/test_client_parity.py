"""Offline protocol controls. The in-memory clients do not establish hardware or build readiness."""
from copy import deepcopy
import json
import math
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import common
import evidence
import client_parity as parity
sys.path.pop(0)

BUILDS = {"native": "a" * 64, "web": "b" * 64}
LIMITS = dict(position_m=0.05, velocity_mps=0.01, angle_deg=0.1)
OPTIONS = dict(actions=["brake", "menu"], fields=["braking", "owner"], limits=LIMITS)
CASE = dict(id="drift", inputs=[
    [0, "keyboard", 1, [1, 0.5, 0, 1, -1, 0.25], [], [], []],
    [1, "keyboard", 1, [0, 0, 0, 0, 0, 0], ["brake"], ["brake"], []],
    [2, "pad", 2, [0, 0, 0, 0, 0, 0], [], ["menu"], ["brake", "menu"]]],
    expected=[
        [0, [0, 0, 0], [0, 0, 0], [0, 0, 0, 1], [False, "keyboard"]],
        [1, [1, 0.5, 0], [60, 30, 0], [0, 0, 0, 1], [False, "keyboard"]],
        [2, [1, 0.5, 0], [0, 0, 0], [0, 0, 0, 1], [True, "keyboard"]],
        [3, [1, 0.5, 0], [0, 0, 0], [0, 0, 0, 1], [False, "pad"]]])
PLAN = dict(version=2, fields=OPTIONS["fields"], seed=42, cases=[CASE])


def encode(data):
    return json.dumps(data).encode()


def adapter(request, fault=None):
    # Independently step a three-axis translation toy. It has no angular integration.
    samples = request.pop("inputs")
    position = [0, 0, 0]
    states = [[0, position, [0, 0, 0], [0, 0, 0, 1], [False, "keyboard"]]]
    frames = []
    elapsed = 0
    for i, sample in enumerate(samples):
        axes = sample[3][:3]
        position = [p + d for p, d in zip(position, axes)]
        states.append([i + 1, position, [d * 60 for d in axes], [0, 0, 0, 1],
                       ["brake" in sample[4], sample[1]]])
        elapsed += request["fps"]
        while elapsed >= request["hz"]:
            elapsed -= request["hz"]
            frames.append(i if elapsed else i + 1)
    trace = dict(request, consumed=samples, states=states, presented=frames, cleanup=True)
    if fault:
        fault(trace)
    return encode(trace)


def result(fault=None):
    return parity.replay(encode(PLAN), **OPTIONS, builds=BUILDS, play=lambda req: adapter(req, fault))[0]


class ClientParity(unittest.TestCase):
    def test_separate_challenges_and_render_samples(self):
        captures = []

        def play(req):
            captures.append(deepcopy(req))
            return adapter(req)

        summary, traces = parity.replay(encode(PLAN), **OPTIONS, builds=BUILDS, play=play)
        self.assertEqual(summary.passed, ["drift"])
        self.assertEqual([t["presented"] for t in traces],
                         [[2], [1, 2, 3], [0, 0, 1, 1, 2, 2, 2]] * 2)
        self.assertEqual(len({c["session"] for c in captures}), 6)
        self.assertEqual({(c["target"], c["fps"]) for c in captures},
                         {(target, rate) for target in BUILDS for rate in (30, 60, 144)})
        for c in captures:
            self.assertEqual(c["inputs"], CASE["inputs"])
            self.assertEqual(c["build"], BUILDS[c["target"]])
            self.assertTrue({"expected", "limits", "fields"}.isdisjoint(c))

    def test_reject_invalid_data_before_launch(self):
        for edit in (lambda c: c.update(inputs=[]), lambda c: c.update(id="../host"),
                     lambda c: c.update(options=[]), lambda c: c["inputs"][2].__setitem__(2, 1),
                     lambda c: c["inputs"][0].__setitem__(0, False),
                     lambda c: c["inputs"][0][3].pop(),
                     lambda c: c["inputs"][0][3].__setitem__(1, 1.01),
                     lambda c: c["inputs"][0][3].__setitem__(0, False),
                     lambda c: c["inputs"][0][3].__setitem__(0, float("inf")),
                     lambda c: c["inputs"][0][4].append("fire"),
                     lambda c: c["inputs"][1][5].append("brake"),
                     lambda c: c["inputs"][2][6].reverse(), lambda c: c["expected"].pop(),
                     lambda c: c["expected"][0].__setitem__(0, 2),
                     lambda c: c["expected"][1][3].__setitem__(0, 0.5)):
            bad = deepcopy(CASE)
            bad["id"] = "second"
            edit(bad)
            play = Mock()
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                parity.replay(encode(dict(PLAN, cases=[CASE, bad])), **OPTIONS, builds=BUILDS, play=play)
            play.assert_not_called()

    def test_reject_invalid_limits_build_or_plan(self):
        args = dict(raw=encode(PLAN), builds=BUILDS, **OPTIONS)
        for change in (dict(limits=dict(LIMITS, angle_deg=-1)), dict(limits=dict(LIMITS, angle_deg=True)),
                       dict(limits=dict(LIMITS, velocity_mps=float("nan"))),
                       dict(limits=dict(LIMITS, position_m=2**53)),
                       dict(builds={"native": BUILDS["native"]}), dict(builds=dict(BUILDS, web="a"*64)),
                       dict(builds=dict(BUILDS, web="x"*64)), dict(raw=b'{"seed":42,' + args["raw"][1:]),
                       dict(raw=encode(dict(PLAN, version=1))), dict(raw=encode(dict(PLAN, seed=True))),
                       dict(raw=encode(dict(PLAN, cases=[CASE, CASE]))),
                       dict(raw=encode(dict(PLAN, fields=["mode"]))), dict(raw=b"x" * 1048577)):
            with self.assertRaises(ValueError):
                parity.replay(**(args | change), play=self.fail)

    def test_stale_or_incomplete_measurement_is_error(self):
        for fault in (lambda r: r.update(cleanup=False), lambda r: r.update(build="e"*64),
                      lambda r: r.update(hz=60.0), lambda r: r.update(session="fake"),
                      lambda r: r.update(scenario_sha256="0"*64), lambda r: r.update(features=[]),
                      lambda r: r.update(target="other"), lambda r: r.update(passed=True),
                      lambda r: r["presented"].pop(), lambda r: r["consumed"].pop(),
                      lambda r: r["states"].pop(), lambda r: r["states"][1][4].pop(),
                      lambda r: r["states"][1][1].__setitem__(1, float("nan")),
                      lambda r: r["states"][1][2].__setitem__(0, 2**53),
                      lambda r: r["consumed"][1].__setitem__(2, True)):
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                result(fault)
        with patch.object(parity.secrets, "token_hex", return_value="0"*32), self.assertRaises(ValueError):
            result()

    def test_first_divergent_tick_and_repeated_wrong_answer(self):
        for fault, tick, field in (
                (lambda r: r["states"][0][1].__setitem__(0, 1), None, "position_m"),
                (lambda r: r["consumed"][0][3].__setitem__(4, 0), 0, "consumed"),
                (lambda r: r["consumed"][1][4].clear(), 1, "consumed"),
                (lambda r: r["consumed"][2][5].clear(), 2, "consumed"),
                (lambda r: r["consumed"][2][6].pop(), 2, "consumed"),
                (lambda r: r["consumed"][2].__setitem__(2, 1), 2, "consumed"),
                (lambda r: r["states"][1][4].__setitem__(0, 0), 0, "status.braking"),
                (lambda r: r["states"][2].__setitem__(0, 1), 1, "tick"),
                (lambda r: r["states"][2][2].__setitem__(1, 0.011), 1, "velocity_mps")):
            with self.subTest(field=field):
                summary = result(fault)
                self.assertEqual(summary.failed, ["drift"])
                diff = summary.metrics["drift"]["first_difference"]
                self.assertEqual((diff["tick"], diff["field"]), (tick, field))

    def test_pairwise_failure_when_both_individually_close(self):
        def fault(t):
            t["states"][1][1][2] = 0.03 if t["target"] == "native" else -0.03

        diff = result(fault).metrics["drift"]["first_difference"]
        self.assertEqual((diff["reference"], diff["source"], diff["field"]),
                         ("native-30", "web-30", "position_m"))
        self.assertAlmostEqual(diff["error"], 0.06)

    def test_virtual_timing_checks_and_earliest_error(self):
        def fault(t):
            if t["fps"] == 144 and t["target"] == "web":
                t["presented"][2] = 0
            else:
                t["states"][-1][1][2] = 1

        diff = result(fault).metrics["drift"]["first_difference"]
        self.assertEqual((diff["source"], diff["field"], diff["frame"]), ("web-144", "presented", 2))

    def test_vector_magnitude_and_quaternion_short_arc(self):
        def rotate(t, degrees):
            a = math.radians(degrees) / 2
            t["states"][1][3] = [0, -math.sin(a), 0, -math.cos(a)]

        self.assertEqual(result(lambda r: rotate(r, 0)).status, "PASS")
        self.assertEqual(result(lambda r: rotate(r, 0.099)).status, "PASS")
        diff = result(lambda r: rotate(r, 0.101)).metrics["drift"]["first_difference"]
        self.assertAlmostEqual(diff["error"], 0.101)
        self.assertEqual(result(lambda r: r["states"][0].__setitem__(1, [0, 0, 0.05])).status, "PASS")
        self.assertEqual(result(lambda r: r["states"][0].__setitem__(1, [0.04, 0.04, 0])).status, "FAIL")

    def test_k13_target_and_paired_inventory(self):
        for target, paired, fault in (("native", False, False), ("web", False, False),
                                       ("native", True, False), ("native", True, True)):
            with self.subTest(target=target, paired=paired, fault=fault), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve()
                build = root / "inventory"
                payload = encode(BUILDS) if paired else b"one-client"
                build.write_bytes(payload)
                run = root / ".bh/runtime"
                folder = run / "runs" / ("a" * 32) / "Analog"
                folder.mkdir(parents=True)
                for name in ("stderr", "stdout"):
                    (folder / name).touch()
                spec = dict(target=target, build="inventory", build_sha256=common.sha(build), files=["trace.json"])
                env = evidence.context(spec, dict(run="a"*32, candidate="b"*64, plan="c"*64), "Analog")
                env.update(BH_RUN=str(folder), BH_RESULT=str(folder / "result"))

                def play(req):
                    return adapter(req, (lambda t: t["states"][1][1].__setitem__(0, 9)) if fault else None)

                def verify():
                    return parity.verify(encode(PLAN), **OPTIONS, build=build, play=play, paired=paired)

                with patch.object(common, "ROOT", root), patch.object(evidence, "ROOT", root), \
                        patch.object(evidence, "RUN", run), patch.dict(os.environ, env):
                    build.write_bytes(b"wrong")
                    with self.assertRaises(ValueError):
                        verify()
                    build.write_bytes(payload)
                    self.assertEqual(verify(), int(fault))
                    obs = common.read(folder / "result")["observations"]
                    self.assertEqual(obs, ["no-passing-cases"] if fault else ["drift"])
                    evidence.collect(folder, {"kind": "observations"}, spec, env)
                    self.assertEqual(len(common.read(folder / "trace.json")["traces"]), 6 if paired else 3)
                    (folder / "trace.json").write_bytes(b"{}")
                    with self.assertRaises(ValueError):
                        evidence.collect(folder, {"kind": "observations"}, spec, env)


if __name__ == "__main__":
    unittest.main()

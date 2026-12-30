"""Offline tests for the installed replay API, the boundary fixture and evidence."""
from copy import deepcopy
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

DIST = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gameplay_lab", DIST / "examples/gameplay/run.py")
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import common
import evidence
import gameplay
sys.path.pop(0)

RAW = (lab.HERE / "cooldown.json").read_bytes()
FIXTURE = dict(actions=lab.parity.ACTIONS, fields=lab.FIELDS, build="c" * 64, target="native")


def encode(obj):
    return json.dumps(obj).encode()


def reference(request):
    """Independent action-to-state model used only in these contract tests."""
    actions = request.pop("inputs")
    masks = [lab.parity.ACTIONS.get(name, 0) for name in actions]
    states = lab.parity.expected(dict(masks=masks, seed=request["seed"]))
    return dict(request, states=states, consumed=actions, cleanup=True)


def evaluate(edit=None):
    def play(request):
        row = reference(request)
        if edit:
            edit(row)
        return encode(row)
    return gameplay.replay(RAW, **FIXTURE, play=play)


class Gameplay(unittest.TestCase):
    def test_contract_and_isolated_trials(self):
        requests = []

        def play(request):
            requests.append(deepcopy(request))
            return encode(reference(request))

        result, traces = gameplay.replay(RAW, **FIXTURE, play=play)
        self.assertEqual(result.passed, lab.CASES)
        self.assertEqual([len(r["inputs"]) for r in requests], [10, 11, 12])
        self.assertEqual([r["states"][-1][2] for r in traces], [2, 1, 1])
        self.assertEqual(len({r["session"] for r in requests}), 3)
        self.assertTrue(all("expected" not in r and "counts" not in r for r in requests))
        self.assertEqual([result.metrics[k]["counts"] for k in lab.CASES], [[1, 1], [2], [2]])

    def test_independent_game_vocabulary(self):
        data = dict(version=1, seed=0, fields=["tick", "items"],
                    cases=[dict(id="store", ticks=1, inputs=[[0, "collect"]],
                                expected=[[0, 0], [1, 1]], counts=[["collect", "items", 1, 1]])])

        def play(req):
            req.pop("inputs")
            return encode(dict(req, states=[[0, 0], [1, 1]], consumed=["collect"], cleanup=True))

        options = dict(FIXTURE, actions=["collect"], fields=["tick", "items"], target="wasm")
        result, _ = gameplay.replay(encode(data), **options, play=play)
        self.assertEqual(result.passed, ["store"])

    def test_invalid_data_cannot_start_even_first_trial(self):
        mutations = [dict(inputs=[]), dict(inputs=[[0, "run"]]), dict(inputs=[[0, True]]),
                     dict(inputs=[[0, "fire"], [0, "right"]]), dict(inputs=[[12, "right"]]),
                     dict(inputs=[[False, "fire"]]), dict(ticks=1.0), dict(ticks=4097),
                     dict(id="boundary"), dict(id="../x"), dict(command="execute"), dict(expected=[]),
                     dict(counts=[]), dict(counts=[["right", "position", 1, 0]]),
                     dict(counts=[["right", "position", 1, 2]]), dict(counts=[["fire", "x", 0, 1]])]
        for change in mutations:
            plan = json.loads(RAW)
            plan["cases"][-1].update(change)
            start = Mock()
            with self.subTest(change=change), self.assertRaises(ValueError):
                gameplay.replay(encode(plan), **FIXTURE, play=start)
            start.assert_not_called()

    def test_document_and_layout(self):
        plan = json.loads(RAW)
        for raw in (b'{"version":1,' + RAW[1:], b" " * (gameplay.MAX_BYTES + 1),
                    encode(dict(plan, seed=True)), encode(dict(plan, version=2)),
                    encode(dict(plan, fields=["tick", "ammo", "position", "ready"])),
                    encode(dict(plan, cases=[])), encode(dict(plan, executable="fake"))):
            with self.assertRaises(ValueError):
                gameplay.replay(raw, **FIXTURE, play=self.fail)

    def test_host_must_prove_identity_and_cleanup(self):
        for change in (dict(session="stale"), dict(version=True), dict(features=[]), dict(seed=42),
                       dict(build="b" * 64), dict(scenario_sha256="a" * 64), dict(target="other"),
                       dict(cleanup=1), dict(cleanup=False), dict(case="replay"), dict(pass_all=True)):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evaluate(lambda r: r.update(change))
        with patch.object(gameplay.secrets, "token_hex", return_value="1"*32), self.assertRaises(ValueError):
            evaluate()

    def test_invalid_trace_is_not_a_measured_failure(self):
        for change in (lambda r: r.pop("consumed"), lambda r: r["states"].pop(),
                       lambda r: r["states"][1].append(1), lambda r: r["consumed"].append(None),
                       lambda r: r["states"][1].__setitem__(0, True),
                       lambda r: r["consumed"].__setitem__(0, "unknown")):
            with self.assertRaises(ValueError):
                evaluate(change)

    def test_shared_defect_first_divergent_input_and_state(self):
        for change, tick, field in ((lambda r: r["states"][0].__setitem__(1, 42), None, "position"),
                                    (lambda r: r["consumed"].__setitem__(0, None), 0, "consumed"),
                                    (lambda r: r["states"][4].__setitem__(0, 9), 3, "tick")):
            result, _ = evaluate(change)
            self.assertEqual(result.failed, lab.CASES)
            diff = result.metrics["before"]["first_difference"]
            self.assertEqual((diff["tick"], diff["field"]), (tick, field))

    def test_boundary_control_rejects_partial_or_different_mutation(self):
        def mutate(r):
            if r["case"] == "boundary":
                r["states"][-1] = [11, -3, 2, 10]

        ok, clean = evaluate()
        bad, late = evaluate(mutate)
        self.assertTrue(lab.control(clean, late, bad))
        self.assertEqual(bad.metrics["boundary"]["counts"], [1])
        self.assertFalse(lab.control(clean, clean, ok))
        late[1]["states"][-1][-1] = 11
        self.assertFalse(lab.control(clean, late, bad))

    def test_evidence_rechecks_build_and_trace(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            build = root / "player"
            build.write_bytes(b"fixture")
            run = root / ".bh/runtime"
            folder = run / "runs" / ("a" * 32) / "Boundary"
            folder.mkdir(parents=True)
            for name in ("stderr", "stdout"):
                (folder / name).touch()
            declaration = dict(target="native", build="player", build_sha256=common.sha(build),
                               files=["trace.json"])
            env = evidence.context(declaration, dict(run="a"*32, candidate="b"*64, plan="c"*64), "Boundary")
            env.update(BH_RUN=str(folder), BH_RESULT=str(folder / "result"))
            with patch.object(common, "ROOT", root), patch.object(evidence, "ROOT", root), \
                    patch.object(evidence, "RUN", run), patch.dict(os.environ, env):
                def verify():
                    return gameplay.verify(RAW, actions=lab.parity.ACTIONS, fields=lab.FIELDS,
                                           build=build, play=lambda req: encode(reference(req)))

                build.write_bytes(b"other")
                with self.assertRaises(ValueError):
                    verify()
                build.write_bytes(b"fixture")
                self.assertEqual(verify(), 0)
                self.assertEqual(common.read(folder / "result")["observations"], lab.CASES)
                evidence.collect(folder, {"kind": "observations"}, declaration, env)
                (folder / "trace.json").write_bytes(b"{}")
                with self.assertRaises(ValueError):
                    evidence.collect(folder, {"kind": "observations"}, declaration, env)


if __name__ == "__main__":
    unittest.main()

"""Check flight observations without installing Playwright, Three.js or Chromium."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import tempfile
import unittest

spec = spec_from_file_location("bh_flight", Path(__file__).resolve().parents[1] / "examples/flight/run.py")
flight = module_from_spec(spec)
spec.loader.exec_module(flight)


class Flight(unittest.TestCase):
    def setUp(self):
        normal = dict(q=[0, 0, 0, 1], forward=[0, 0, -1], up=[0, 1, 0], right=[1, 0, 0],
                      locked=True, focused=True, marker=[127.5, 63.5, 96])
        side = dict(normal, q=[0, 0, 2 ** -0.5, 2 ** -0.5], up=[-1, 0, 0],
                    right=[0, 1, 0], marker=[63.5, 127.5, 96])
        events = [dict(name=k, trusted=True) for k in
                  ("down-KeyW", "blur", "lock", "down-KeyQ", "up-KeyQ", "down-KeyE", "up-KeyE",
                   "down-KeyX", "unlock", "up-KeyX", "lock", "down-KeyX", "unlock", "up-KeyX")]
        self.trace = dict(held=dict(focused=True, thrust=True), away=dict(focused=False, thrust=False,
                          events=events[:2]), frames=[normal, side, normal.copy()],
                          released=dict(locked=False, events=events), errors=[])

    def failed(self):
        return [name for name, passed in flight.assertions(self.trace).items() if not passed]

    def test_roll_direction_and_basis(self):
        self.assertEqual(self.failed(), [])
        turn = self.trace["frames"][1]
        turn["q"] = [-x for x in turn["q"]]
        self.assertEqual(self.failed(), [])  # q and -q describe the same rotation.
        turn.update(up=[1, 0, 0], right=[0, -1, 0], marker=[191.5, 127.5, 96])
        turn["q"][2] *= -1
        self.assertEqual(self.failed(), flight.EXPECTED["reversed"])

    def test_missing_dimensions_and_nonfinite_values(self):
        turn = self.trace["frames"][1]
        for key, value in [("q", [0]), ("up", [float("nan"), 0, 0]),
                           ("right", [0, True, 0]), ("forward", [0, 0, 1])]:
            old = turn[key]
            turn[key] = value
            self.assertEqual(self.failed(), ["roll-state"])
            turn[key] = old

    def test_frozen_frame_cannot_hide_behind_correct_orientation(self):
        self.trace["frames"][1]["marker"] = self.trace["frames"][0]["marker"]
        self.assertEqual(self.failed(), flight.EXPECTED["frozen"])

    def test_stuck_thrust_and_real_focus_loss(self):
        self.trace["away"]["thrust"] = True
        self.assertEqual(self.failed(), flight.EXPECTED["stuck"])
        self.trace["away"].update(thrust=False, focused=True)
        self.assertEqual(self.failed(), ["frame-focus"])

    def test_lock_reacquisition_and_input_provenance(self):
        events = self.trace["released"]["events"]
        events[0]["trusted"] = False
        self.assertEqual(self.failed(), ["trusted-input"])
        events[0]["trusted"] = True
        del events[10]
        self.assertEqual(self.failed(), ["pointer-cycle"])

    def test_private_capture_membership(self):
        with tempfile.TemporaryDirectory() as temp:
            case = Path(temp) / "clean"
            case.mkdir()
            frames = []
            for label in ("start", "roll", "end"):
                path = case / (label + ".png")
                path.write_bytes(label.encode())
                frames.append(dict(label=label, sha256=flight.sha(path)))
            trace = case / "trace.json"
            flight.save(trace, dict(session="fresh", case="clean", frames=frames))
            digest = flight.sha(trace)
            flight.recheck(case, digest, "fresh")
            with self.assertRaisesRegex(ValueError, "session"):
                flight.recheck(case, digest, "other")
            (case / "roll.png").write_bytes(b"substitute")
            with self.assertRaisesRegex(ValueError, "capture changed"):
                flight.recheck(case, digest, "fresh")
            trace.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "trace changed"):
                flight.recheck(case, digest, "fresh")


if __name__ == "__main__":
    unittest.main()

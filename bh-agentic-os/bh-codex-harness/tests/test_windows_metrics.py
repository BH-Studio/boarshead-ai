"""Synthetic Windows benchmark controls. No physical performance claim."""
import json
from pathlib import Path
import sys
import unittest

DIST = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DIST / "project-template/Tools/BH"))
import windows_metrics
sys.path.pop(0)

PROFILE = dict(build="a"*64, content="b"*64, os="Windows 11", gpu="GPU fixture", driver="fixture",
               backend="direct3d12", resolution=[1920, 1080], quality="trial", route="gate", seed=41,
               rendered=20, simulated=20, connected=0, human=1, stall_us=50000)
LIMITS = dict(frame_us_p95=16667, flight_us_p95=2000, flight_us_p99=4000)


def fixture(profile=PROFILE):
    runs = []
    for i in range(3):
        frames = [[n, (n+1)*1_000_000//60, 12000, 7000, 64000, profile["rendered"], 0] for n in range(7200)]
        steps = [[n, 1800, profile["simulated"], 12, 0, 1] for n in range(7200)]
        runs.append(dict(index=i, start_us=30_000_000+i*120_000_000, profile=profile.copy(),
                         hardware_accelerated=True, frames=frames, steps=steps))
    return dict(version=1, warmup_start_us=0, runs=runs)


def check(data, profile=PROFILE, limits=LIMITS, stress=False):
    return windows_metrics.assess(json.dumps(data).encode(), profile=profile, limits=limits, stress=stress)


class WindowsMetrics(unittest.TestCase):
    def test_percentiles_and_budget_failures_are_per_run(self):
        data = fixture()
        for step in data["runs"][1]["steps"][:73]:
            step[1] = 4001
        outcome = check(data)
        self.assertEqual(outcome.failed, ["load-20-run-2"])
        stats = outcome.metrics["runs"][1]
        self.assertEqual(stats["exceeded"], ["flight_us_p99"])
        self.assertEqual((stats["flight_us_p95"], stats["flight_us_p99"]), (1800, 4001))
        self.assertEqual((stats["frame_us_p95"], stats["frame_us_p99"]), (16667, 16667))
        data["runs"][1]["steps"][0][1] = 1800
        self.assertEqual(len(check(data).passed), 3)

    def test_stalls_memory_drops_and_gpu_limits(self):
        data = fixture()
        frames = data["runs"][2]["frames"]
        frames[0][1] = 50000
        del frames[1:3]
        for i, row in enumerate(frames):
            row[0] = i
        frames[0][4] = 80000
        frames[0][6] = 2
        limits = dict(LIMITS, missed=1, stalls=0, gpu_us_p95=6999, memory_peak_kib=75000)
        runs = check(data, limits=limits).metrics["runs"]
        self.assertEqual(runs[0]["exceeded"], ["gpu_us_p95"])
        self.assertEqual(runs[2]["exceeded"], ["gpu_us_p95", "memory_peak_kib", "missed", "stalls"])

    def test_missing_measurements_or_lower_workload_cannot_pass(self):
        for edit in (lambda r: r.update(hardware_accelerated=False),
                     lambda r: r["profile"].update(seed=100), lambda r: r.update(start_us=r["start_us"]-1),
                     lambda r: r["frames"].pop(), lambda r: r["frames"][-1].__setitem__(5, 19),
                     lambda r: r["frames"][0].__setitem__(3, 0), lambda r: r["steps"].pop(),
                     lambda r: r["steps"][4].__setitem__(0, 3), lambda r: r["steps"][0].__setitem__(2, 19),
                     lambda r: r["steps"][0].__setitem__(3, 0), lambda r: r["steps"][0].__setitem__(5, True),
                     lambda r: r["steps"][0].__setitem__(4, 1)):
            data = fixture()
            edit(data["runs"][0])
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                check(data)

    def test_reject_incomplete_series_unknown_budget_and_wrong_hardware(self):
        data = fixture()
        for p in (dict(PROFILE, gpu="Microsoft WARP"), dict(PROFILE, resolution=[1280, 720]),
                  dict(PROFILE, simulated=1), dict(PROFILE, rendered=40), dict(PROFILE, backend="software")):
            with self.assertRaises(ValueError):
                check(data, p)
        for limits in (dict(frame_us_p95=16667), dict(LIMITS, average=30), dict(LIMITS, stalls=True)):
            with self.assertRaises(ValueError):
                check(data, limits=limits)
        data["runs"][1]["start_us"] -= 1
        with self.assertRaises(ValueError):
            check(data)
        data["runs"].pop()
        with self.assertRaises(ValueError):
            check(data)

    def test_load_counts_and_stress_are_separate(self):
        for load in (1, 5, 40):
            profile = dict(PROFILE, rendered=load, simulated=1)
            outcome = check(fixture(profile), profile, dict(frame_us_p95=16667), stress=load == 40)
            expected = "stress-40" if load == 40 else f"load-{load}"
            self.assertEqual(outcome.passed, [f"{expected}-run-{n}" for n in (1, 2, 3)])

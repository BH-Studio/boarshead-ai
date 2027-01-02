"""One Windows load, three measured runs. The trusted adapter owns hardware and clock validation."""
import re

from common import digest, parse, require
from evidence import FILE_LIMIT
from targets import integer, labels, measure

WINDOW = 120_000_000
WARMUP = 30_000_000
COLUMNS = ("frame_us", "cpu_us", "gpu_us", "flight_us")
PROFILE = {"build", "content", "os", "gpu", "driver", "backend", "resolution", "quality", "route",
           "seed", "rendered", "simulated", "connected", "human", "stall_us"}


def _profile(p, limits, stress):
    require(type(p) is dict and set(p) == PROFILE and type(stress) is bool, "invalid Windows profile")
    for key in ("os", "gpu", "driver", "quality", "route"):
        labels([p[key]])
    for key in ("build", "content"):
        require(type(p[key]) is str and re.fullmatch("[a-f0-9]{64}", p[key]), "bad profile digest")
    require(p["backend"] == "direct3d12" and p["os"].lower().startswith("windows")
            and not re.search(r"swiftshader|software|llvmpipe|warp|basic render|softpipe|^unknown$|^none$",
                              p["gpu"], re.I) and digest(p["resolution"]) == digest([1920, 1080]),
            "unsupported renderer or resolution")
    load = integer(p["rendered"], 1)
    require(load in ((40,) if stress else (1, 5, 20)), "wrong load or stress mode")
    for key in ("seed", "connected", "human"):
        integer(p[key])
    integer(p["stall_us"], 1)
    require(integer(p["simulated"], 1) == 20 or load != 20, "need 20 simulated ships at load 20")
    allowed = {f"{key}_p{q}" for key in COLUMNS for q in (95, 99)} | {"memory_peak_kib", "stalls", "missed"}
    required = {"frame_us_p95"}
    if p["simulated"] == 20:
        required.update({"flight_us_p95", "flight_us_p99"})
    require(type(limits) is dict and required <= set(limits) <= allowed, "invalid budget selection")
    for name, limit in limits.items():
        integer(limit, 0 if name in ("stalls", "missed") else 1)


def _run(run, index, earliest, profile):
    require(type(run) is dict and set(run) == {"index", "start_us", "profile", "hardware_accelerated",
            "frames", "steps"} and integer(run["index"]) == index and integer(run["start_us"]) >= earliest
            and digest(run["profile"]) == digest(profile) and run["hardware_accelerated"] is True,
            "missing warm-up, overlapping runs, changed profile or missing hardware")
    cols = {key: [] for key in COLUMNS}
    end = peak = stalls = missed = 0
    frames = run["frames"]
    require(type(frames) is list and 1 <= len(frames) <= 100000, "invalid frame count")
    for i, row in enumerate(frames):
        require(type(row) is list and len(row) == 7 and integer(row[0]) == i
                and end < WINDOW and integer(row[1], 1) > end and integer(row[5]) == profile["rendered"],
                "missing, reordered or wrong-load frame")
        interval = row[1] - end
        cols["frame_us"].append(interval)
        cols["cpu_us"].append(integer(row[2], 1))
        cols["gpu_us"].append(integer(row[3], 1))
        peak = max(peak, integer(row[4], 1))
        stalls += int(interval >= profile["stall_us"])
        missed += integer(row[6])
        end = row[1]
    require(end >= WINDOW, "short measurement window")
    steps = run["steps"]
    require(type(steps) is list and len(steps) == 60 * WINDOW // 1_000_000, "incomplete 60 Hz workload")
    for i, row in enumerate(steps):
        require(type(row) is list and len(row) == 6 and integer(row[0]) == i
                and integer(row[2]) == profile["simulated"] and integer(row[4]) == profile["connected"]
                and integer(row[5]) == profile["human"], "missing step or changed workload")
        integer(row[3], 1 if profile["simulated"] == 20 else 0)
        cols["flight_us"].append(integer(row[1], 1))
    metrics = dict(frames=len(frames), steps=len(steps), elapsed_us=end, memory_peak_kib=peak,
                   stalls=stalls, missed=missed)
    for name, values in cols.items():
        values.sort()
        for q in (95, 99):
            metrics[f"{name}_p{q}"] = values[(len(values) * q + 99) // 100 - 1]
    return metrics


def assess(raw, *, profile, limits, stress=False):
    """Return K13 observations from an independently pinned profile and microsecond budgets."""
    _profile(profile, limits, stress)
    require(type(raw) is bytes and 0 < len(raw) <= FILE_LIMIT, "invalid benchmark size")
    report = parse(raw.decode("utf-8-sig"))
    require(type(report) is dict and set(report) == {"version", "warmup_start_us", "runs"}
            and integer(report["version"]) == 1 and type(report["runs"]) is list
            and len(report["runs"]) == 3, "expected three runs")
    earliest = integer(report["warmup_start_us"]) + WARMUP
    checks, rows = {}, []
    prefix = "stress" if stress else "load"
    for i, run in enumerate(report["runs"]):
        stats = _run(run, i, earliest, profile)
        stats["exceeded"] = sorted(k for k, limit in limits.items() if stats[k] > limit)
        checks[f"{prefix}-{profile['rendered']}-run-{i+1}"] = not stats["exceeded"]
        rows.append(stats)
        earliest = run["start_us"] + stats["elapsed_us"]
    return measure(checks, dict(profile=profile, limits=limits, runs=rows))

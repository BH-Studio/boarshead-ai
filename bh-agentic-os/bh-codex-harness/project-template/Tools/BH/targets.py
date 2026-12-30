"""Opt-in helpers for trusted test adapters. No engine, service or model imports."""
from dataclasses import dataclass, field
import json
import math
import os
from pathlib import Path
import re
import uuid
import xml.etree.ElementTree as ET

from common import digest, parse, require, safe, sha
from evidence import FILE_LIMIT, write_manifest


def labels(names):
    require(isinstance(names, list) and 1 <= len(names) <= 4096
            and all(isinstance(n, str) and 0 < len(n) <= 512 and n.strip() == n
                    and n.isprintable() for n in names)
            and len(set(names)) == len(names), "invalid or duplicate labels")
    return names


def integer(n, low=0):
    require(type(n) is int and low <= n < 2**53, "invalid integer")
    return n


@dataclass
class Outcome:
    passed: list
    failed: list
    metrics: dict = field(default_factory=dict)

    def __post_init__(self):
        labels(self.passed + self.failed)

    @property
    def status(self):
        return "FAIL" if self.failed else "PASS"


def challenge(build, mode, capabilities):
    """Give the adapter a fresh request. Only issue this inside a declared evidence check."""
    env = os.environ
    loaded = sha(safe(Path(build).absolute()))
    require(loaded == env["BH_BUILD_SHA256"], "different build")
    return dict(version=1, session=uuid.uuid4().hex, run=env["BH_RUN_ID"], check=env["BH_CHECK_ID"],
                target=env["BH_TARGET"], build=loaded, mode=labels([mode])[0],
                capabilities=sorted(labels(capabilities)))


def publish(request, receipt, build, raw, outcome):
    """Publish after owned cleanup. The host must echo measured identity and report digest."""
    require(isinstance(raw, bytes) and 0 < len(raw) <= FILE_LIMIT, "report size")
    require(isinstance(outcome, Outcome), "expected a complete outcome")
    issued = challenge(build, request["mode"], request["capabilities"])
    issued["session"] = request["session"]
    require(re.fullmatch("[a-f0-9]{32}", request["session"]) and digest(issued) == digest(request)
            and digest(receipt) == digest(dict(request, cleaned=True, report_sha256=digest(raw))),
            "stale, incomplete or wrong report")
    folder = safe(Path(os.environ["BH_RUN"]))
    require(folder == safe(Path(os.environ["BH_RESULT"])).parent
            and Path(os.environ["BH_RESULT"]).name == "result", "wrong output")
    with (folder / "report.dat").open("xb") as f:
        f.write(raw)
    with (folder / "measurement.json").open("x", encoding="utf8") as f:
        json.dump(dict(receipt=receipt, status=outcome.status, metrics=outcome.metrics,
                       passed=outcome.passed, failed=outcome.failed), f, allow_nan=False)
    with (folder / "result").open("x", encoding="utf8") as f:
        json.dump({"observations": outcome.passed or ["no-passing-cases"]}, f)
    write_manifest(build)
    return int(bool(outcome.failed))


def engine(kind, raw, expected):
    """Convert the supported strict NUnit 3 or Unreal Automation JSON subset to observations."""
    labels(expected)
    require(isinstance(raw, bytes) and 0 < len(raw) <= FILE_LIMIT, "report size")
    text = raw.decode("utf-8-sig")
    require("\0" not in text, "invalid encoding")
    if kind == "unity":
        require("<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(), "DTD disabled")
        root = ET.fromstring(text)
        require(root.tag == "test-run", "NUnit test-run required")
        cases = list(root.iter("test-case"))
        require(len(cases) == len(expected), "case count")
        rows = []
        for case in cases:
            result = case.get("result")
            require(result in ("Passed", "Failed") and case.get("runstate", "Runnable") == "Runnable"
                    and not case.get("label") and case.find("reason") is None
                    and len(case.findall("failure")) == int(result == "Failed"), "incomplete NUnit case")
            rows.append((case.get("fullname"), result == "Passed"))
        require(len(list(root.iter("failure"))) == sum(not ok for _, ok in rows), "unattributed failure")
        for suite in [root, *root.iter("test-suite")]:
            group = list(suite.iter("test-case"))
            passed = sum(c.get("result") == "Passed" for c in group)
            failed = len(group) - passed
            require(group and suite.get("result") == ("Failed" if failed else "Passed")
                    and suite.get("runstate", "Runnable") == "Runnable" and not suite.get("label"),
                    "inconsistent NUnit suite")
            for key, n in dict(total=len(group), passed=passed, failed=failed, skipped=0,
                               inconclusive=0, errors=0).items():
                require(suite.get(key, str(n) if suite is not root or key == "errors" else None) == str(n),
                        "incorrect NUnit totals")
    else:
        require(kind == "unreal", "unsupported report")
        data = parse(text)
        cases = data["tests"]
        require(isinstance(cases, list) and len(cases) == len(expected), "case count")
        rows = []
        for case in cases:
            state = case["state"]
            require(state in ("Success", "Fail") and integer(case["warnings"]) == 0
                    and (integer(case["errors"]) > 0) == (state == "Fail"), "incomplete Unreal case")
            rows.append((case["fullTestPath"], state == "Success"))
        passed = sum(ok for _, ok in rows)
        for key, n in dict(succeeded=passed, failed=len(rows)-passed, succeededWithWarnings=0,
                           notRun=0, inProcess=0).items():
            require(integer(data[key]) == n, "incorrect Unreal totals")
    require(set(labels([name for name, _ in rows])) == set(expected), "wrong cases")
    by_name = dict(rows)
    return Outcome([n for n in expected if by_name[n]], [n for n in expected if not by_name[n]])


def measure(checks, metrics=None):
    return Outcome([k for k, ok in checks.items() if ok], [k for k, ok in checks.items() if not ok],
                   metrics or {})


def pie(data, quality):
    """Six signed axis samples in both directions, measured in simulation time."""
    axes = ("forward", "right", "up", "yaw", "pitch", "roll")
    expected = {(axis, sign) for axis in axes for sign in (-1, 1)}
    require(len(data["samples"]) == len(expected) and isinstance(quality, dict) and quality,
            "incomplete PIE scenario")
    checks = {}
    for sample in data["samples"]:
        axis, sign = sample["axis"], integer(sample["sign"], -1)
        require((axis, sign) in expected, "wrong or repeated axis")
        expected.remove((axis, sign))
        # Separate continuous segments prevent a warp or respawn from counting as movement.
        require(integer(sample["end_us"]) > integer(sample["start_us"])
                and integer(sample["epoch_before"]) == integer(sample["epoch_after"])
                and sample["warped"] is False, "discontinuous sample")
        delta = sample["delta"]
        require(type(delta) in (int, float) and math.isfinite(delta), "bad axis delta")
        checks[f"{axis}.{sign}"] = delta * sign > 0
    require(data["click_source"] == "pointer", "need a pointer click")
    checks.update(hud=data["hud_activated"] is True, quality=digest(data["active_quality"]) == digest(quality))
    return measure(checks)


def authority(trace, roster, match, command, damage):
    """One bounded combat exchange. Inputs come from the approved scenario, never the report."""
    labels([match])
    labels([command])
    ids = labels(list(roster))
    require(2 <= len(ids) <= 20 and all(v in ("simulated", "rendered", "headless") for v in roster.values())
            and integer(damage, 1) <= 100, "invalid scenario")
    require(trace["match"] == match and trace["peers"] == roster and trace["command"] == command,
            "wrong match, roster or command")
    shooter, target = ids[:2]
    initial = trace["sessions"]
    require(set(initial) == set(ids), "missing session")
    sessions = labels(list(initial.values()))
    renewed = trace["reconnected"]
    labels([*sessions, renewed])
    require(trace["closed"] is True, "unclosed peers")
    events = trace["events"]
    require(isinstance(events, list) and 1 <= len(events) <= 256, "invalid event list")
    for e in events:
        require(set(e) == {"event", "peer", "session", "command", "hp", "source"} and e["command"] == command
                and e["source"] in ("client", "server")
                and e["peer"] in ids and e["event"] in ("fire", "damage", "observe", "reconnect", "duplicate")
                and integer(e["hp"]) <= 100, "invalid event")
    after = 100 - damage

    def event(kind, peer, life, sid=None):
        return dict(event=kind, peer=peer, session=sid or initial[peer], command=command, hp=life,
                    source="server" if kind in ("damage", "duplicate") else "client")

    baseline = [event("fire", shooter, 100), event("damage", target, after),
                event("observe", target, after), event("reconnect", shooter, after, renewed),
                event("duplicate", shooter, after, renewed)]
    require(set(trace["snapshots"]) == set(ids), "incomplete convergence evidence")
    checks = {"shot-correlated": events[:3] == baseline[:3],
              "reconnect-dedup": events == baseline,
              "one-damage": [e for e in events if e["event"] == "damage"] == [baseline[1]],
              "convergence": all(integer(hp) == after for hp in trace["snapshots"].values())}
    return measure(checks, {k: list(roster.values()).count(k) for k in ("simulated", "headless", "rendered")})


def performance(report, profile, limits):
    """Nearest-rank percentiles after warm-up. Evaluate one load or impairment run."""
    require(set(profile) == {"build", "hardware", "renderer", "quality", "seed", "workload", "warmup",
                             "samples", "mode", "source"} and digest(report["profile"]) == digest(profile),
            "wrong performance profile")
    for key in ("build", "hardware", "renderer", "quality", "workload"):
        labels([profile[key]])
    require(re.fullmatch("[a-f0-9]{64}", profile["build"]), "invalid build digest")
    integer(profile["seed"])
    warmup, size = integer(profile["warmup"]), integer(profile["samples"], 1)
    mode, source = profile["mode"], profile["source"]
    require(mode in ("load", "impairment", "clean") and source in ("fixture", "cpu", "gpu"),
            "unknown profile")
    if source == "gpu":
        require(report["hardware_accelerated"] is True and not re.search(
            r"swiftshader|software|llvmpipe|warp|basic render|softpipe|^unknown$|^none$", profile["renderer"], re.I),
            "hardware rendering unproven")
    cols = ("frame_us", "tick_us", "latency_us", "memory_kib", "divergence")
    rows = report["samples"]
    require(isinstance(rows, list) and len(rows) == warmup + size <= 100000, "wrong sample count")
    for i, row in enumerate(rows):
        require(set(row) == {*cols, "index"} and integer(row["index"]) == i, "bad sample order")
        for key in cols:
            integer(row[key], int(key in ("frame_us", "tick_us", "memory_kib")))
    rows = rows[warmup:]
    values = {}
    for key in cols[:3]:
        series = sorted(r[key] for r in rows)
        for pct in (50, 95, 99):
            values[f"{key}_p{pct}"] = series[(size * pct + 99) // 100 - 1]
    values.update(memory_peak_kib=max(r["memory_kib"] for r in rows),
                  peak_divergence=max(r["divergence"] for r in rows))
    faults = report["impaired_indices"]
    require(isinstance(faults, list) and all(integer(i) < size for i in faults)
            and sorted(set(faults)) == faults and bool(faults) == (mode == "impairment"), "mixed workload")
    if faults:
        require(faults[-1] + 1 < size and "recovery_ticks" in limits, "no recovery window or limit")
        last = max([i for i, r in enumerate(rows) if r["divergence"]] + [faults[-1]])
        values["recovery_ticks"] = last + 1 - faults[-1]
    required = {"frame_us_p95", "tick_us_p95", "latency_us_p95", "memory_peak_kib", "peak_divergence"}
    require(required <= set(limits) <= set(values), "missing or unknown budget")
    checks = {name: values[name] <= integer(limit) for name, limit in limits.items()}
    checks["recovered"] = rows[-1]["divergence"] == 0
    return measure(checks, values)

"""Protocol 2. Deterministic analog replay through trusted, game-owned test adapters."""
from copy import deepcopy
from itertools import combinations
import json
import math
import os
from pathlib import Path
import re
import secrets

from common import digest, parse, require, safe, sha
from evidence import FILE_LIMIT, write_manifest
from targets import measure

RATES = (30, 60, 144)
HZ = 60
TARGETS = ("native", "web")
FEATURES = ("seeded-reset", "exact-step", "consumed-intent", "pose-xyzw", "presentation-ticks")
UNITS = ("position_m", "velocity_mps", "angle_deg")


def _load(raw):
    require(type(raw) is bytes and 0 < len(raw) <= 1024 ** 2, "invalid parity data size")
    try:
        return parse(raw.decode("utf-8-sig"))
    except RecursionError as exc:
        raise ValueError("parity data too deeply nested") from exc


def _keys(row, names):
    require(type(row) is dict and set(row) == set(names), "missing or unexpected parity field")


def _name(value):
    return type(value) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}", value)


def _names(values):
    require(type(values) in (list, tuple) and 1 <= len(values) <= 64
            and all(map(_name, values)) and len(set(values)) == len(values), "invalid parity vocabulary")


def _index(value):
    return type(value) is int and 0 <= value < 2**53


def _number(value):
    return type(value) in (int, float) and abs(value) < 2**53 and math.isfinite(value)


def _vector(value, count):
    return type(value) is list and len(value) == count and all(map(_number, value))


def _intent(rows, ticks, actions, *, plan):
    require(type(rows) is list and len(rows) == ticks, "missing or extra intent")
    for i, row in enumerate(rows):
        require(type(row) is list and len(row) == 7, "invalid intent row")
        tick, owner, epoch, axes, *buttons = row
        require(_index(tick) and _name(owner) and _index(epoch) and
                _vector(axes, 6) and all(abs(n) <= 1 for n in axes), "invalid intent")
        for names in buttons:
            require(type(names) is list and len(names) <= len(actions)
                    and all(_name(s) and s in actions for s in names)
                    and names == sorted(set(names)), "unknown, repeated or unordered action")
        if plan:
            require(tick == i and (not i or epoch > rows[i-1][2] or
                    (epoch == rows[i-1][2] and owner == rows[i-1][1])), "bad input tick or owner epoch")


def _states(rows, ticks, fields, *, plan):
    require(type(rows) is list and len(rows) == ticks + 1, "missing or extra state")
    for i, row in enumerate(rows):
        require(type(row) is list and len(row) == 5, "invalid state row")
        tick, position, velocity, rotation, status = row
        require(_index(tick) and (not plan or tick == i) and _vector(position, 3)
                and _vector(velocity, 3) and _vector(rotation, 4)
                and abs(math.hypot(*rotation) - 1) <= 1e-5, "invalid tick or pose")
        require(type(status) is list and len(status) == len(fields) and all(
            type(s) is bool or (type(s) is int and abs(s) < 2**53) or _name(s)
            for s in status), "invalid discrete state")


def _scenario(raw, actions, fields, limits):
    _names(actions)
    _names(fields)
    _keys(limits, UNITS)
    require(all(_number(n) and n >= 0 for n in limits.values()) and limits["angle_deg"] < 180,
            "invalid comparison limits")
    plan = _load(raw)
    _keys(plan, ("version", "seed", "fields", "cases"))
    require(_index(plan["version"]) and plan["version"] == 2 and _index(plan["seed"])
            and plan["seed"] < 2**32 and plan["fields"] == list(fields), "wrong protocol, seed or layout")
    require(type(plan["cases"]) is list and 1 <= len(plan["cases"]) <= 32, "invalid case count")
    seen = {"no-passing-cases"}
    total = 0
    for case in plan["cases"]:
        _keys(case, ("id", "inputs", "expected"))
        name = case["id"]
        require(_name(name) and name not in seen and type(case["inputs"]) is list, "bad case")
        seen.add(name)
        ticks = len(case["inputs"])
        total += ticks
        require(ticks >= 2 and total <= 4096, "invalid parity duration")
        _intent(case["inputs"], ticks, actions, plan=True)
        _states(case["expected"], ticks, fields, plan=True)
    return plan


def _angle(a, b):
    # Shortest physical rotation. q and -q denote the same orientation.
    x = [n / math.hypot(*a) for n in a]
    y = [n / math.hypot(*b) for n in b]
    small, large = sorted((math.dist(x, y), math.dist(x, [-n for n in y])))
    return math.degrees(4 * math.atan2(small, large))


def _difference(tick, field, left, right, expected, actual, **metrics):
    return dict(tick=tick, field=field, reference=left, source=right,
                expected=expected, actual=actual, **metrics)


def _compare(case, traces, fields, limits):
    # Compare every pair too. Two traces on opposite sides of a reference
    # can each fall within tolerance yet disagree by twice the allowed error.
    series = {"reference": case["expected"]}
    series.update({f"{t['target']}-{t['fps']}": t["states"] for t in traces})
    frames = {name: 0 for name in series}
    for step in range(len(case["expected"])):
        tick = step - 1 if step else None
        for trace in traces:
            label = f"{trace['target']}-{trace['fps']}"
            if step:
                requested, observed = case["inputs"][tick], trace["consumed"][tick]
                if requested != observed:
                    return _difference(tick, "consumed", "request", label, requested, observed)
            # At virtual time j/fps the latest committed step is floor(j*HZ/fps).
            while frames[label] < len(trace["presented"]):
                frame = frames[label]
                expected = (frame + 1) * HZ // trace["fps"]
                actual = trace["presented"][frame]
                if min(expected, actual) > step:
                    break
                if actual != expected:
                    return _difference(tick, "presented", "clock", label, expected, actual, frame=frame)
                frames[label] += 1
        for (left, a), (right, b) in combinations(series.items(), 2):
            x, y = a[step], b[step]
            if x[0] != y[0]:
                return _difference(tick, "tick", left, right, x[0], y[0])
            for i, unit in enumerate(UNITS, 1):
                error = (_angle if i == 3 else math.dist)(x[i], y[i])
                if error > limits[unit]:
                    return _difference(tick, unit, left, right, x[i], y[i], error=error, limit=limits[unit])
            for field, first, second in zip(fields, x[4], y[4]):
                if type(first) is not type(second) or first != second:
                    return _difference(tick, "status." + field, left, right, first, second)
    return None


def _run(raw, actions, fields, limits, builds, play):
    plan = _scenario(raw, actions, fields, limits)
    require(all(type(s) is str and re.fullmatch("[0-9a-f]{64}", s) for s in builds.values())
            and len(set(builds.values())) == len(builds), "invalid or repeated build digest")
    passed, details, traces, sessions = {}, {}, [], set()
    fingerprint = digest(raw)
    size = 0
    for case in plan["cases"]:
        name, inputs = case["id"], case["inputs"]
        group = []
        for target, build in builds.items():
            for fps in RATES:
                identity = dict(version=2, case=name, seed=plan["seed"], scenario_sha256=fingerprint,
                                target=target, build=build, features=list(FEATURES), hz=HZ, fps=fps,
                                session=secrets.token_hex(16))
                require(identity["session"] not in sessions, "reused session")
                sessions.add(identity["session"])
                report = play(deepcopy(dict(identity, inputs=inputs)))
                trace = _load(report)
                size += len(report)
                require(size <= 12 * 1024**2, "parity traces too large")
                _keys(trace, (*identity, "cleanup", "consumed", "states", "presented"))
                require(digest({k: trace[k] for k in identity}) == digest(identity) and trace["cleanup"] is True,
                        "wrong build, stale session, incompatible adapter or failed cleanup")
                _intent(trace["consumed"], len(inputs), actions, plan=False)
                _states(trace["states"], len(inputs), fields, plan=False)
                schedule = trace["presented"]
                require(type(schedule) is list and len(schedule) == len(inputs) * fps // HZ and
                        all(map(_index, schedule)), "incomplete presentation trace")
                group.append(trace)
        difference = _compare(case, group, fields, limits)
        passed[name] = difference is None
        details[name] = dict(first_difference=difference, ticks=len(inputs), trials=len(group))
        traces.extend(group)
    return measure(passed, details), traces


def replay(raw, *, actions, fields, limits, builds, play):
    """Compare two fresh targets against the scenario and each other, at all three cadences."""
    _keys(builds, TARGETS)
    return _run(raw, actions, fields, limits, {t: builds[t] for t in TARGETS}, play)


def verify(raw, *, actions, fields, limits, build, play, paired=False):
    """Publish an observations check with a protected per-target build or paired inventory."""
    env = os.environ
    out = safe(Path(env["BH_RUN"]))
    build = safe(Path(build).absolute())
    target = env["BH_TARGET"]
    require(target in TARGETS and Path(env["BH_RESULT"]) == out / "result"
            and sha(build) == env["BH_BUILD_SHA256"], "unexpected target, check folder or build")
    if paired:
        require(target == "native" and build.stat().st_size <= 4096, "expected native pair inventory")
        inventory = build.read_bytes()
        require(digest(inventory) == env["BH_BUILD_SHA256"], "changed build inventory")
        builds = _load(inventory)
        _keys(builds, TARGETS)
    else:
        builds = {target: env["BH_BUILD_SHA256"]}
    outcome, traces = _run(raw, actions, fields, limits, builds, play)
    data = json.dumps(dict(traces=traces, limits=limits, metrics=outcome.metrics, failed=outcome.failed),
                      separators=(",", ":"), allow_nan=False).encode()
    require(len(data) <= FILE_LIMIT, "parity evidence too large")
    with (out / "trace.json").open("xb") as stream:
        stream.write(data)
    with (out / "result").open("x", encoding="utf8") as stream:
        json.dump(dict(observations=outcome.passed or ["no-passing-cases"]), stream)
    write_manifest(build)
    return int(bool(outcome.failed))

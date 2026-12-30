"""Data-only exact replay. Only the reviewed game adapter knows how to launch a host."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import secrets

from common import digest, parse, require, safe, sha
from evidence import write_manifest
from targets import measure

FEATURES = ("seeded-reset", "exact-step", "consumed-actions", "integer-state")
MAX_BYTES = 1024 * 1024


def _document(raw):
    require(type(raw) is bytes and 0 < len(raw) <= MAX_BYTES, "empty or oversized gameplay data")
    try:
        return parse(raw.decode("utf-8-sig"))
    except RecursionError as exc:
        raise ValueError("gameplay data too deeply nested") from exc


def _keys(obj, expected):
    require(type(obj) is dict and set(obj) == set(expected), "missing or unexpected gameplay field")


def _name(value):
    require(type(value) is str and re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,63}", value),
            "invalid gameplay identifier")
    return value


def _integer(value):
    return type(value) is int and abs(value) < 2**53


def _rows(states, ticks, width):
    require(type(states) is list and len(states) == ticks + 1 and all(
        type(row) is list and len(row) == width and all(map(_integer, row)) for row in states),
        "incomplete or invalid integer state trace")


def _count(rule, fields, states, consumed):
    action, field, delta, _ = rule
    index = fields.index(field)
    return sum(label == action and states[t + 1][index] - states[t][index] == delta
               for t, label in enumerate(consumed))


def _scenario(raw, actions, fields):
    """Validate the complete suite before the first game process starts."""
    for names in (actions, fields):
        require(1 <= len(names) <= 64 and len(set(map(_name, names))) == len(names),
                "invalid adapter vocabulary")
    obj = _document(raw)
    _keys(obj, ("version", "seed", "fields", "cases"))
    require(_integer(obj["version"]) and obj["version"] == 1 and _integer(obj["seed"])
            and 0 <= obj["seed"] <= 0xffffffff and obj["fields"] == list(fields)
            and fields[0] == "tick", "unexpected version, seed or state layout")
    cases = obj["cases"]
    require(type(cases) is list and 1 <= len(cases) <= 32, "invalid case count")
    seen = set()
    for case in cases:
        _keys(case, ("id", "ticks", "inputs", "expected", "counts"))
        name, ticks = _name(case["id"]), case["ticks"]
        require(name != "no-passing-cases" and name not in seen and _integer(ticks)
                and 1 <= ticks <= 4096, "invalid case or ticks")
        seen.add(name)
        require(type(case["inputs"]) is list and 1 <= len(case["inputs"]) <= ticks,
                "empty or oversized input list")
        expanded = [None] * ticks
        last = -1
        for pair in case["inputs"]:
            require(type(pair) is list and len(pair) == 2 and _integer(pair[0])
                    and last < pair[0] < ticks and _name(pair[1]) in actions, "invalid tick or action")
            last = pair[0]
            expanded[last] = pair[1]
        case["inputs"] = expanded
        expected = case["expected"]
        _rows(expected, ticks, len(fields))
        require(all(row[0] == i for i, row in enumerate(expected)), "expected tick sequence")
        counts = case["counts"]
        require(type(counts) is list and 1 <= len(counts) <= 32, "missing or excessive transition counts")
        for rule in counts:
            require(type(rule) is list and len(rule) == 4 and _name(rule[0]) in actions
                    and _name(rule[1]) in fields[1:] and _integer(rule[2]) and _integer(rule[3])
                    and rule[3] > 0 and _count(rule, fields, expected, expanded) == rule[3],
                    "unexercised or inconsistent transition count")
    return obj


def replay(raw, *, actions, fields, target, build, play):
    """Drive independent cases through play(request) -> UTF-8 JSON bytes."""
    _name(target)
    require(type(build) is str and re.fullmatch("[0-9a-f]{64}", build), "invalid build digest")
    fields, actions = tuple(fields), tuple(actions)
    plan = _scenario(raw, actions, fields)
    passed, details, traces, sessions = {}, {}, [], set()
    fingerprint = digest(raw)
    for case in plan["cases"]:
        name, inputs = case["id"], case["inputs"]
        identity = dict(version=1, case=name, seed=plan["seed"], scenario_sha256=fingerprint,
                        target=target, build=build, features=list(FEATURES), session=secrets.token_hex(16))
        require(identity["session"] not in sessions, "reused session")
        sessions.add(identity["session"])
        trace = _document(play(deepcopy(dict(identity, inputs=inputs))))
        _keys(trace, (*identity, "cleanup", "states", "consumed"))
        require(digest({k: trace[k] for k in identity}) == digest(identity) and trace["cleanup"] is True,
                "stale or incompatible session, wrong build or failed cleanup")
        states, consumed = trace["states"], trace["consumed"]
        _rows(states, len(inputs), len(fields))
        require(type(consumed) is list and len(consumed) == len(inputs)
                and all(x is None or _name(x) in actions for x in consumed), "invalid consumed actions")
        differences = []
        for i, (actual, wanted) in enumerate(zip(states, case["expected"])):
            if i and inputs[i - 1] != consumed[i - 1]:
                differences.append(dict(tick=i-1, field="consumed", expected=inputs[i-1],
                                        actual=consumed[i-1]))
            for field, value, expected in zip(fields, actual, wanted):
                if value != expected:
                    differences.append(dict(tick=i-1 if i else None, field=field,
                                            expected=expected, actual=value))
            if differences:
                break
        measured = [_count(rule, fields, states, consumed) for rule in case["counts"]]
        passed[name] = not differences and measured == [rule[3] for rule in case["counts"]]
        details[name] = dict(first_difference=differences[0] if differences else None, counts=measured)
        traces.append(trace)
    return measure(passed, details), traces


def verify(raw, *, actions, fields, build, play):
    """One installed K13 observations check with trace.json as its sole sidecar."""
    env = os.environ
    out = safe(Path(env["BH_RUN"]))
    build = safe(Path(build).absolute())
    require(Path(env["BH_RESULT"]) == out / "result" and sha(build) == env["BH_BUILD_SHA256"],
            "unexpected check folder or build")
    result, traces = replay(raw, actions=actions, fields=fields, target=env["BH_TARGET"],
                            build=env["BH_BUILD_SHA256"], play=play)
    with (out / "trace.json").open("x", encoding="utf8") as stream:
        json.dump(dict(traces=traces, metrics=result.metrics, failed=result.failed), stream)
    with (out / "result").open("x", encoding="utf8") as stream:
        json.dump(dict(observations=result.passed or ["no-passing-cases"]), stream)
    write_manifest(build)
    return int(bool(result.failed))

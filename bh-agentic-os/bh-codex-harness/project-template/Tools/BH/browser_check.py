"""Fixed-tick, keyboard-driven browser checks. The trusted adapter owns the browser and build."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re

from common import digest, parse, require, safe
from evidence import FILE_LIMIT
import targets

INPUTS = ("input", "state", "camera")
GROUPS = (*INPUTS, "pixels")
MAX_REPORT = 1024 * 1024


def _values(obj):
    require(type(obj) is dict and 1 <= len(obj) <= 64, "missing or excessive browser measures")
    for key, value in obj.items():
        require(type(key) is str and re.fullmatch(r"[A-Za-z][a-zA-Z0-9_-]{0,63}", key)
                and (type(value) is bool or type(value) is int and abs(value) < 2**53
                     or type(value) is str and len(value) <= 2048), "invalid browser measure")


def validate(steps):
    """Preflight the whole sequence before issuing even one action."""
    require(type(steps) is list and 2 <= len(steps) <= 32, "expected 2 to 32 checkpoints")
    names, held = set(), set()
    keys = ticks = 0
    for step in steps:
        require(type(step) is dict and set(step) == {"id", "actions", *GROUPS}, "bad checkpoint")
        label, actions = step["id"], step["actions"]
        require(type(label) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}", label)
                and label not in names, "invalid or duplicate checkpoint")
        names.add(label)
        for group in GROUPS:
            _values(step[group])
        require(type(actions) is list and len(actions) <= 32, "bad action list")
        for action in actions:
            require(type(action) is list and len(action) == 2, "expected action pair")
            op, key = action
            if op == "step":
                require(type(key) is int and 1 <= key <= 256, "bad step count")
                ticks += key
                continue
            require(op in ("down", "up", "press") and type(key) is str and
                    re.fullmatch(r"[a-z0-9]|Space|Arrow(Left|Right|Up|Down)", key), "unsupported input")
            require((op == "up") == (key in held), "unpaired or repeated key")
            if op == "down":
                held.add(key)
            elif op == "up":
                held.remove(key)
            keys += 1
    require(not held and keys and 0 < ticks <= 4096, "need keyboard input, steps and complete releases")
    require(len(json.dumps(steps)) <= MAX_REPORT, "oversized scenario")


def _sample(sample):
    require(type(sample) is dict and set(sample) == set(INPUTS), "missing browser sample")
    for group in INPUTS:
        _values(sample[group])


def _image(data):
    require(type(data) is bytes and data.startswith(b"\x89PNG\r\n\x1a\n") and len(data) <= FILE_LIMIT,
            "missing, oversized or non-PNG capture")


def drive(page, steps, request, *, advance, read):
    """Use a focused Playwright page at a fixed viewport. Only the trusted callbacks touch game code."""
    validate(steps)
    plan, identity = digest(steps), digest(request)
    frames, images, held = [], {}, []
    size = 0
    try:
        for step in deepcopy(steps):
            for op, value in step["actions"]:
                if op == "step":
                    advance(value)
                else:
                    if op == "down":
                        held.append(value)
                    getattr(page.keyboard, op)(value)
                    if op == "up":
                        held.remove(value)
            sample = read()
            _sample(sample)
            before = digest(sample)
            data = page.screenshot(type="png")
            _image(data)
            size += len(data)
            require(size <= 48 * 1024**2, "browser capture set too large")
            require(before == digest(read()) == digest(sample), "game advanced during capture")
            name = step["id"]
            images["frame-" + name + ".png"] = data
            frames.append(dict(id=name, sample=deepcopy(sample), sha256=digest(data)))
    finally:
        for key in reversed(held):
            page.keyboard.up(key)
    require(digest(steps) == plan, "scenario changed during capture")
    require(digest(request) == identity, "request changed during capture")
    raw = json.dumps(dict(version=1, request=request, scenario=plan, frames=frames),
                     allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    require(len(raw) <= MAX_REPORT, "browser report too large")
    return raw, images


def evaluate(steps, request, raw, images, pixels):
    """Remeasure each image. A client cannot provide its own expected results or pixel verdict."""
    validate(steps)
    require(type(raw) is bytes and 0 < len(raw) <= MAX_REPORT, "browser report size")
    report = parse(raw.decode("utf8"))
    require(type(report) is dict and set(report) == {"version", "request", "scenario", "frames"}
            and type(report["version"]) is int and report["version"] == 1
            and digest(report["request"]) == digest(request) and report["scenario"] == digest(steps),
            "wrong scenario, session or build")
    frames = report["frames"]
    require(type(frames) is list and len(frames) == len(steps) and type(images) is dict
            and set(images) == {"frame-" + s["id"] + ".png" for s in steps}, "incomplete browser captures")
    passed, failed, measures = [], [], {}
    size = 0
    for step, row in zip(steps, frames):
        name = step["id"]
        require(type(row) is dict and set(row) == {"id", "sample", "sha256"} and row["id"] == name,
                "unexpected frame or order")
        _sample(row["sample"])
        image = images["frame-" + name + ".png"]
        _image(image)
        size += len(image)
        require(size <= 48 * 1024**2 and digest(image) == row["sha256"], "changed browser capture")
        visual = pixels(image)
        _values(visual)
        measures[name] = dict(visual)
        actual = dict(row["sample"], pixels=visual)
        for group in GROUPS:
            require(set(step[group]) == set(actual[group]), "incomplete observation fields")
            ok = digest(actual[group]) == digest(step[group])
            (passed if ok else failed).append(name + "." + group)
    return targets.Outcome(passed, failed, dict(pixels=measures))


def publish(steps, request, receipt, build, raw, images, pixels):
    """Call after owned shutdown. Preserve measured failures as well as successful frames."""
    outcome = evaluate(steps, request, raw, images, pixels)
    issued = targets.challenge(build, request["mode"], request["capabilities"])
    issued["session"] = request["session"]
    require(digest(issued) == digest(request) and re.fullmatch("[a-f0-9]{32}", request["session"]),
            "stale browser challenge")
    folder = safe(Path(os.environ["BH_RUN"]))
    require(folder / "result" == Path(os.environ["BH_RESULT"]), "wrong evidence folder")
    require(digest(receipt) == digest(dict(request, cleaned=True, report_sha256=digest(raw))),
            "unconfirmed browser cleanup or wrong report")
    for name, data in images.items():
        with (folder / name).open("xb") as stream:
            stream.write(data)
    return targets.publish(request, receipt, build, raw, outcome)

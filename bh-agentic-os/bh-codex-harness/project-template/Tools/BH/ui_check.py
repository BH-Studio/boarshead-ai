"""Bounded, opt-in Playwright UI scenarios. A trusted offline host owns the build and browser."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import struct

from common import digest, parse, require, safe
from evidence import FILE_LIMIT
import targets

LIMIT = 1024**2
AXE_SHA256 = "29348999450cdf2849a8e70b7912fc2da85a849da39c0d0d5394f51d4a9ed95c"  # axe-core 4.14.1
ROLES = frozenset("""
    alert alertdialog application banner button checkbox combobox dialog grid gridcell
    group heading img link list listbox listitem main menu menubar menuitem menuitemcheckbox
    menuitemradio meter navigation option progressbar radio radiogroup region row searchbox
    separator slider spinbutton status switch tab table tablist tabpanel textbox toolbar
    tooltip tree treeitem
""".split())
KEYS = frozenset("""
    Tab Shift+Tab Enter Escape Space Home End PageUp PageDown Backspace Delete
    ArrowLeft ArrowRight ArrowUp ArrowDown
""".split())
PAD = ("up", "down", "left", "right", "confirm", "back", "menu")
FLAGS = ("visible", "focus", "enabled", "checked", "inside")
TIMEOUT = 5000


def _id(name):
    return type(name) is str and re.fullmatch("[a-z][a-z0-9-]{0,31}", name)


def _value(v):
    return type(v) is bool or type(v) is int and abs(v) < 2**53 or type(v) is str and len(v) <= 2048


def _target(role, name):
    require(type(role) is str and role in ROLES and type(name) is str and name.isprintable()
            and 0 < len(name) <= 256 and name.strip() == name, "invalid UI role or accessible name")


def _action(a):
    require(type(a) is list and a and all(type(v) is str for v in a), "invalid UI action")
    op = a[0]
    if op == "press":
        require(len(a) == 2 and (a[1] in KEYS or re.fullmatch("[a-z0-9]", a[1])), "unsupported key")
    elif op == "pad":
        require(len(a) == 2 and a[1] in PAD, "unsupported pad intent")
    elif op == "reload":
        require(len(a) == 1, "reload takes no target")
    else:
        sizes = {"click": 3, "hover": 3, "tap": 3, "fill": 4, "select": 4, "drag": 5}
        require(sizes.get(op) == len(a), "unsupported UI action")
        _target(*a[1:3])
        if op in ("fill", "select"):
            require(_value(a[3]) and a[1] in (("textbox", "searchbox") if op == "fill" else ("combobox",)),
                    "invalid UI field")
        if op == "drag":
            _target(*a[3:5])


def _check(c):
    require(type(c) is list and c and type(c[0]) is str, "bad UI check")
    op = c[0]
    if op == "state":
        require(len(c) == 3 and type(c[1]) is str and re.fullmatch("[a-zA-Z][a-zA-Z0-9_-]{0,63}", c[1])
                and _value(c[2]), "invalid state check")
    elif op == "axe":
        require(len(c) == 2 and type(c[1]) is int and c[1] == 0, "axe requires zero violations")
    elif op == "separate":
        require(len(c) == 6 and type(c[-1]) is bool and c[1:3] != c[3:5], "invalid layout check")
        _target(*c[1:3])
        _target(*c[3:5])
    else:
        require(len(c) == 4 and ((op in FLAGS and type(c[-1]) is bool) or
                (op in ("text", "value") and type(c[-1]) is str and _value(c[-1]))), "invalid role check")
        _target(*c[1:3])


def validate(steps):
    """Preflight all data before any interaction. Return the required adapter capabilities."""
    require(type(steps) is list and 1 <= len(steps) <= 32, "need 1 to 32 UI checkpoints")
    seen, needs = set(), set()
    for step in steps:
        require(type(step) is dict and set(step) == {"id", "actions", "checks"} and
                _id(step["id"]) and step["id"] not in seen, "invalid or duplicate UI checkpoint")
        seen.add(step["id"])
        actions, checks = step["actions"], step["checks"]
        require(type(actions) is list and len(actions) <= 32 and type(checks) is dict
                and 1 <= len(checks) <= 32, "invalid UI checkpoint size")
        for a in actions:
            _action(a)
            needs.add(a[0])
        for key, c in checks.items():
            require(_id(key), "invalid UI check name")
            _check(c)
            needs.add(c[0])
    require(len(json.dumps(steps)) <= LIMIT, "oversized UI scenario")
    return needs


def _find(page, role, name):
    return page.get_by_role(role, name=name, exact=True)


def _act(page, a, pad):
    op = a[0]
    if op == "press":
        page.keyboard.press(a[1])
    elif op == "pad":
        pad(a[1])
    elif op == "reload":
        url = page.url
        page.reload(wait_until="load", timeout=TIMEOUT)
        require(page.url == url, "unexpected UI redirect")
    else:
        element = _find(page, *a[1:3])
        if op == "drag":
            element.drag_to(_find(page, *a[3:5]), timeout=TIMEOUT)
        elif op == "fill":
            element.fill(a[3], timeout=TIMEOUT)
        elif op == "select":
            element.select_option(value=a[3], timeout=TIMEOUT)
        else:
            getattr(element, op)(timeout=TIMEOUT)


def _element(page, role, name):
    element = _find(page, role, name)
    count = element.count()
    if not count:
        return False
    if count > 1:
        return None
    if not element.is_visible() or not element.evaluate(
            "e => !e.checkVisibility || e.checkVisibility({checkOpacity:true,checkVisibilityCSS:true})",
            timeout=TIMEOUT):
        return False
    return element


def _measure(page, c, state):
    op = c[0]
    if op == "state":
        require(c[1] in state and _value(state[c[1]]), "missing or invalid UI state measurement")
        return state[c[1]]
    element = _element(page, *c[1:3])
    if op == "visible":
        return None if element is None else bool(element)
    if not element:
        return None  # Missing or ambiguous targets cannot satisfy negative assertions.
    if op == "text":
        return element.inner_text(timeout=TIMEOUT)
    if op == "value":
        return element.input_value(timeout=TIMEOUT)
    if op == "focus":
        return element.evaluate("e => e.getRootNode().activeElement === e", timeout=TIMEOUT)
    if op == "checked":
        return element.is_checked(timeout=TIMEOUT)
    if op == "enabled":
        return element.is_enabled(timeout=TIMEOUT)
    box = element.bounding_box(timeout=TIMEOUT)
    if not box:
        return None
    x, y = box["x"], box["y"]
    right, bottom = x + box["width"], y + box["height"]
    if op == "inside":
        size = page.viewport_size
        return x >= 0 and y >= 0 and right <= size["width"] and bottom <= size["height"]
    other = _element(page, *c[3:5])
    b = other.bounding_box(timeout=TIMEOUT) if other else None
    if not b:
        return None
    return right <= b["x"] or bottom <= b["y"] or x >= b["x"] + b["width"] or y >= b["y"] + b["height"]


def _snapshot(page, checks, read):
    state = read() if any(c[0] == "state" for c in checks.values()) else {}
    require(type(state) is dict, "expected UI state map")
    return {k: _measure(page, c, state) for k, c in checks.items() if c[0] != "axe"}


def _audit(page, script):
    # Only the trusted, pinned local package supplies code. Do not store page markup.
    page.add_script_tag(content=script)
    return page.evaluate("""async () => {
        const result = await window.axe.run(document, {resultTypes:['violations','incomplete']});
        return {violations: result.violations.map(x=>x.id), incomplete: result.incomplete.map(x=>x.id)};
    }""")


def _image(data, viewport):
    require(type(data) is bytes and 45 < len(data) <= FILE_LIMIT
            and data.startswith(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            and data.endswith(b"\x00\x00\x00\x00IEND\xaeB\x60\x82")
            and struct.unpack(">II", data[16:24]) == (viewport["width"], viewport["height"]),
            "missing, oversized or wrong UI viewport PNG")


def drive(page, steps, request, *, read=None, pad=None, axe=None, axe_sha256=None):
    """Run in a stable, isolated game page. Any action failure invalidates the run."""
    needs = validate(steps)
    require("state" not in needs or callable(read), "missing state adapter")
    require("pad" not in needs or callable(pad), "missing pad adapter")
    script = None
    if "axe" in needs:
        require(type(axe) is bytes and 0 < len(axe) <= FILE_LIMIT and digest(axe) == axe_sha256 == AXE_SHA256,
                "missing or mismatched local axe-core")
        script = axe.decode("utf-8-sig")
    viewport = page.viewport_size
    require(viewport, "UI requires a fixed viewport")
    plan, identity = digest(steps), digest(request)
    frames, images = [], {}
    size = 0
    for step in deepcopy(steps):
        for action in step["actions"]:
            _act(page, action, pad)
        name, checks = step["id"], step["checks"]
        audit = _audit(page, script) if any(c[0] == "axe" for c in checks.values()) else None
        sample = _snapshot(page, checks, read)
        image = page.screenshot(type="png", scale="css", timeout=TIMEOUT)
        _image(image, viewport)
        size += len(image)
        require(size <= 48 * LIMIT, "oversized UI captures")
        require(page.viewport_size == viewport and digest(sample) == digest(_snapshot(page, checks, read)),
                "UI changed during capture")
        images["frame-" + name + ".png"] = image
        frames.append(dict(id=name, values=sample, audit=audit, sha256=digest(image)))
    require(digest(steps) == plan and digest(request) == identity, "changed UI plan or request")
    report = dict(version=1, request=request, scenario=plan, viewport=viewport, frames=frames,
                  axe_sha256=axe_sha256 if script is not None else None)
    raw = json.dumps(report, sort_keys=True, allow_nan=False, separators=(",", ":")).encode()
    require(len(raw) <= LIMIT, "oversized UI trace")
    return raw, images


def evaluate(steps, request, raw, images):
    """Recompute each verdict from measured observations and verify screenshot membership."""
    needs = validate(steps)
    require(type(raw) is bytes and 0 < len(raw) <= LIMIT, "invalid UI trace size")
    data = parse(raw.decode("utf8"))
    require(type(data) is dict and set(data) == {"version", "request", "scenario", "viewport", "frames", "axe_sha256"}
            and type(data["version"]) is int and data["version"] == 1
            and data["scenario"] == digest(steps) and digest(data["request"]) == digest(request),
            "wrong UI scenario, session or build")
    view, pin, frames = data["viewport"], data["axe_sha256"], data["frames"]
    require(type(view) is dict and set(view) == {"width", "height"} and
            all(type(n) is int and n > 0 for n in view.values()), "invalid UI viewport")
    require(pin == AXE_SHA256 if "axe" in needs else pin is None,
            "invalid UI audit pin")
    require(type(frames) is list and len(frames) == len(steps) and type(images) is dict and
            set(images) == {"frame-" + s["id"] + ".png" for s in steps}, "incomplete UI captures")
    audit_results, observations, verdicts = {}, {}, {}
    size = 0
    for step, frame in zip(steps, frames):
        name, checks = step["id"], step["checks"]
        require(type(frame) is dict and set(frame) == {"id", "values", "audit", "sha256"}
                and frame["id"] == name, "wrong UI frame order")
        image = images["frame-" + name + ".png"]
        _image(image, view)
        size += len(image)
        require(size <= 48 * LIMIT and frame["sha256"] == digest(image), "changed UI capture")
        values, audit = frame["values"], frame["audit"]
        require(type(values) is dict and set(values) == {k for k, c in checks.items() if c[0] != "axe"},
                "incomplete UI observations")
        if any(c[0] == "axe" for c in checks.values()):
            require(type(audit) is dict and set(audit) == {"violations", "incomplete"}
                    and all(type(items) is list and all(type(s) is str and s.isprintable() and s for s in items)
                            for items in audit.values()), "invalid UI audit")
            audit_results[name] = audit
        else:
            require(audit is None, "unexpected UI audit")
        for key, c in checks.items():
            actual = len(audit["violations"]) if c[0] == "axe" else values[key]
            require(_value(actual) or (actual is None and c[0] != "state"), "invalid UI measurement")
            label = name + "." + key
            observations[label] = actual
            verdicts[label] = digest(actual) == digest(c[-1])
    return targets.measure(verdicts, dict(viewport=view, values=observations, audits=audit_results, axe_sha256=pin))


def publish(steps, request, receipt, build, raw, images):
    """Publish named observations and PNGs only after the host confirms shutdown."""
    outcome = evaluate(steps, request, raw, images)
    issued = targets.challenge(build, request["mode"], request["capabilities"])
    issued["session"] = request["session"]
    require(digest(request) == digest(issued) and re.fullmatch("[a-f0-9]{32}", request["session"])
            and digest(receipt) == digest(dict(request, cleaned=True, report_sha256=digest(raw))),
            "unconfirmed UI cleanup or wrong report")
    folder = safe(Path(os.environ["BH_RUN"]))
    require(folder / "result" == Path(os.environ["BH_RESULT"]), "wrong UI evidence folder")
    for name, data in images.items():
        with (folder / name).open("xb") as stream:
            stream.write(data)
    return targets.publish(request, receipt, build, raw, outcome)

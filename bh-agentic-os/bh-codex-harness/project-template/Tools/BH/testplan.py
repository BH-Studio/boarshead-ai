"""Read-only test design for validated K13 milestones. No access to the active plan or runners."""
import json
import re

from common import digest
from efficiency import select
from rules import windows_scope, interface_scope, cpp_scope, task

# Hints are derived solely from explicit tick references, never hidden fixture outcomes.
TICK = re.compile(r"\btick[\s:=_-]*(\d{1,9})\b|\b(\d{1,9})[ -]ticks?\b", re.I)
LABEL = re.compile(r"(?<![a-z0-9])t(?:ick)?[ :=_-]*(\d{1,9})(?![a-z0-9])", re.I)


def boundary_hints(criterion, checks):
    numbers = {int(left or right) for text in (criterion["requirement"], criterion["expected"])
               for left, right in TICK.findall(text)}
    labels = {int(n) for check in checks for label in check["expect"] for n in LABEL.findall(label)}
    rows = []
    for tick in sorted(numbers):
        samples = list(range(max(0, tick - 1), tick + 2))
        rows.append(dict(tick=tick, samples=samples, unlabeled=[n for n in samples if n not in labels]))
    return rows


def build(m):
    policy = select(m)
    focus = ["Which plausible incorrect behavior would pass these checks? Compare a failing case with a clean control."]
    if policy["mode"] in ("enhanced", "release"):
        focus.append("Trace ownership and recovery. Test denial, duplicate delivery and interrupted work where relevant.")
    if policy["mode"] == "release" or len(m["targets"]) > 1:
        focus.append("Identify the tested build and evidence for each target. Check migration and rollback.")
    if any(len(u["modules"]) > 1 for u in m["units"]):
        focus.append("Exercise the receiving module with a changed upstream result and an unchanged control.")

    ui, inputs = interface_scope(m["units"])
    if ui:
        focus.append("Compare named UI text, bar pixels and committed state. Check focus return, clipping, "
                     "scale and non-color cues. See Docs/Harness/UI.md.")
    if ui or inputs:
        focus.append("Who consumes a held action when a menu opens, closes or loses focus? "
                     "Separate simulated navigation from physical input evidence.")
    if cpp_scope(m["units"]):
        focus.append("C++ scope: apply relevant SOLID questions to state ownership, lifetimes and resets. Which approved build, diagnostics "
                     "and regression case would catch the failure? See Docs/Harness/CPP.md.")
    if windows_scope(m["units"]):
        focus.append("Windows client: verify package, actual GPU backend, captured HUD, device loss and fresh "
                     "input after Resume. See Docs/Harness/WINDOWS.md. Separate physical and simulated input.")
    if {"native", "web"} <= set(m["targets"]):
        focus.append("Compare both builds with independent expectations and each other. Check first mismatch "
                     "and render cadence separately. See Docs/Harness/PARITY.md for analog traces.")
    if "web" in m["targets"]:
        focus.append("Browser: compare real input, simulation, camera and pixels at one fixed tick. "
                     "Test hidden effects, late HUD attachment and restart. See Docs/Harness/BROWSER.md.")
    if any(TICK.search(c["requirement"]) or TICK.search(c["expected"]) for c in m["criteria"]
           if c["kind"] == "automated"):
        focus.append("Replay: reset independently, count eligible transitions and compare each target to "
                     "approved expectations. Inspect the first divergent tick. See Docs/Harness/GAMEPLAY.md.")

    # Validation guarantees check order. Retain original execution order in each closure.
    dependencies = {}
    for check in m["checks"]:
        required = set(check["after"])
        for parent in check["after"]:
            required.update(dependencies[parent])
        dependencies[check["id"]] = required
    units = []
    for u in m["units"]:
        selected = set(u["checks"])
        for name in u["checks"]:
            selected.update(dependencies[name])
        effective = [name for name in dependencies if name in selected]
        units.append(dict(id=u["id"], after=u["after"], modules=u["modules"],
                          assigned=u["checks"], effective=effective))

    criteria = []
    for criterion in m["criteria"]:
        checks = [c for c in m["checks"] if c["criterion"] == criterion["id"]]
        selected = {c["id"] for c in checks}
        owners = [u["id"] for u in units if selected.intersection(u["assigned"])]
        criteria.append(dict(criterion, units=owners, checks=checks,
                             boundaries=boundary_hints(criterion, checks) if checks else []))

    return dict(task=task(m), project=m["project"], synthetic=m["synthetic"], package_sha256=digest(m),
                authority="Design guidance only. No execution, verification or approval.",
                targets=m["targets"], profile=m["profile"], blockers=m["blockers"], risks=m["risks"],
                defaults={key: policy[key] for key in ("mode", "review", "reasons")},
                focus=focus, criteria=criteria, units=units, final_checks=list(dependencies))


def show(m, as_json):
    report = build(m)
    if as_json:
        print(json.dumps(report, indent=2))
        return
    defaults = report["defaults"]
    print(report["project"], report["task"], report["package_sha256"])
    print(report["authority"])
    print("Default route", defaults["mode"], "| review", defaults["review"],
          "| reasons", ", ".join(defaults["reasons"]) or "ordinary")
    print("Targets", json.dumps(report["targets"]), "| profile", report["profile"])
    for key in ("blockers", "risks"):
        for item in report[key]:
            print(key.upper(), json.dumps(item))
    for question in report["focus"]:
        print("-", question)
    for c in report["criteria"]:
        print(c["id"], c["kind"], json.dumps(c["requirement"]), "=>", json.dumps(c["expected"]))
        if c["kind"] == "human":
            print("  Producer observation required at acceptance")
            continue
        print("  Assigned units", ", ".join(c["units"]))
        for check in c["checks"]:
            print(" ", check["id"], check["profile"], check["runner"], check["kind"],
                  "| after", ", ".join(check["after"]) or "-", "| minimum", check["minimum"],
                  "| expect", json.dumps(check["expect"]))
        for hint in c["boundaries"]:
            print("  Inspect ticks", hint["samples"], "| missing explicit labels", hint["unlabeled"],
                  "| confirm in runner code")
    for u in report["units"]:
        print(u["id"], "| after", ", ".join(u["after"]) or "-", "| assigned", ", ".join(u["assigned"]),
              "| with prerequisites", ", ".join(u["effective"]))
    print("Final verification", ", ".join(report["final_checks"]))

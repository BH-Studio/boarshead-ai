"""BH Codex harness producer CLI. Run from the installed game repository."""
import sys
sys.dont_write_bytecode = True
import argparse
import json
import subprocess
from pathlib import Path

from common import (BH, DISTRIBUTION, PROFILES, RUN, VERSION, Stop, clean, contract, digest, git, head, lock,
                    project, read, require, safe, snapshot)
from handoff import adopt, export, inspect_return, publish, reconcile
from rules import ROLE, catalog, classify, ingest, validate
from runners import bind, bindings, pinned
from workflow import ACTIVE, Session, prepare
import coordination
import dispatch
import efficiency
import identity
import security


def parser():
    root = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    root.add_argument("--version", action="version", version=DISTRIBUTION)
    sub = root.add_subparsers(dest="command", required=True)
    health = sub.add_parser("preflight", allow_abbrev=False)
    health.add_argument("--registry", type=Path, help="approved snapshot to compare with the checkout")
    health.add_argument("--release", type=Path, help="approved release.json for installed file verification")
    for name in ("inventory", "begin", "status", "pause", "repair", "return", "check"):
        sub.add_parser(name)
    for name in ("validate", "import", "change", "security"):
        sub.add_parser(name).add_argument("file", type=Path)
    trace = sub.add_parser("test-plan", allow_abbrev=False,
                           help="validate a K13 package and inspect test coverage without executing it")
    trace.add_argument("file", type=Path)
    trace.add_argument("--json", action="store_true")
    plan = sub.add_parser("plan", allow_abbrev=False,
                          help="freeze scope, routing and optional per-plan caps")
    plan.add_argument("file", type=Path)
    plan.add_argument("--mode", choices=efficiency.MODES, help="default standard with risk escalation")
    plan.add_argument("--budget-tokens", type=int, help="stop before the next exec when input + output reach N")
    plan.add_argument("--max-calls", type=int, help="maximum automatic Codex sessions including repairs and review")
    plan.add_argument("--model", default=efficiency.DEFAULT_MODEL)
    plan.add_argument("--review-model", help="default to worker model")
    plan.add_argument("--effort", choices=efficiency.EFFORTS)
    plan.add_argument("--review-effort", choices=efficiency.EFFORTS)
    stats = sub.add_parser("usage", help="show local Codex usage for this checkout")
    stats.add_argument("--json", action="store_true")
    stats.add_argument("--history", action="store_true", help="include archived plans")
    dispatch.commands(sub)
    coordination.commands(sub)
    lookup = sub.add_parser("classify")
    lookup.add_argument("--registry", type=Path)
    lookup.add_argument("capability")
    lookup.add_argument("--purpose", choices=ROLE, required=True)
    lookup.add_argument("--title-policy", action="store_true")
    lookup.add_argument("--host-api", action="store_true")
    proof = sub.add_parser("inspect-return")
    proof.add_argument("pointer")
    proof.add_argument("--commit", required=True)
    b = sub.add_parser("bind", help="put literal runner arguments after --")
    b.add_argument("name")
    b.add_argument("exe")
    b.add_argument("--input", action="append", default=[])
    b.add_argument("--evidence", help="pin a protected *.evidence.json contract and its build")
    b.add_argument("--timeout", type=int, default=180)
    for name in ("approve", "resume", "review", "accept"):
        p = sub.add_parser(name)
        p.add_argument("--by", required=True)
        p.add_argument("--source", required=True)
        if name == "approve":
            p.add_argument("--plan", required=True)
        if name in ("review", "accept"):
            p.add_argument("--candidate", required=True)
        if name == "review":
            p.add_argument("file", type=Path)
            p.add_argument("--independent", action="store_true")
        if name == "accept":
            p.add_argument("--observations", type=Path)
    sub.add_parser("verify").add_argument("--profile", choices=PROFILES)
    sub.add_parser("auto").add_argument("--review", action="store_true",
                                        help="request one extra read-only advisory session after closure")
    sub.add_parser("archive").add_argument("--cancel", default="")
    sub.add_parser("adopt").add_argument("--candidate", required=True)
    sub.add_parser("reconcile").add_argument("--commit", required=True)
    p = sub.add_parser("publish")
    for key in ("branch", "commit", "expected"):
        p.add_argument("--" + key, required=True)
    return root


def main(argv):
    extra = []
    if argv[:1] == ["bind"] and "--" in argv:
        pivot = argv.index("--")
        argv, extra = argv[:pivot], argv[pivot + 1:]
    a = parser().parse_args(argv)
    cmd = a.command
    cfg = project()
    if cmd == "progress":
        from workflow import progress
        return print(json.dumps(progress(), indent=2))
    if cmd == "security":
        return print(json.dumps(security.report(validate(read(a.file), cfg)), indent=2))
    if cmd == "test-plan":
        # This advisory view uses no active state. Avoid even creating the lock directory.
        from testplan import show
        return show(validate(read(a.file), cfg), a.json)
    with lock():
        if cmd in ("handoff", "run", "configure-limits"):
            return dispatch.execute(a, cfg)
        if cmd in ("import", "bind", "plan"):
            require(not ACTIVE.exists(), "finish or archive existing plan first")
        if cmd in ("registry", "fmr"):
            print(json.dumps(coordination.run(a, cfg), indent=2))
        elif cmd == "classify":
            result = classify(a.capability, a.purpose, a.title_policy, a.host_api)
            if a.registry:
                import registry
                result["discovery"] = registry.search(registry.load(a.registry), a.capability, catalog())
                if result["discovery"]["candidates"]:
                    result["next"] += ". Review local and shared candidates before creating or requesting work."
            print(json.dumps(result, indent=2))
        elif cmd == "inspect-return":
            inspect_return(cfg, a.pointer, a.commit)
        elif cmd == "inventory":
            print(json.dumps(catalog(), indent=2))
        elif cmd == "preflight":
            report = identity.preflight(cfg, catalog(), a.registry, a.release)
            for item in bindings().values():
                pinned(item)
            print(cfg["project"], DISTRIBUTION, "contract", VERSION, "synthetic" if cfg["synthetic"] else report["role"])
            print("Repository", report["repository"], "remote", report["remote"], "registry", report["registry_digest"])
            print("Declared targets", cfg["targets"], "recommended", report["recommended_targets"],
                  "(no build or tooling verification)")
            for warning in report["warnings"]:
                print("WARNING", warning)
            print("Git", head(), "visible files", len(snapshot()), "runners", list(bindings()))
            print("Active task", ACTIVE.exists(), "working tree clean", not bool(git("status", "--porcelain")))
        elif cmd == "bind":
            bind(a.name, a.exe, extra, a.input, a.timeout, a.evidence)
        elif cmd == "validate":
            m = validate(read(a.file), cfg)
            print("Validated", digest(m), "blockers", m["blockers"])
        elif cmd == "import":
            ingest(a.file, cfg)
        elif cmd == "plan":
            prepare(cfg, a.file, mode=a.mode, budget_tokens=a.budget_tokens, max_calls=a.max_calls,
                    model=a.model, review_model=a.review_model, effort=a.effort,
                    review_effort=a.review_effort)
        elif cmd == "usage":
            efficiency.usage(Session().data if ACTIVE.exists() else None, a.history, a.json)
        elif cmd == "publish":
            publish(cfg, a.branch, a.commit, a.expected, Session() if ACTIVE.exists() else None)
        else:
            require(ACTIVE.is_file(), "no active plan")
            session = Session()
            if "authorization" in session.plan:
                require(cmd not in ("auto", "approve", "verify", "begin", "repair"),
                        "use run with the original approved handoff")
                if cmd == "review":
                    require(session.plan["authorization"]["reviewer"] == "external" and a.independent,
                            "this plan requires its approved independent review route")
            if cmd == "approve":
                session.approve(a.plan, a.by, a.source)
            elif cmd == "resume":
                session.resume(a.by, a.source)
            elif cmd == "verify":
                session.verify(a.profile)
            elif cmd == "review":
                session.phase("REVIEW")
                try:
                    session.review(read(a.file), a.candidate, a.by, a.source, a.independent)
                except Stop:
                    # Only an actual, recorded repairable finding can re-enter the loop.
                    if not session.authorization or session.s["phase"] != "FAILED":
                        raise
                if session.authorization:
                    session.run_autonomous()
            elif cmd == "accept":
                session.accept(a.candidate, a.by, a.source, read(a.observations) if a.observations else {})
            elif cmd == "change":
                session.change(read(a.file))
            elif cmd == "auto":
                session.auto(a.review)
            elif cmd == "return":
                export(session)
            elif cmd == "check":
                if session.s["phase"] in ("READY_FOR_HUMAN_REVIEW", "ENGINEERING_COMPLETE", "ACCEPTED", "REVIEW"):
                    session.evidence()
                elif session.s["phase"] == "EXECUTING":
                    session.scope()
                else:
                    session.exact()
                print("Current subject checked")
            elif cmd == "archive":
                return session.archive(a.cancel)
            elif cmd == "adopt":
                return adopt(session, a.candidate)
            elif cmd == "reconcile":
                reconcile(session, a.commit)
            elif cmd in ("begin", "pause", "repair"):
                getattr(session, cmd)()
            session.status()


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, KeyError, TypeError, RecursionError, subprocess.SubprocessError) as e:
        print("STOP", str(e), file=sys.stderr)
        sys.exit(2)

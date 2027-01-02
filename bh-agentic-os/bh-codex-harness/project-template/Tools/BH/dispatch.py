"""One producer decision, an exact handoff commit and a bounded local execution.

The expected digest is a separate input from the trusted coordinator. It is an
attestation, not a signature. Never authorize work from repository content.
"""
import base64
import json
import re
from pathlib import Path

import efficiency
import evidence
import process_guard
import security
import identity
import workflow
from common import (BH, DISTRIBUTION, ROOT, RUN, clean, digest, git, head, intersect,
                    now, read, relative, require, safe, save, snapshot, under)
from handoff import publish
from rules import RESERVED, catalog, location, projections, task, validate
from runners import bindings, pinned


def commands(sub):
    draft = sub.add_parser("handoff", allow_abbrev=False,
                           help="prepare an immutable private preview, never grant authority")
    draft.add_argument("file", type=Path)
    draft.add_argument("--decision", required=True)
    draft.add_argument("--scope", choices=("prepare", "publish", "execute"), required=True)
    draft.add_argument("--mode", choices=efficiency.MODES, default="enhanced")
    draft.add_argument("--reviewer", choices=("isolated", "external"))
    draft.add_argument("--reserve", choices=("strict", "local"), default="strict")
    draft.add_argument("--no-max", action="store_true")
    draft.add_argument("--max-calls", type=int)
    draft.add_argument("--budget-tokens", type=int)
    draft.add_argument("--asset", action="append", default=[])
    run = sub.add_parser("run", allow_abbrev=False, help="apply the producer-approved handoff once")
    run.add_argument("--handoff", required=True, type=Path)
    run.add_argument("--approved", required=True, help="trusted approval's exact preview digest")
    sub.add_parser("progress", allow_abbrev=False, help="read progress without acquiring the writer lock")
    limits = sub.add_parser("configure-limits", allow_abbrev=False,
                            help="preview project limits, use --apply before committing setup")
    limits.add_argument("--mode", choices=efficiency.MODES, required=True)
    limits.add_argument("--apply", action="store_true")


def packet_path(key):
    require(isinstance(key, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,79}", key),
            "use a unique decision ID beginning with a letter")
    return safe(RUN / "handoffs" / relative(key + ".json"))


def repository(cfg):
    remote, repo = identity.checkout(ROOT, cfg["remote"])
    if cfg["synthetic"]:
        # Never push from a fixture, including one configured with a real remote.
        return "fixture/" + cfg["project"]
    require(repo, "autonomous publication requires a named GitHub repository")
    urls = git("remote", "get-url", "--all", remote).splitlines()
    require(len(urls) == 1 and git("remote", "get-url", "--push", "--all", remote).splitlines() == urls,
            "require a single matching fetch and push destination")
    return repo


def asset_name(name, m, cfg):
    relative(name)
    require(name.startswith("Tests/") and any(under(name, r) for r in m["protected"])
            and not any(intersect(name, root) for root in [*RESERVED, *cfg["protected"]])
            and not any(s.startswith(".") and s != ".gitattributes" for s in name.split("/")),
            "companions must be explicitly protected test assets under Tests/")
    return name


def inputs(m, assets, cfg):
    # Canonical spellings and content. Verify both the index and final Git objects.
    files = {location(m): (json.dumps(m, indent=2, ensure_ascii=False) + "\n").encode()}
    files.update({p: text.encode() for p, text in projections(m).items()})
    require(len(assets) == len({k.casefold() for k in assets}), "duplicate companion")
    for name, payload in assets.items():
        target = safe(ROOT / asset_name(name, m, cfg))
        files[target] = base64.b64decode(payload, validate=True)
    result = {p.relative_to(ROOT).as_posix(): raw for p, raw in files.items()}
    require(len(result) == len(set(k.casefold() for k in result)), "handoff path collision")
    return result


def policy(m, cfg, options):
    local = bindings()
    for name in {"codex", *(c["runner"] for c in m["checks"])}:
        require(name in local, "bind required runner before execution: " + name)
        pinned(local[name])
    if not cfg["synthetic"]:
        item = local["codex"]
        receipt = read(safe(BH / "install/managed.json")).get("preflight", {})
        require(receipt.get("mode") == "codex" and receipt.get("auth") == "chatgpt"
                and Path(receipt["executable"]) == Path(item["exe"])
                and receipt["sha256"] == item["sha256"] and not item["args"],
                "preflight the bound native Codex executable in the installer before execution")
    files = snapshot()
    security.enforce(m, local, files)
    for name in {c["runner"] for c in m["checks"]}:
        process_guard.validate(local[name])
        evidence.approve(local[name], m, files, cfg["protected"] + m["protected"])
    return efficiency.autonomous(m, cfg["limits"], binding_timeout=local["codex"]["timeout"], **options)


def completed(session):
    require(session.authorization and session.s["phase"] == "ENGINEERING_COMPLETE",
            "preserve the active plan, use a separate checkout")
    clean()
    session.evidence()
    session.check_return()


def draft(a, cfg):
    if workflow.ACTIVE.exists():
        completed(workflow.Session())  # A preview must not archive a previous decision.
    dest = packet_path(a.decision)
    require(not dest.exists(), "decision exists, reuse the private preview or select a new ID")
    clean()
    identity.preflight(cfg, catalog())
    m = validate(read(a.file), cfg)
    require(not m["blockers"] or a.scope == "prepare", "resolve milestone blockers before publication")
    root = a.file.resolve().parent
    assets = {}
    for name in a.asset:
        require(name not in assets, "duplicate companion")
        source = identity.under_checkout(root, asset_name(name, m, cfg))
        assets[name] = base64.b64encode(source.read_bytes()).decode("ascii")
    opts = dict(mode=a.mode, max_calls=a.max_calls, budget_tokens=a.budget_tokens,
                allow_max=not a.no_max, reserve=a.reserve)
    if a.scope == "execute" and not cfg["synthetic"]:
        require(a.reviewer in ("isolated", "external"), "explicitly choose the approved --reviewer")
    route = policy(m, cfg, opts) if a.scope == "execute" else None
    branch = git("branch", "--show-current")
    require(branch and not branch.startswith("-"), "named branch required")
    files = inputs(m, assets, cfg)
    for name, raw in files.items():
        path = safe(ROOT / name)
        if path.exists():
            require(matches(path.read_bytes(), raw, name), "immutable handoff conflict " + name)
    doc = dict(version=DISTRIBUTION, decision=a.decision, scope=a.scope, repository=repository(cfg),
               project=cfg["project"], branch=branch, base=head(), milestone=task(m),
               config=digest(cfg), local=digest(bindings()), package=m, assets=assets,
               manifest={k: digest(v) for k, v in files.items()}, options=opts, execution=route,
               reviewer=a.reviewer or "isolated", approval=m["design_approval"])
    save(dest, doc, new=True)
    summary = {k: v for k, v in doc.items() if k not in {"package", "assets", "local", "config"}}
    print(json.dumps(dict(summary, handoff=dest.relative_to(ROOT).as_posix(), digest=digest(doc),
                          objective=m["objective"], units=m["units"], criteria=m["criteria"],
                          protected=m["protected"], checks=m["checks"], targets=m["targets"],
                          package_digest=digest(m)), indent=2))


def matches(actual, raw, name):
    return (actual.replace(b"\r\n", b"\n") if name.startswith("Docs/BH/") else actual) == raw


def changed_paths(*args):
    return {s for s in git(*args, raw=True).decode().split("\0") if s}


def verify_tree(commit, base, files):
    if commit != base:
        require(git("rev-list", "--parents", "-n", "1", commit).split() == [commit, base],
                "handoff must be one direct child of the expected base")
        delta = changed_paths("diff", "--no-renames", "--name-only", "-z", base, commit)
        require(delta and delta <= files.keys(), "unexpected handoff commit changes")
    for name, raw in files.items():
        require(git("ls-tree", commit, "--", name).startswith("100644 blob ")
                and matches(git("cat-file", "blob", commit + ":" + name, raw=True), raw, name),
                "handoff bytes or mode differ at " + name)


def record(path, state, phase, **changes):
    state.update(changes)
    state["events"].append({"phase": phase, "at": now()})
    save(path, dict(data=state, sha256=digest(state)))


def commit_inputs(doc, files, path, state):
    base = doc["base"]
    if head() != base:
        # Recover after commit succeeded but the journal update did not.
        require(state["events"] and state["events"][-1]["phase"] == "IMPORTING",
                "branch moved before authorized import")
        clean()
        verify_tree(head(), base, files)
        return head()
    if not state["events"] or state["events"][-1]["phase"] != "IMPORTING":
        clean()
        record(path, state, "IMPORTING")
    else:
        # Recovery is limited to an exact subset of our approved input bytes.
        touched = changed_paths("diff", "HEAD", "--name-only", "-z", "--no-renames")
        touched |= changed_paths("ls-files", "--others", "--exclude-standard", "-z")
        require(touched <= files.keys(), "unrelated changes during interrupted import")
    for name, raw in files.items():
        target = safe(ROOT / name)
        if target.exists():
            require(target.is_file() and matches(target.read_bytes(), raw, name),
                    "refusing to replace existing input " + name)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as handle:
                handle.write(raw)
    git("--literal-pathspecs", "add", "--", *files)
    staged = changed_paths("diff", "--cached", "--name-only", "--no-renames", "-z")
    require(staged <= files.keys() and head() == base, "unrelated staged files or changed base")
    verify_tree_index = git("write-tree")
    for name, raw in files.items():
        require(git("ls-tree", verify_tree_index, "--", name).startswith("100644 blob ")
                and matches(git("cat-file", "blob", ":" + name, raw=True), raw, name),
                "unexpected staged bytes or file mode " + name)
    if staged:
        git("commit", "-m", "Publish " + doc["milestone"] + " handoff (" + doc["decision"] + ")")
    clean()
    commit = head()
    verify_tree(commit, base, files)
    return commit


def run(a, cfg):
    packet = a.handoff.resolve()
    require(packet.is_relative_to(RUN / "handoffs"), "select the local private preview")
    doc = read(safe(packet))
    require(isinstance(doc, dict) and digest(doc) == a.approved, "approval digest differs from preview")
    require(packet == packet_path(doc["decision"]) and doc["version"] == DISTRIBUTION,
            "wrong decision or distribution")
    require(doc["scope"] in ("prepare", "publish", "execute"), "unknown permission")
    require(doc["repository"] == repository(cfg) and doc["project"] == cfg["project"]
            and doc["config"] == digest(cfg) and git("branch", "--show-current") == doc["branch"],
            "project, repository, branch or limits changed")
    m = validate(doc["package"], cfg)
    require(doc["milestone"] == task(m) and doc["approval"] == m["design_approval"],
            "milestone or producer mismatch")
    if doc["scope"] == "prepare":
        print("Prepared only. No import, publication or execution.")
        return
    require(not m["blockers"], "design blockers prevent execution")
    require(doc["local"] == digest(bindings()), "local bindings changed")
    files = inputs(m, doc["assets"], cfg)
    require(doc["manifest"] == {k: digest(raw) for k, raw in files.items()}, "input manifest changed")
    identity.preflight(cfg, catalog())
    path = safe(RUN / "decisions" / relative(doc["decision"] + ".json"))
    state = dict(decision=doc["decision"], handoff=a.approved, approval=doc["approval"],
                 milestone=task(m), scope=doc["scope"], events=[])
    if path.exists():
        stored = read(path)
        state = stored["data"]
        require(digest(state) == stored["sha256"] and state["handoff"] == a.approved,
                "modified or previously used decision")
    active = workflow.Session() if workflow.ACTIVE.exists() else None
    if state.get("plan") and (not active or active.s["plan"] != state["plan"]):
        print("Previously launched. Inspect usage --history for plan", state["plan"])
        return
    previous = None
    if active and active.plan.get("authorization", {}).get("handoff") != a.approved:
        # A clean, reconciled engineering return never requires an archive approval.
        completed(active)
        previous, active = active, None
    route = None
    if doc["scope"] == "execute":
        route = policy(m, cfg, doc["options"])
        require(route == doc["execution"] and doc["reviewer"] in ("isolated", "external"),
                "unauthorized execution or reviewer change")
        if not cfg["synthetic"] and not active:
            import allowance
            print("Codex route qualification", allowance.qualify(bindings()["codex"]["exe"], route))
    branch = doc["branch"]
    base = doc["base"]
    commit = state.get("commit")
    if not state.get("published"):
        # Look up the remote before any writes and after a potentially interrupted push.
        remote = workflow.remote_head(cfg, branch) if not cfg["synthetic"] else None
        if not commit:
            require(cfg["synthetic"] or remote == base, "remote changed before import")
            if previous:
                require(head() == base, "base changed before archiving the previous milestone")
                previous.archive("")
            commit = commit_inputs(doc, files, path, state)
            record(path, state, "COMMITTED", commit=commit)
        clean()
        require(head() == commit, "local branch changed after commit")
        verify_tree(commit, base, files)
        if not cfg["synthetic"]:
            require(remote in (base, commit), "remote moved, inspect handoff")
            if remote != commit:
                publish(cfg, branch, commit, base)
            require(workflow.remote_head(cfg, branch) == commit, "handoff read-back failed")
        record(path, state, "LOCAL_FIXTURE" if cfg["synthetic"] else "PUBLISHED", published=True)
    require(head() == commit, "published commit no longer checked out")
    verify_tree(commit, base, files)
    if not cfg["synthetic"]:
        require(workflow.remote_head(cfg, branch) == commit, "published head changed")
    if doc["scope"] == "publish":
        print("Handoff only. Execution withheld.", commit)
        return
    auth = dict(doc["approval"], decision=doc["decision"], handoff=a.approved,
                publication=commit, reviewer=doc["reviewer"])
    if active is None:
        active = workflow.prepare(cfg, location(m), execution=route, authorization=auth)
    require(active.plan["authorization"] == auth and active.plan["execution"] == route
            and active.plan["package"] == m and active.plan["base"] == commit,
            "frozen plan does not match the original decision")
    if active.s["phase"] == "PLANNED":
        active.approve(active.s["plan"], auth["by"], auth["source"])
    if not state.get("plan"):
        record(path, state, "EXECUTION", plan=active.s["plan"], execution=active.s["approval"])
    require(state["execution"] == active.s["approval"], "execution decision changed")
    if active.s["phase"] == "BLOCKED" and active.data.get("design_holds"):
        active._design_return()
    if active.s["phase"] in ("ACCEPTED", "CANCELLED", "BLOCKED"):
        active.status()
        require(active.s["phase"] == "ACCEPTED", active.s["phase"] + " / " + active.s["next"])
        return
    active.run_autonomous()
    active.status()


def execute(a, cfg):
    if a.command == "run":
        return run(a, cfg)
    if a.command == "handoff":
        return draft(a, cfg)
    require(a.command == "configure-limits" and not workflow.ACTIVE.exists(),
            "cannot change limits during a plan")
    repairs, minutes, seconds = efficiency.CEILINGS[a.mode]
    limits = dict(repairs=repairs, max_minutes=minutes, agent_seconds=seconds)
    if a.apply:
        clean()
        save(BH / "project.json", dict(cfg, limits=limits))
    print(json.dumps(dict(current=cfg["limits"], proposed=limits, apply=a.apply,
                          next="Check the Codex binding timeout separately. Review and commit project settings.")))

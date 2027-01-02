"""Portable summaries and publication with explicit commit and branch selection."""
from common import (BH, DOC, ROOT, RUN, VERSION, changed, clean, contract, digest, git,
                    head, read, require, safe, save, sha, snapshot)
import evidence
import independent
from runners import bindings
from rules import proposed
from workflow import remote_head

VERIFIED = ("READY_FOR_HUMAN_REVIEW", "ENGINEERING_COMPLETE", "ACCEPTED")
TESTED = (*VERIFIED, "REVIEW")


def build_report(run):
    s, data = run.s, run.data
    run.phase(*TESTED, "BLOCKED", "FAILED", "PAUSED")
    if s["phase"] == "ENGINEERING_COMPLETE":
        require(run.authorization and not s["acceptance"] and not data.get("design_holds")
                and not data.get("deferred_units"), "unfinished or unauthorized engineering closeout")
    current = run.exact()
    final = s["phase"] in TESTED
    if final:
        run.evidence()
    last = data["evidence"][-1] if data["evidence"] else None
    results = last["results"] if last and last["candidate"] == s["candidate"] else []
    criteria = []
    for c in run.m["criteria"]:
        checks = [e for e in results if e["criterion"] == c["id"]]
        detail = ", ".join(f"{e['id']} {e['status']} ({e['count']} observations, {e['detail']})" for e in checks)
        if c["kind"] == "human":
            detail = data.get("observations", {}).get(c["id"], "")
            status = "PASS" if detail else "HUMAN_PENDING"
        elif not final:
            status = next((e["status"] for e in checks if e["status"] != "PASS"), "NOT_RUN")
        else:
            status = "PASS"
        criteria.append(dict(id=c["id"], expected=c["expected"], status=status, detail=detail))
    limits = ["Raw command logs remain local. Reproduce checks before relying on new platforms."]
    if not final:
        limits.append("Incomplete milestone. No acceptance or final coverage claim.")
    if run.cfg["synthetic"]:
        limits.append("SYNTHETIC FIXTURE. No gameplay, platform or live model validation.")
    for a in data["attempts"]:
        limits.extend(a["limitations"])
    if not data["reviews"] or not data["reviews"][-1]["independent"]:
        limits.append("No independent review attested.")
    if run.authorization and s["phase"] == "REVIEW":
        limits.append("Independent engineering review still outstanding.")
    if run.authorization and run.authorization["reviewer"] == "isolated" and data["reviews"]:
        limits.append("Machine review only. The reviewer saw the supplied text, changed files and test results. "
                      "It had no tools or writer conversation. Shared model limitations can remain.")
    return contract("report", dict(version=VERSION, project=s["project"], task=s["task"],
                    plan=s["plan"], candidate=s["candidate"], head=head(), phase=s["phase"],
                    changed=changed(data["plan"]["baseline"], current), criteria=criteria,
                    runs=[e["run"] for e in data["evidence"]], review=s["review"],
                    acceptance=s["acceptance"], next=s["next"], limitations=limits))


def closeout(run, report):
    """Summarize measured work separately from unresolved changes to the approved design."""
    data = run.data
    holds = data.get("design_holds", [])
    deferred = data.get("deferred_units", [])
    evidence_rows = [dict(run=r["run"], candidate=r["candidate"],
                          checks=[dict(id=e["id"], status=e["status"], count=e["count"])
                                  for e in r["results"]]) for r in data["evidence"]]
    workers = [row for row in data["calls"] if row["role"] == "worker" and row["status"] == "completed"]
    repairs = [dict(unit=call["unit"], outcome=attempt["outcome"], summary=attempt["summary"])
               for call, attempt in zip(workers, data["attempts"]) if call.get("repair")]
    reviews = [row["verdict"] for row in data["reviews"]]
    lines = ["", "## Corrections and verification", ""]
    lines += [f"- {r['unit']} ({r['outcome']}) — {r['summary']}" for r in repairs] or [
        "No separate corrective pass was recorded."]
    if reviews:
        lines += ["", "Independent assessments in order — " +
                  ", ".join(row["verdict"] for row in reviews) + "."]
        lines += ["", *reviews[-1]["evidence"]]
    if evidence_rows:
        lines += ["", "Each receipt describes its own candidate. Counts may repeat across verification passes.", ""]
        for row in evidence_rows:
            observed = ", ".join(f"{e['id']} {e['status']} ({e['count']})" for e in row["checks"])
            lines.append(f"- {row['run']} on {row['candidate'][:12]} — {observed}")
    else:
        lines += ["", "No verification receipts were recorded."]
    if not holds:
        return lines, None

    require(report["phase"] not in VERIFIED, "a design hold cannot be reported as completion")
    scope = [dict(id=u["id"], paths=u["paths"], checks=u["checks"]) for u in run.m["units"]]
    summary = dict(task=report["task"], project=report["project"], plan=report["plan"],
                   candidate=report["candidate"], phase=report["phase"], objective=run.m["objective"],
                   scope=scope, design_holds=holds, deferred_units=deferred,
                   corrections=repairs, verification=evidence_rows)
    decisions = ["", "## Material decisions for the producer and Designer", "",
                 "Engineering remains incomplete. Resolve the design questions below together.", "",
                 "Deferred units — " + (", ".join(deferred) if deferred else "none") + "."]
    for item in holds:
        options = item["options"]
        choices = [options] if isinstance(options, str) else options
        decisions += ["", f"### {item['id']} ({item['source']})", "", item["detail"], "",
                      "**Impact** — " + item["impact"], "", "**Options**", ""]
        decisions += ["- " + str(option) for option in choices]
    decisions += ["", "## Approved scope", ""]
    decisions += [f"- {u['id']} — {', '.join(u['paths'])}. Checks include {', '.join(u['checks'])}."
                  for u in scope]
    return decisions + lines, summary


def export(run):
    data, s = run.data, run.s
    report = build_report(run)
    key = s["task"] + "/" + s["plan"]
    pointer = DOC / "State" / key / "latest.json"
    held = s["phase"] == "BLOCKED" and data.get("design_holds")
    prior = data.get("held_return") if held else None
    if s["phase"] == "ENGINEERING_COMPLETE":
        prior = data.get("returned")
    if prior:
        previous = read(safe(pointer))
        require(digest(previous) == prior and all(previous[k] == s[k] for k in ("plan", "candidate", "phase")),
                "previous closeout differs from current milestone")
        print("Local return ready", pointer.relative_to(ROOT).as_posix(), prior)
        return
    stamp = s["phase"] + "-" + digest([report, s["history"],
                                       data["changes"], data["reviews"], data["notes"]])[:16]
    impl = DOC / "Implementation" / key / stamp
    proof = DOC / "Verification" / key / stamp
    body = [f"# {s['project']} / {s['task']} / {s['phase']}", "", run.m["objective"], "",
            "Candidate " + s["candidate"], "", "Next action — " + s["next"], "", "## Criteria", ""]
    if run.authorization and s["phase"] in VERIFIED:
        label = ("Isolated Codex assessment" if run.authorization["reviewer"] == "isolated"
                 else "Separately attested external assessment")
        body[2:2] = ["**Engineering verified.** " + label + ".",
                     "Engineering is closed. No routine sign-off is required." if s["phase"] == "ENGINEERING_COMPLETE"
                     else "Publication remains separate.", ""]
    body += [f"- **{c['id']} {c['status']}** {c['expected']} — {c['detail']}" for c in report["criteria"]]
    held_report = None
    if run.authorization:
        details, held_report = closeout(run, report)
        body += details
    body += ["", "## Execution policy", "",
             f"Mode {run.policy['mode']}. Required review {run.policy['review']}. "
             "Usage and raw event logs stay local."]
    body += ["", "## Changed files", ""] + ["- " + p for p in report["changed"]]
    body += ["", "## Evidence limits", ""] + ["- " + p for p in report["limitations"]]
    if not run.authorization:
        body += ["", "Review the linked package, verification receipts, proposals and decisions before responding."]
    body.append("")
    files = {impl / "report.json": report, impl / "RETURN.md": "\n".join(body),
             impl / "catalog-proposed.json": proposed(run.m),
             impl / "decisions.json": dict(design=run.m["design_approval"], execution=data["decisions"],
                                          human=data.get("observations", {}), changes=data["changes"]),
             impl / "work.json": dict(units=run.m["units"], agents=data["attempts"],
                                      placements=run.m["placements"], history=s["history"]),
             proof / "reviews.json": dict(reviews=data["reviews"], advisory=data["notes"])}
    if held_report:
        files[impl / "design-holds.json"] = held_report
    if run.authorization:
        files[impl / "decisions.json"]["combined"] = run.authorization
    local = bindings()
    for r in data["evidence"]:
        if r["artifacts"]:
            evidence.verify(r, run.m["checks"], local)
        files[proof / (r["run"] + ".json")] = evidence.portable(r)
    manifest = {}

    def write(path, value):
        safe(path)
        name = path.relative_to(ROOT).as_posix()
        previous = data["managed"].get(name)
        require(not path.exists() or (previous and "100644:" + sha(path) == previous),
                "unowned output " + name)
        save(path, value, new=not previous)
        data["managed"][name] = "100644:" + sha(path)
        manifest[name] = sha(path)

    for p, v in files.items():
        write(p, v)
    record = dict(version=VERSION, project=s["project"], task=s["task"], synthetic=run.cfg["synthetic"],
                  phase=s["phase"], plan=s["plan"], candidate=s["candidate"], base=run.plan["base"],
                  package=digest(run.m), next=s["next"], files=dict(manifest))
    if run.authorization:
        record["reviewer"] = run.authorization["reviewer"]
    write(pointer, record)
    if run.authorization and s["phase"] in VERIFIED:
        data["returned"] = digest(record)
    if held_report and held:
        data["held_return"] = digest(record)
    run.transition(s["phase"], "Return generated " + stamp, s["next"])
    run.exact()
    print("Local return ready" if run.authorization else "Inspect before commit",
          pointer.relative_to(ROOT).as_posix(), digest(read(pointer)))


def reconcile(run, commit):
    clean()
    require(head() == commit and git("rev-parse", "HEAD^") ==
            run.data.get("published_head", run.plan["base"]), "expected one direct return commit")
    require(len(git("rev-list", "--parents", "-n", "1", commit).split()) == 2, "merge not allowed")
    require(run.data["managed"], "export the return package first")
    run.data["published_head"] = commit
    run.exact()
    if run.s["phase"] in TESTED:
        run.evidence()
    pointer = DOC / "State" / run.s["task"] / run.s["plan"] / "latest.json"
    require(read(pointer)["phase"] == run.s["phase"], "export current phase before publication")
    run.transition(run.s["phase"], "Return commit recorded " + commit, run.s["next"])


def publish(cfg, branch, commit, expected, run=None):
    clean()
    require(git("branch", "--show-current") == branch and head() == commit, "wrong branch or commit")
    require(not cfg["synthetic"], "synthetic publication disabled")
    if run:
        require(run.data.get("published_head") == commit, "reconcile local return commit first")
        run.exact()
        if run.s["phase"] in TESTED:
            run.evidence()
    else:
        snapshot()
    remote = cfg["remote"]
    require(git("remote", "get-url", remote) == git("remote", "get-url", "--push", remote),
            "separate push URL requires manual publishing")
    current = remote_head(cfg, branch)
    require(current == ("" if expected == "new" else expected), "remote moved, review again")
    if current:
        git("merge-base", "--is-ancestor", current, commit)
    if current != commit:
        git("push", "--no-follow-tags", "--recurse-submodules=no", remote, commit + ":refs/heads/" + branch)
    require(remote_head(cfg, branch) == commit, "publication not verified")
    print("Verified remote", branch, commit)


def adopt(run, candidate):
    run.phase("ACCEPTED")
    run.evidence()
    require(candidate == run.s["candidate"], "wrong catalog subject")
    target = proposed(run.m)
    save(RUN / "catalog-before.json", read(BH / "modules.json"))
    run.archive("")
    save(BH / "modules.json", target)
    print("Inspect and commit the accepted catalog separately", digest(target))


def inspect_return(cfg, pointer, commit):
    """Read a committed return through Git, independent of active state and checkout line endings."""
    import re
    from common import parse, relative
    from rules import task

    require(re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", commit), "full commit ID required")

    def body(name):
        return git("show", commit + ":" + relative(name), raw=True)

    p = parse(body(pointer))
    require(p["project"] == cfg["project"] and p["synthetic"] == cfg["synthetic"], "wrong project")
    suffix = p["task"] + "/" + p["plan"]
    require(pointer == "Docs/BH/State/" + suffix + "/latest.json", "pointer path mismatch")
    m = contract("milestone", parse(body("Docs/BH/Milestones/" + p["task"] + "/package.json")))
    require(digest(m) == p["package"] and task(m) == p["task"] and m["project"] == p["project"]
            and m["synthetic"] == p["synthetic"], "package identity mismatch")
    reports, receipts, reviews, decisions, holds = [], [], [], [], []
    for name, expected in p["files"].items():
        require(name.startswith(("Docs/BH/Implementation/" + suffix + "/",
                                 "Docs/BH/Verification/" + suffix + "/")), "unexpected return path")
        raw = body(name)
        require(digest(raw) == expected, "return file drift " + name)
        if name.endswith("/report.json"):
            reports.append(contract("report", parse(raw)))
        if name.endswith("/decisions.json"):
            decisions.append(parse(raw))
        if name.endswith("/design-holds.json"):
            holds.append(parse(raw))
        if name.endswith("/reviews.json"):
            reviews.append(parse(raw)["reviews"])
        if "/Verification/" in name and not name.endswith("/reviews.json"):
            receipts.append(contract("receipt", parse(raw)))
    require(len(reports) == 1, "exactly one report required")
    report = reports[0]
    require(all(p[k] == report[k] for k in ("project", "task", "plan", "candidate", "phase", "next")),
            "report subject mismatch")
    require(len(receipts) == len(report["runs"]) == len(set(report["runs"]))
            and {e["run"] for e in receipts} == set(report["runs"]), "missing or duplicate receipt")
    if holds:
        require(len(holds) == 1 and p["phase"] not in VERIFIED and holds[0]["design_holds"]
                and all(holds[0][k] == p[k] for k in ("project", "task", "plan", "candidate", "phase")),
                "inconsistent material design hold")
    require({e["id"] for e in report["criteria"]} == {c["id"] for c in m["criteria"]},
            "missing criterion")
    closed = p["phase"] == "ENGINEERING_COMPLETE"
    if closed:
        require(len(decisions) == 1 and not report["acceptance"] and not decisions[0]["human"]
                and p.get("reviewer") in ("isolated", "external"), "missing engineering authorization")
        grant = decisions[0]["combined"]
        require(grant["reviewer"] == p["reviewer"] and grant["publication"] == p["base"]
                and decisions[0]["design"] == m["design_approval"]
                and any(d["kind"] == "execution" and d["subject"] == p["plan"]
                        for d in decisions[0]["execution"]), "approval or review route mismatch")
        require(len(report["criteria"]) == len(m["criteria"]) and
                all(row["id"] == c["id"] and row["expected"] == c["expected"] and
                    row["status"] == ("HUMAN_PENDING" if c["kind"] == "human" else "PASS")
                    for row, c in zip(report["criteria"], m["criteria"])),
                "invalid engineering coverage or human claim")
    if p["phase"] in TESTED:
        require(report["runs"], "missing final run")
        last = next(e for e in receipts if e["run"] == report["runs"][-1])
        require(last["candidate"] == p["candidate"] and last["plan"] == p["plan"]
                and all(e["status"] == "PASS" for e in last["results"])
                and len(last["results"]) == len(m["checks"])
                and {e["id"] for e in last["results"]} == {c["id"] for c in m["checks"]},
                "incomplete final receipt")
        if closed:
            require(last["head"] == p["base"] and last["profile"] == m["profile"] and
                    all(e["id"] == c["id"] and e["criterion"] == c["criterion"] and
                        e["expected"] == e["observed"] == c["expect"] and e["exit"] == 0 and
                        e["count"] >= c["minimum"] for e, c in zip(last["results"], m["checks"])),
                    "verification does not match the approved checks")
        if p["phase"] != "REVIEW":
            require(len(reviews) == 1 and reviews[0] and digest(reviews[0][-1]) == report["review"],
                    "missing or altered review")
            paper = reviews[0][-1]
            verdict = contract("verdict", paper["verdict"])
            require(verdict["verdict"] == "PASS" and not verdict["findings"] and
                    set(verdict["criteria"]) == {c["id"] for c in m["criteria"]}, "incomplete final review")
            if closed:
                require(paper["independent"] is True and
                        (p["reviewer"] == "isolated") == ("provenance" in paper) and
                        not any(row.get("assessment", {}).get("design_changes") for row in reviews[0]),
                        "review route changed or design decisions still pending")
                if p["reviewer"] == "isolated":
                    require(paper["provenance"].get("assessment_version") == 2,
                            "closed engineering requires current design assessment")
                else:
                    require(paper["portable_receipt"] == digest(last)
                            and contract("decision", paper["decision"])["kind"] == "review",
                            "external assessment does not cover the final receipt")
            if p.get("reviewer") == "isolated" or "provenance" in paper:
                prior = set(reviews[0][-2]["units"]) if len(reviews[0]) > 1 else set()
                independent.verify_paper(paper, m, report["changed"], last, p["base"], prior)
            else:
                require(paper["decision"]["subject"] == p["candidate"] and
                        (not (m["review"] == "independent" or p.get("reviewer") == "external")
                         or paper["independent"] is True), "missing required independent review")
            if p["phase"] == "READY_FOR_HUMAN_REVIEW":
                pending = {c["id"] for c in m["criteria"] if c["kind"] == "human"}
                require({row["id"] for row in report["criteria"] if row["status"] == "HUMAN_PENDING"} == pending,
                        "human criteria require separate acceptance")
    print("Committed bundle matches pointer", p["phase"], p["candidate"], len(p["files"]), "files")

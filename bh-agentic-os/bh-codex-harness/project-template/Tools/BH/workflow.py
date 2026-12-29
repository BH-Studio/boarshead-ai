"""One active milestone per worktree. Decisions and evidence bind exact subjects."""
import time
import subprocess
import uuid
import efficiency
import evidence
import process_guard
import security
import meter
from datetime import datetime
from pathlib import Path
from common import (DOC, PROFILES, ROOT, RUN, VERSION, Stop, changed, clean, contract, digest,
                    git, head, now, read, relative, require, safe, save, sha, snapshot, under)
from rules import audit, index, location, projections, task, validate
from runners import agent, bindings, compact_context, execute, pinned

ACTIVE = RUN / "active.json"


def decision(kind, subject, by, source):
    return contract("decision", dict(kind=kind, subject=subject, actor=dict(by=by, source=source, at=now())))


def remote_head(cfg, branch):
    require(branch and not branch.startswith("-"), "named branch required")
    git("check-ref-format", "refs/heads/" + branch)
    output = git("ls-remote", "--heads", cfg["remote"], "refs/heads/" + branch)
    return output.split()[0] if output else ""


def prepare(cfg, package, **options):
    require(not ACTIVE.exists(), "archive the current task first")
    m = validate(read(package), cfg)
    policy = efficiency.select(m, **options)
    require(not m["blockers"], "resolve design blockers in ChatGPT")
    require(package.resolve() == location(m).resolve(), "import the exact canonical package first")
    for path, body in projections(m).items():
        require(path.read_text(encoding="utf8") == body, "knowledge projection drift")
    clean()
    branch = git("branch", "--show-current")
    base = head()
    if not cfg["synthetic"]:
        require(base == remote_head(cfg, branch), "publish and verify the game handoff before planning")
    files = snapshot()
    for p in [location(m), *projections(m), ROOT / ".bh/project.json", ROOT / ".bh/modules.json"]:
        require(p.relative_to(ROOT).as_posix() in files, "untracked knowledge or policy")
    local = bindings()
    security.enforce(m, local, files)
    for name in {c["runner"] for c in m["checks"]}:
        require(name in local, "bind required runner " + name)
        pinned(local[name])
        process_guard.validate(local[name])
        evidence.approve(local[name], m, files, cfg["protected"] + m["protected"])
    plan = dict(package=m, base=base, branch=branch, baseline=files, execution=policy,
                local=digest(local), config=cfg, version=VERSION)
    state = dict(version=VERSION, project=m["project"], task=task(m), phase="PLANNED",
                 plan=digest(plan), unit=0, fingerprint="", failures=0, candidate=digest(files),
                 receipt="", review="", approval="", acceptance="", next="Review execution plan", history=[])
    data = dict(plan=plan, state=state, checkpoint=files, managed={}, decisions=[], evidence=[],
                attempts=[], incidents=[], changes=[], reviews=[], notes=[], started="", prior="",
                calls=[], repairing=False)
    run = Session(data)
    run.transition("PLANNED", "Package and bindings frozen", "Approve exact plan " + state["plan"])
    print(m["objective"], "base", base, "package review", m["review"])
    print("Targets", m["targets"], "verification profile", m["profile"])
    efficiency.describe(policy)
    print("Automatic execution needs", len(m["units"]), "worker calls before repairs or optional review")
    for u in m["units"]:
        print(u["id"], u["task"], "paths", u["paths"], "checks", u["checks"])
    for c in m["checks"]:
        print(c["runner"], c["kind"], c["expect"])
    for p in m["placements"]:
        print(p["action"], p["module"]["id"], p["module"]["layer"], p["reason"])
    run.status()


class Session:
    def __init__(self, data=None):
        if data is None:
            sealed = read(safe(ACTIVE))
            data = sealed["data"]
            require(digest(data) == sealed["sha256"], "damaged state, inspect checkpoint")
        self.data = data
        self.seal = digest(data)
        self.s = contract("state", data["state"])
        self.plan = data["plan"]
        require(digest(self.plan) == self.s["plan"], "plan drift")
        self.cfg = self.plan["config"]
        self.m = self.plan["package"]
        self.units = self.m["units"]
        self.limits = self.cfg["limits"]
        self.policy = self.plan["execution"]

    def totals(self):
        return meter.summary(self.data["calls"], self.policy["budget_tokens"])

    def persist(self):
        self.seal = digest(self.data)
        save(ACTIVE, dict(data=self.data, sha256=self.seal))

    def transition(self, phase, event, next_step):
        self.s.update(phase=phase, next=next_step)
        self.s["history"].append(dict(at=now(), event=event, phase=phase))
        contract("state", self.s)
        self.persist()

    def status(self):
        print(self.s["task"], self.s["phase"], "unit", self.s["unit"], "of", len(self.units))
        print("plan", self.s["plan"], "candidate", self.s["candidate"])
        totals = self.totals()
        print(efficiency.brief(self.policy, totals))
        if reason := efficiency.blocked(self.policy, totals):
            print("Automatic calls stopped /", reason, "| manual work and verification remain available")
        print("next", self.s["next"])

    def phase(self, *allowed):
        require(self.s["phase"] in allowed, "invalid phase " + self.s["phase"])

    def remaining(self):
        if not self.data["started"]:
            return self.limits["max_minutes"] * 60
        elapsed = (datetime.fromisoformat(now()) - datetime.fromisoformat(self.data["started"])).total_seconds()
        require(0 <= elapsed < self.limits["max_minutes"] * 60, "execution time exhausted, pause for human resume")
        return self.limits["max_minutes"] * 60 - elapsed

    def view(self):
        require(read(safe(ACTIVE)).get("sha256") == self.seal, "control file changed during operation")
        require(self.plan["local"] == digest(bindings()), "local binding change, replan")
        require(git("branch", "--show-current") == self.plan["branch"], "branch drift")
        require(head() == self.plan["base"] or self.data.get("published_head") == head(), "checkout drift")
        files = snapshot()
        for k, v in self.data["managed"].items():
            require(files.pop(k, None) == v, "return file changed " + k)
        return files

    def exact(self):
        files = self.view()
        require(digest(files) == self.s["candidate"], "candidate changed, evidence stale")
        return files

    def scope(self):
        files = self.view()
        unit = self.s["unit"]
        allowed = self.units[unit]["paths"] if unit < len(self.units) else []
        for path in changed(self.data["checkpoint"], files):
            relative(path)
            require(any(under(path, r) for r in allowed), "outside current unit " + path)
            require(not any(under(path.casefold(), r.casefold()) for r in
                            self.cfg["protected"] + self.m["protected"]), "protected path " + path)
        paths = changed(self.plan["baseline"], files)
        audit(self.m, paths)
        security.check_paths(self.m, paths)
        return files

    def approve(self, plan, by, source):
        self.phase("PLANNED")
        self.exact()
        require(plan == self.s["plan"], "wrong plan subject")
        record = decision("execution", plan, by, source)
        self.data["decisions"].append(record)
        self.s["approval"] = digest(record)
        self.transition("APPROVED", "Execution authorized", "begin")

    def begin(self):
        self.phase("APPROVED")
        self.exact()
        require(any(digest(d) == self.s["approval"] and d["subject"] == self.s["plan"]
                    for d in self.data["decisions"]), "execution approval missing")
        self.data["started"] = now()
        self.transition("EXECUTING", "Work started", self.units[0]["id"])

    def pause(self):
        self.phase("APPROVED", "EXECUTING", "VERIFYING", "FAILED", "REVIEW")
        files = self.scope() if self.s["phase"] in ("EXECUTING", "VERIFYING") else self.exact()
        self.s["candidate"] = digest(files)
        self.data["prior"] = self.s["phase"]
        self.transition("PAUSED", "Checkpoint saved", "resume with source")

    def resume(self, by, source):
        self.phase("PAUSED", "VERIFYING")
        self.exact()
        prior = self.data["prior"] if self.s["phase"] == "PAUSED" else "VERIFYING"
        self.data["decisions"].append(decision("resume", self.s["candidate"], by, source))
        self.data["started"] = now()
        if prior == "VERIFYING":
            self.s["receipt"] = ""
            prior = "EXECUTING"
        self.transition(prior, "Human resumed checkpoint", "Inspect unit and run fresh checks")

    def fail(self, fingerprint, why, hard=False):
        prior = self.data["incidents"]
        self.s.update(failures=len(prior) + 1, fingerprint=digest(fingerprint), receipt="", review="")
        if self.s["fingerprint"] in prior or self.s["failures"] > self.limits["repairs"]:
            hard = True
        prior.append(self.s["fingerprint"])
        self.transition("BLOCKED" if hard else "FAILED", why,
                        "Return blocker for human review" if hard else "Inspect failure and repair within scope")
        raise Stop(why + " / " + self.s["phase"])

    def repair(self):
        self.phase("FAILED")
        self.exact()
        self.remaining()
        require(self.s["failures"] <= self.limits["repairs"], "budget exhausted")
        if self.s["unit"] == len(self.units):
            self.s["unit"] = 0
            self.data["checkpoint"] = self.view()
        self.data["repairing"] = True
        self.transition("EXECUTING", "Bounded repair", self.units[self.s["unit"]]["id"])

    def verify(self, profile=None):
        self.phase("EXECUTING")
        start = self.scope()
        self.s.update(candidate=digest(start), receipt="", review="")
        final = self.s["unit"] == len(self.units)
        if profile:
            wanted = [c["id"] for c in self.m["checks"] if PROFILES.index(c["profile"]) <= PROFILES.index(profile)]
            require(wanted, "no checks in profile")
        elif final:
            require(changed(self.plan["baseline"], start), "empty implementation")
            wanted = list(index(self.m["checks"]))
        else:
            wanted = self.units[self.s["unit"]]["checks"]
        selected = profile or self.m["profile"]
        deadline = time.monotonic() + self.remaining()
        self.transition("VERIFYING", "Fresh " + selected + " run", "resume if interrupted")
        try:
            r = execute(self.s, self.m, wanted, selected, deadline)
            self.data["evidence"].append(r)
            self.exact()
        except (ValueError, OSError, KeyError, TypeError, RecursionError, subprocess.SubprocessError) as exc:
            self.fail(["verification", type(exc).__name__, self.m["targets"]],
                      "Verification infrastructure or candidate changed. Inspect the private run", True)
        for entry in r["results"]:
            print(entry["id"], entry["status"], entry["detail"])
        bad = [e for e in r["results"] if e["status"] != "PASS"]
        if bad:
            self.fail([(e["id"], e["status"], e["detail"], e["observed"], e["exit"]) for e in bad],
                      "Failed checks " + ", ".join(e["id"] for e in bad),
                      any(e["status"] in {"ERROR", "BLOCKED"} and e["detail"] != "prerequisite did not pass" for e in bad))
        if profile:
            self.transition("EXECUTING", "Diagnostic pass only", "verify without a profile to advance")
        elif final:
            self.s["receipt"] = digest(r)
            self.transition("REVIEW", "Full closure passed", "Review candidate " + self.s["candidate"])
        else:
            self.data["checkpoint"] = start
            self.data["repairing"] = False
            self.s["unit"] += 1
            next_step = self.units[self.s["unit"]]["id"] if self.s["unit"] < len(self.units) else "verify final closure"
            self.transition("EXECUTING", "Unit verified", next_step)

    def evidence(self):
        self.exact()
        r = self.data["evidence"][-1]
        require(digest(r) == self.s["receipt"] and r["candidate"] == self.s["candidate"]
                and r["plan"] == self.s["plan"], "stale receipt")
        require([e["id"] for e in r["results"]] == [c["id"] for c in self.m["checks"]]
                and all(e["status"] == "PASS" for e in r["results"]), "incomplete coverage")
        local = bindings()
        for c in self.m["checks"]:
            pinned(local[c["runner"]])
        evidence.verify(r, self.m["checks"], local)
        return r

    def review(self, verdict, candidate, by, source, independent=False):
        self.phase("REVIEW")
        self.evidence()
        require(candidate == self.s["candidate"], "wrong review subject")
        contract("verdict", verdict)
        require(set(verdict["criteria"]) == set(index(self.m["criteria"])), "incomplete review")
        require(independent or self.policy["review"] == "advisory", "separate independent assessment required")
        if independent:
            require(by.casefold() not in {"codex", "self", "worker"}, "identify separate reviewer")
        d = decision("review", candidate, by, source)
        paper = dict(decision=d, independent=independent, verdict=verdict, receipt=self.s["receipt"])
        self.data["reviews"].append(paper)
        if verdict["verdict"] != "PASS" or verdict["findings"]:
            self.fail(verdict, "Review unresolved", verdict["verdict"] == "BLOCKED")
        self.s["review"] = digest(paper)
        self.transition("READY_FOR_HUMAN_REVIEW", "Review recorded", "Return to ChatGPT and request human disposition")

    def accept(self, candidate, by, source, observations):
        self.phase("READY_FOR_HUMAN_REVIEW")
        self.evidence()
        require(candidate == self.s["candidate"] and digest(self.data["reviews"][-1]) == self.s["review"],
                "acceptance subject mismatch")
        pending = {c["id"] for c in self.m["criteria"] if c["kind"] == "human"}
        require(isinstance(observations, dict) and set(observations) == pending and
                all(isinstance(v, str) and v.strip() for v in observations.values()), "human evidence required")
        row = decision("acceptance", candidate, by, source)
        self.data["decisions"].append(row)
        self.data["observations"] = observations
        self.s["acceptance"] = digest([row, self.s["review"], observations])
        self.transition("ACCEPTED", "Human acceptance recorded", "Return acceptance and reconcile catalog")

    def change(self, record):
        self.phase("APPROVED", "EXECUTING", "FAILED", "BLOCKED", "REVIEW", "READY_FOR_HUMAN_REVIEW")
        contract("change", record)
        require(all(record[k] == self.s[k] for k in ("project", "task", "plan"))
                and set(record["criteria"]) <= index(self.m["criteria"]).keys(), "wrong proposal subject")
        if self.s["phase"] == "EXECUTING":
            self.s["candidate"] = digest(self.scope())
        self.data["changes"].append(record)
        self.transition("BLOCKED", "Design proposal, no authorization", "Send proposal to ChatGPT for a new revision")

    def auto(self, review=False):
        self.phase("APPROVED", "EXECUTING", "REVIEW")
        if self.s["phase"] == "APPROVED":
            self.begin()
        while self.s["phase"] == "EXECUTING":
            self.scope()
            if self.s["unit"] < len(self.units):
                u = self.units[self.s["unit"]]
                context = compact_context(self.plan["base"],
                                          self.data["evidence"][-1] if self.data["evidence"] else None,
                                          self.data["reviews"][-1] if self.data["reviews"] else None)
                reply = self.invoke("worker", u, context)
                self.s["candidate"] = digest(self.scope())
                self.data["attempts"].append(reply)
                if reply["outcome"] != "IMPLEMENTED":
                    self.fail(reply, reply["outcome"] + " see worker record", True)
            try:
                self.verify()
            except Stop:
                if self.s["phase"] != "FAILED":
                    raise
                self.repair()
        if review and self.s["phase"] == "REVIEW":
            r = self.evidence()
            verdict = self.invoke("verdict", {}, compact_context(self.plan["base"], r))
            self.evidence()
            self.data["notes"].append(verdict)
            if self.policy["review"] == "independent":
                self.transition("REVIEW", "Advisory read-only verdict recorded", "Obtain independent assessment")
                print(verdict)
            else:
                self.review(verdict, self.s["candidate"], "Codex", "separate read-only exec")

    def invoke(self, kind, unit, context):
        before = self.totals()
        reason = efficiency.blocked(self.policy, before)
        require(not reason, reason + ". No call launched. Inspect usage and status, then continue manually or replan.")
        require("codex" in bindings(), "bind codex before planning automatic work, or continue manually")
        seconds = min(self.remaining(), self.limits["agent_seconds"])
        route = self.policy[kind]
        entry = dict(id=uuid.uuid4().hex, at=now(), role=kind, unit=unit.get("id", "@review"),
                     model=route["model"], effort=route["effort"], repair=self.data["repairing"],
                     status="pending", duration_ms=0, usage=None)
        folder = safe(RUN / "agents" / entry["id"])
        self.data["calls"].append(entry)
        self.persist()  # Reserve the slot before launching. Interruptions never restore a spent slot.
        failure = "interrupted"
        start = time.monotonic()
        try:
            response = agent(kind, self.m, unit, context, seconds, policy=self.policy, folder=folder)
        except (OSError, ValueError, subprocess.SubprocessError, KeyboardInterrupt) as exc:
            failure = type(exc).__name__
        else:
            failure = None
        finally:
            sealed = read(safe(ACTIVE))
            require(sealed["sha256"] == self.seal == digest(sealed["data"]), "control state changed during agent execution")
            entry["duration_ms"] = int((time.monotonic() - start) * 1000)
            entry["usage"] = meter.parse_events(safe(folder / "stdout"))
            entry["status"] = "failed" if failure else "completed"
            self.persist()
            efficiency.notices(before, self.totals(), self.policy)
        if failure:
            if kind == "verdict":
                self.evidence()
                self.transition("REVIEW", "Advisory session failed / " + failure, "Supply a separate verdict")
                raise Stop("Advisory session failed. Verification retained. Inspect usage and submit a review.")
            self.s["candidate"] = digest(self.scope())
            self.fail([kind, failure], "Agent stopped " + failure, True)
        return response

    def archive(self, cancel_reason):
        if cancel_reason:
            require(self.s["phase"] != "ACCEPTED", "already accepted")
            self.transition("CANCELLED", cancel_reason, "Inspect remaining files before replanning")
        self.phase("CANCELLED", "ACCEPTED", "BLOCKED")
        path = safe(RUN / "archive" / (self.s["plan"] + "-" + sha(ACTIVE)[:16] + ".json"))
        save(path, read(ACTIVE), new=True)
        ACTIVE.unlink()
        print("Archived locally", path.name)

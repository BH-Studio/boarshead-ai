"""One active milestone per worktree. Decisions and evidence bind exact subjects."""
import time
import subprocess
import uuid
import efficiency
import evidence
import process_guard
import security
import meter
import independent
from datetime import datetime
from pathlib import Path
from common import (DOC, PROFILES, ROOT, RUN, VERSION, Stop, changed, clean, contract, digest,
                    git, head, intersect, now, read, relative, require, safe, save, sha, snapshot, under)
from rules import audit, index, location, projections, task, validate
from runners import agent, bindings, compact_context, execute, pinned

ACTIVE = RUN / "active.json"
PROGRESS = RUN / "progress.json"


def progress():
    """A read-only diagnostic. Never use this projection to authorize or resume work."""
    sealed = read(safe(PROGRESS))
    require(digest(sealed["data"]) == sealed["sha256"], "damaged progress snapshot")
    return sealed["data"]


def decision(kind, subject, by, source):
    return contract("decision", dict(kind=kind, subject=subject, actor=dict(by=by, source=source, at=now())))


def remote_head(cfg, branch):
    require(branch and not branch.startswith("-"), "named branch required")
    git("check-ref-format", "refs/heads/" + branch)
    output = git("ls-remote", "--heads", cfg["remote"], "refs/heads/" + branch)
    return output.split()[0] if output else ""


def prepare(cfg, package, *, execution=None, authorization=None, **options):
    require(not ACTIVE.exists(), "archive the current task first")
    m = validate(read(package), cfg)
    require((execution is None) == (authorization is None), "missing combined execution policy or decision")
    policy = efficiency.select(m, **options) if execution is None else execution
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
    if authorization is not None:
        require(authorization["publication"] == base and authorization["reviewer"] in ("isolated", "external"),
                "authorization does not cover this published handoff or review route")
        require("codex" in local, "bind codex before planning autonomous work")
        pinned(local["codex"])
        plan["authorization"] = authorization
    state = dict(version=VERSION, project=m["project"], task=task(m), phase="PLANNED",
                 plan=digest(plan), unit=0, fingerprint="", failures=0, candidate=digest(files),
                 receipt="", review="", approval="", acceptance="", next="Review execution plan", history=[])
    data = dict(plan=plan, state=state, checkpoint=files, managed={}, decisions=[], evidence=[],
                attempts=[], incidents=[], changes=[], reviews=[], notes=[], started="", prior="",
                calls=[], repairing=False)
    run = Session(data)
    next_step = ("Apply the existing producer decision to the matching plan" if authorization else
                 "Approve exact plan " + state["plan"])
    run.transition("PLANNED", "Package and bindings frozen", next_step)
    print(m["objective"], "base", base, "package review", m["review"])
    print("Targets", m["targets"], "verification profile", m["profile"])
    efficiency.describe(policy)
    print("Automatic execution needs", len(m["units"]), "worker calls before repairs or review")
    for u in m["units"]:
        print(u["id"], u["task"], "paths", u["paths"], "checks", u["checks"])
    for c in m["checks"]:
        print(c["runner"], c["kind"], c["expect"])
    for p in m["placements"]:
        print(p["action"], p["module"]["id"], p["module"]["layer"], p["reason"])
    run.status()
    return run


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
        self.policy = self.plan["execution"]
        self.authorization = self.plan.get("authorization")
        self.limits = self.policy["limits"] if self.authorization else self.cfg["limits"]
        if self.authorization:
            require(all(self.limits[k] <= maximum for k, maximum in self.cfg["limits"].items()),
                    "execution limits exceed project policy")

    def totals(self):
        return meter.summary(self.data["calls"], self.policy["budget_tokens"])

    def persist(self):
        self.seal = digest(self.data)
        save(ACTIVE, dict(data=self.data, sha256=self.seal))
        if self.authorization:
            state = {k: self.s[k] for k in ("task", "project", "phase", "plan", "candidate", "unit", "next",
                                           "failures", "receipt", "review")}
            state.update(at=now(), units=len(self.units), usage=self.totals(), limits=self.limits,
                         max_calls=self.policy["max_calls"], returned=bool(self.data.get("returned")),
                         last_event=self.s["history"][-1]["event"],
                         design_holds=self.data.get("design_holds", []),
                         deferred_units=self.data.get("deferred_units", []),
                         held_return=bool(self.data.get("held_return")),
                         allowance=self.data.get("allowance", [None])[-1])
            save(PROGRESS, dict(data=state, sha256=digest(state)))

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
        require(0 <= elapsed < self.limits["max_minutes"] * 60,
                "cumulative execution time exhausted, preserve checkpoint" if self.authorization else
                "execution time exhausted, pause for human resume")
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
        if self.authorization:
            require((by, source) == (self.authorization["by"], self.authorization["source"]),
                    "execution must cite the combined producer decision")
        record = decision("execution", plan, by, source)
        self.data["decisions"].append(record)
        self.s["approval"] = digest(record)
        self.transition("APPROVED", "Execution authorized", "begin")

    def begin(self):
        self.phase("APPROVED")
        self.exact()
        require(any(digest(d) == self.s["approval"] and d["subject"] == self.s["plan"]
                    for d in self.data["decisions"]), "execution approval missing")
        if not self.authorization:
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
        if not self.authorization:
            self.data["started"] = now()
        elif self.data["started"]:
            self.remaining()
        if prior == "VERIFYING":
            self.s["receipt"] = ""
            if self.authorization:
                self.data["verify_only"] = True
            prior = "EXECUTING"
        self.transition(prior, "Human resumed checkpoint", "Inspect unit and run fresh checks")

    def fail(self, fingerprint, why, hard=False):
        prior = self.data["incidents"]
        self.s.update(failures=len(prior) + 1, fingerprint=digest(fingerprint), receipt="", review="")
        if self.s["fingerprint"] in prior or self.s["failures"] > self.limits["repairs"]:
            hard = True
            if self.authorization:
                why += " (repeated failure)" if self.s["fingerprint"] in prior else " (repair limit exhausted)"
        prior.append(self.s["fingerprint"])
        blocked = ("Inspect the failed checkpoint and restore missing prerequisites or evidence"
                   if self.authorization else "Return blocker for human review")
        self.transition("BLOCKED" if hard else "FAILED", why,
                        blocked if hard else "Inspect failure and repair within scope")
        raise Stop(why + " / " + self.s["phase"])

    def repair(self):
        self.phase("FAILED")
        self.exact()
        self.remaining()
        require(self.s["failures"] <= self.limits["repairs"], "budget exhausted")
        if self.authorization:
            self.data["repair_of"] = self.s["candidate"]
            self.data["replay"] = self.s["unit"] == len(self.units) or bool(self.data.get("replay"))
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
            if self.authorization:
                self.data["escalate_next"] = self._confirm_escalation(r, bad, wanted, selected, deadline)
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
            if not self.authorization or not self.data.get("replay"):
                self.data["repairing"] = False
            self.s["unit"] += 1
            next_step = self.units[self.s["unit"]]["id"] if self.s["unit"] < len(self.units) else "verify final closure"
            self.transition("EXECUTING", "Unit verified", next_step)

    def evidence(self):
        current = self.exact()
        r = self.data["evidence"][-1]
        require(digest(r) == self.s["receipt"] and r["candidate"] == self.s["candidate"]
                and r["plan"] == self.s["plan"], "stale receipt")
        require([e["id"] for e in r["results"]] == [c["id"] for c in self.m["checks"]]
                and all(e["status"] == "PASS" for e in r["results"]), "incomplete coverage")
        local = bindings()
        for c in self.m["checks"]:
            pinned(local[c["runner"]])
        evidence.verify(r, self.m["checks"], local)
        if self.authorization and self.s["phase"] in ("ENGINEERING_COMPLETE", "READY_FOR_HUMAN_REVIEW", "ACCEPTED"):
            require(not self.data.get("design_holds") and not self.data.get("deferred_units"),
                    "material design decisions remain open")
            paper = self.data["reviews"][-1]
            require(digest(paper) == self.s["review"] and paper["receipt"] == self.s["receipt"]
                    and paper["independent"] is True and paper["verdict"]["verdict"] == "PASS"
                    and not paper["verdict"]["findings"], "invalid final review")
            if self.authorization["reviewer"] == "isolated":
                independent.audit_calls(self)
                last = self.data["calls"][-1]
                require(last["id"] == paper["provenance"]["invocation"] and
                        last["proof"] == paper["provenance"]["proof"], "wrong final reviewer invocation")
                independent.verify_paper(paper, self.m, changed(self.plan["baseline"], current),
                                         evidence.portable(r), self.plan["base"], self._prior_ids(-2))
            else:
                require(paper["decision"]["subject"] == self.s["candidate"], "wrong external assessment")
                if "portable_receipt" in paper or self.s["phase"] == "ENGINEERING_COMPLETE":
                    require(paper["portable_receipt"] == digest(evidence.portable(r)), "external receipt drift")
        return r

    def review(self, verdict, candidate, by, source, independent=False):
        self.phase("REVIEW")
        if self.authorization:
            require(self.authorization["reviewer"] == "external" and independent,
                    "review must follow the frozen reviewer route")
        receipt = self.evidence()
        require(candidate == self.s["candidate"], "wrong review subject")
        contract("verdict", verdict)
        require(set(verdict["criteria"]) == set(index(self.m["criteria"])), "incomplete review")
        require(independent or self.policy["review"] == "advisory", "separate independent assessment required")
        if independent:
            require(by.casefold() not in {"codex", "self", "worker"}, "identify separate reviewer")
        d = decision("review", candidate, by, source)
        paper = dict(decision=d, independent=independent, verdict=verdict, receipt=self.s["receipt"])
        if self.authorization:
            paper["portable_receipt"] = digest(evidence.portable(receipt))
        self.data["reviews"].append(paper)
        if verdict["verdict"] != "PASS" or verdict["findings"]:
            self.fail(verdict, "Review unresolved", verdict["verdict"] == "BLOCKED")
        self.s["review"] = digest(paper)
        if self.authorization:
            self._complete("External engineering assessment passed")
        else:
            self.transition("READY_FOR_HUMAN_REVIEW", "Review recorded", "Return to ChatGPT and request human disposition")

    def accept(self, candidate, by, source, observations):
        self.phase("READY_FOR_HUMAN_REVIEW", "ENGINEERING_COMPLETE")
        self.evidence()
        require(not self.authorization or self.data.get("returned"), "complete the engineering return first")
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
        require(not self.authorization, "resume the combined decision with run --handoff")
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

    def _hold(self, reason, remedy, *, retry=False):
        self.data["prior"] = self.s["phase"]
        self.data["auto_resume"] = retry
        self.transition("PAUSED", reason, remedy)
        raise Stop(reason + ". " + remedy)

    def _allowance(self):
        import allowance
        self.remaining()
        item = bindings()["codex"]
        pinned(item)
        observation = allowance.check(item["exe"], self.policy, synthetic=self.cfg["synthetic"])
        history = self.data.setdefault("allowance", [])
        if observation["status"] in ("warn", "pause") and not any(
                row["status"] in ("warn", "pause") for row in history):
            print("WARNING", observation["reason"], "remaining", observation["remaining"], "percent",
                      "reset", observation["reset"], flush=True)
        if observation["status"] == "unavailable" and not any(row["status"] == "unavailable" for row in history):
            print("WARNING weekly allowance unknown. Fallback:", self.policy["reserve"])
        history.append(dict(observation, at=now()))
        if observation["pause"]:
            remedy = "Retry the same handoff when allowance is available"
            if self.data["started"]:
                remedy += " within the original deadline. An extension needs a new decision"
            self._hold(observation["reason"] or "weekly reserve reached", remedy, retry=True)

    def _confirm_escalation(self, receipt, bad, wanted, profile, deadline):
        """Reserve at most one Enhanced Max launch for a new, reproduced integration failure."""
        calls = self.data["calls"]
        failures = [e for e in bad if e["status"] == "FAIL"]
        checks = {c["id"]: c for c in self.m["checks"]}
        # A failed check spans systems only with explicit cross-unit or target dependencies.
        cross = any(checks[e["id"]]["after"] and (len(self.m["targets"]) > 1 or
                    any(dep in u["checks"] and e["id"] not in u["checks"]
                        for dep in checks[e["id"]]["after"] for u in self.units)) for e in failures)
        pattern = [(e["id"], e["status"], e["detail"], e["observed"], e["exit"]) for e in bad]
        if (not self.policy["escalation"] or not cross or not calls or not calls[-1]["repair"]
                or calls[-1]["effort"] != "xhigh" or any(c["escalated"] for c in calls)
                or self.s["failures"] >= self.limits["repairs"]
                or digest(pattern) in self.data["incidents"]
                or any(e["status"] != "FAIL" and e["detail"] != "prerequisite did not pass" for e in bad)):
            return False
        repeated = execute(self.s, self.m, wanted, profile, deadline)
        self.data["evidence"].append(repeated)
        self.exact()
        evidence.verify(receipt, self.m["checks"], bindings())
        evidence.verify(repeated, self.m["checks"], bindings())
        again = [(e["id"], e["status"], e["detail"], e["observed"], e["exit"])
                 for e in repeated["results"] if e["status"] != "PASS"]
        if again != pattern:
            self.fail(pattern, "Inconsistent integration result, inspect both receipts", True)
        return True

    def _prior_ids(self, offset=-1):
        reviews = self.data["reviews"]
        return set(reviews[offset]["units"]) if len(reviews) >= -offset else set()

    def _add_design_hold(self, source, item):
        # Findings from different sessions cannot silently cancel an earlier design question.
        holds = self.data.setdefault("design_holds", [])
        if not any(h["id"] == item["id"] and h["source"] == source for h in holds):
            holds.append(dict(item, source=source))

    def _defer_unit(self, unit, files, reason):
        self.data.setdefault("deferred_units", []).append(unit["id"])
        self.data["checkpoint"] = files
        self.s.update(unit=self.s["unit"] + 1, receipt="", review="")
        self.data["repairing"] = False
        self.data.pop("escalate_next", None)
        self.transition("EXECUTING", unit["id"] + " deferred / " + reason,
                        "Continue independent units, then report design decisions together")

    def _depends_on_hold(self, unit):
        held = set(self.data.get("deferred_units", ()))
        if not held:
            return False
        if held.intersection(unit["after"]):
            return True
        earlier = [u for u in self.units if u["id"] in held]
        if any(intersect(a, b) for u in earlier for a in u["paths"] for b in unit["paths"]):
            return True
        # Module dependencies can cross units without a direct scheduling edge.
        owned = {p["module"]["id"]: p["module"] for p in self.m["placements"]}
        unavailable = {name for u in earlier for name in u["modules"]
                       if any(under(path, root) for path in u["paths"] for root in owned[name]["roots"])}
        pending, visited = list(unit["modules"]), set()
        while pending:
            name = pending.pop()
            if name in unavailable:
                return True
            if name in owned and name not in visited:
                visited.add(name)
                pending.extend(owned[name]["depends"])
        # A check prerequisite can introduce a dependency even without a unit edge.
        blocked = {k for u in earlier for k in u["checks"]}
        for check in self.m["checks"]:
            if blocked.intersection(check["after"]):
                blocked.add(check["id"])
        return bool(blocked.intersection(unit["checks"]))

    def _design_return(self):
        from handoff import export
        self.exact()
        require(self.data.get("design_holds"), "missing material design decision")
        if self.s["phase"] != "BLOCKED":
            self.transition("BLOCKED", "Material design decisions pending",
                            "Review the consolidated design report with Designer. Engineering incomplete.")
        export(self)
        raise Stop("Material design decisions pending. See the local return for the combined report.")

    def _complete(self, event):
        if self.data.get("design_holds"):
            self._design_return()
        require(not self.data.get("deferred_units"), "cannot close with deferred units")
        self.transition("ENGINEERING_COMPLETE", event, "Engineering closed. No routine approval required.")

    def _machine_review(self):
        receipt = self.evidence()
        independent.audit_calls(self)
        packet = independent.packet(self, receipt)
        result = self.invoke("verdict", {}, {}, packet=packet)
        self.evidence()
        prior = self._prior_ids()
        verdict, mapped = independent.assess(result, self.m, prior, changed(self.plan["baseline"], self.exact()))
        paper = dict(independent=True, verdict=verdict, receipt=self.s["receipt"], assessment=result,
                     units=mapped, provenance=independent.provenance(self, receipt, packet))
        self.data["reviews"].append(paper)
        self.data.pop("unapplied")
        for item in result["design_changes"]:
            self._add_design_hold("review", item)
        if result["verdict"] == "DESIGN_HOLD":
            self._design_return()
        if verdict["verdict"] != "PASS":
            repeated = any(set(review["units"]).intersection(mapped) for review in self.data["reviews"][:-1])
            why = "Repeated unresolved finding" if repeated else "Independent review " + verdict["verdict"]
            self.fail(["review", sorted(mapped)], why, repeated or verdict["verdict"] == "BLOCKED")
        self.s["review"] = digest(paper)
        self._complete("Isolated Codex review passed")

    def _work(self):
        require(digest(self.scope()) == self.s["candidate"], "candidate changed since the last checkpoint")
        final = self.s["unit"] == len(self.units)
        if final and self.data.get("deferred_units"):
            self._design_return()
        if not final and not self.data.get("verify_only"):
            unit = self.units[self.s["unit"]]
            if self._depends_on_hold(unit):
                self._defer_unit(unit, self.exact(), "requires an unresolved unit or check")
                return
            context = compact_context(self.plan["base"],
                                      self.data["evidence"][-1] if self.data["evidence"] else None,
                                      self.data["reviews"][-1] if self.data["reviews"] else None)
            if self.data.get("design_holds"):
                context["deferred_design"] = self.data["design_holds"]
            reply = self.invoke("worker", unit, context)
            files = self.scope()
            self.s["candidate"] = digest(files)
            self.data["attempts"].append(reply)
            self.data.pop("unapplied")
            if reply["outcome"] == "DESIGN_CONFLICT":
                details = reply["limitations"]
                self._add_design_hold("worker", dict(id=unit["id"], detail=reply["summary"],
                    impact=details[0] if details else "Unit cannot satisfy the approved design.",
                    options=" ".join(details[1:]) or "Designer decision required before proceeding."))
                self._defer_unit(unit, files, "material design conflict")
                return
            if reply["outcome"] != "IMPLEMENTED":
                self.fail(reply, reply["outcome"] + " see worker record", True)
            self.data["verify_only"] = True
            self.persist()
        if (self.data["repairing"] and (final or not self.data["replay"])
                and self.s["candidate"] == self.data["repair_of"]):
            self.fail(["unchanged", self.s["candidate"]], "Repair left candidate unchanged", True)
        self.data.pop("verify_only", None)
        self.verify()

    def run_autonomous(self):
        """Continue a validated, published combined grant. One caller owns the lock throughout."""
        from handoff import export
        require(self.authorization and self.policy.get("autonomous"), "no combined execution grant")
        require(any(digest(d) == self.s["approval"] and d["subject"] == self.s["plan"]
                    and d["kind"] == "execution" for d in self.data["decisions"]), "execution approval missing")
        require(not self.totals()["pending"] and not self.data.get("unapplied"),
                "interrupted launch, verify child exit and reconcile private evidence before restarting")
        self.exact()
        if self.s["phase"] == "PAUSED" and self.data.pop("auto_resume", False):
            self.transition(self.data["prior"], "Retrying reserve checkpoint", "Recheck allowance before launch")
        if self.s["phase"] == "APPROVED":
            self.begin()
        if self.s["phase"] == "VERIFYING":
            self.data["verify_only"] = True
            self.transition("EXECUTING", "Interrupted check, discard partial results", "Run fresh verification")
        while self.s["phase"] in ("EXECUTING", "FAILED", "REVIEW"):
            phase = self.s["phase"]
            try:
                self.remaining()
                if phase == "FAILED":
                    self.repair()
                elif phase == "EXECUTING":
                    self._work()
                elif self.authorization["reviewer"] == "external":
                    self.evidence()
                    if self.s["history"][-1]["event"] != "External assessment required":
                        self.transition("REVIEW", "External assessment required",
                                        "Provide the separately attested independent review for this candidate")
                    raise Stop("External assessment required. Engineering incomplete.")
                else:
                    self._machine_review()
            except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError, RecursionError) as exc:
                if self.s["phase"] == "FAILED" and phase != "FAILED":
                    continue
                if self.s["phase"] in ("PAUSED", "BLOCKED") or (phase == "REVIEW" and
                        self.authorization["reviewer"] == "external"):
                    raise
                sealed = read(safe(ACTIVE))
                require(sealed["sha256"] == self.seal == digest(sealed["data"]), "control state drift")
                detail = str(exc) if isinstance(exc, Stop) else type(exc).__name__
                self.transition("BLOCKED", detail, "Inspect this checkpoint and reconcile the blocker before continuing")
                raise Stop(detail) from exc
        self.phase("ENGINEERING_COMPLETE", "READY_FOR_HUMAN_REVIEW", "ACCEPTED")
        if not self.data.get("returned") and self.s["phase"] in ("ENGINEERING_COMPLETE", "READY_FOR_HUMAN_REVIEW"):
            export(self)
        else:
            self.evidence()
        self.check_return()
        print("Engineering verified. Milestone closed locally. No routine approval required.")

    def check_return(self):
        require(self.data.get("returned"), "local return incomplete")
        pointer = DOC / "State" / self.s["task"] / self.s["plan"] / "latest.json"
        require(digest(read(safe(pointer))) == self.data["returned"], "local return pointer mismatch")

    def invoke(self, kind, unit, context, *, packet=None):
        before = self.totals()
        reason = (efficiency.reserve_calls(self.policy, before, len(self.units) - self.s["unit"])
                  if self.authorization else efficiency.blocked(self.policy, before))
        if self.authorization and reason:
            self._hold(reason, "Inspect usage and outstanding units before changing the approved terms")
        require(not reason, reason + ". No call launched. Inspect usage and status, then continue manually or replan.")
        require("codex" in bindings(), "bind codex before planning automatic work, or continue manually")
        if self.authorization:
            self._allowance()
            self.exact()
            # A pre-launch reserve hold costs no active time. Once the first call
            # is admitted the same deadline applies to every subsequent retry.
            if not self.data["started"]:
                require(not self.data["calls"], "missing original execution start")
                self.data["started"] = now()
        seconds = min(self.remaining(), self.limits["agent_seconds"])
        repairing = kind == "worker" and self.data["repairing"]
        escalate = bool(self.authorization and repairing and self.data.pop("escalate_next", False))
        route = efficiency.route(self.policy, kind, repairing, escalate)
        entry = dict(id=uuid.uuid4().hex, at=now(), role=kind, unit=unit.get("id", "@review"),
                     model=route["model"], effort=route["effort"], repair=repairing,
                     status="pending", duration_ms=0, usage=None)
        if self.authorization:
            entry.update(executable=bindings()["codex"]["sha256"], packet=digest(packet) if packet else "",
                         candidate=self.s["candidate"], escalated=escalate)
        folder = safe(RUN / "agents" / entry["id"])
        self.data["calls"].append(entry)
        self.persist()  # Reserve the slot before launching. Interruptions never restore a spent slot.
        failure = "interrupted"
        start = time.monotonic()
        try:
            response = agent(kind, self.m, unit, context, seconds, policy=self.policy, folder=folder,
                             route=route, packet=packet)
            if self.authorization:
                proof = independent.log_proof(folder, kind == "verdict")
                require(all(c.get("proof", {}).get("session") != proof["session"]
                            for c in self.data["calls"][:-1]), "reused Codex session")
                entry["proof"] = proof
        except (OSError, ValueError, KeyError, TypeError, RecursionError, subprocess.SubprocessError,
                KeyboardInterrupt) as exc:
            failure = str(exc) if isinstance(exc, Stop) else type(exc).__name__
        else:
            failure = None
        finally:
            sealed = read(safe(ACTIVE))
            require(sealed["sha256"] == self.seal == digest(sealed["data"]), "control state changed during agent execution")
            entry["duration_ms"] = int((time.monotonic() - start) * 1000)
            entry["usage"] = meter.parse_events(safe(folder / "stdout"))
            if self.authorization and not failure:
                if entry["usage"]["model"] not in (None, route["model"]):
                    failure = "observed model differs from approved route"
                elif not entry["usage"]["turns"]:
                    failure = "missing completion evidence"
            entry["status"] = "failed" if failure else "completed"
            if self.authorization:
                self.data["unapplied"] = entry["id"]
            self.persist()
            efficiency.notices(before, self.totals(), self.policy)
        if failure:
            if self.authorization:
                self.transition("BLOCKED", kind + " stopped / " + failure,
                                "Check the private launch record and candidate before any new run")
                raise Stop(kind + " stopped / " + failure)
            if kind == "verdict":
                self.evidence()
                self.transition("REVIEW", "Advisory session failed / " + failure, "Supply a separate verdict")
                raise Stop("Advisory session failed. Verification retained. Inspect usage and submit a review.")
            self.s["candidate"] = digest(self.scope())
            self.fail([kind, failure], "Agent stopped " + failure, True)
        return response

    def archive(self, cancel_reason):
        if self.s["phase"] == "ENGINEERING_COMPLETE":
            require(not cancel_reason, "verified engineering is already closed")
            self.evidence()
            self.check_return()
        if cancel_reason:
            require(self.s["phase"] != "ACCEPTED", "already accepted")
            self.transition("CANCELLED", cancel_reason, "Inspect remaining files before replanning")
        self.phase("CANCELLED", "ACCEPTED", "BLOCKED", "ENGINEERING_COMPLETE")
        path = safe(RUN / "archive" / (self.s["plan"] + "-" + sha(ACTIVE)[:16] + ".json"))
        save(path, read(ACTIVE), new=True)
        ACTIVE.unlink()
        if self.authorization:
            safe(PROGRESS).unlink(missing_ok=True)
        print("Archived locally", path.name)

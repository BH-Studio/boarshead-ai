"""Freeze role settings, bounded budgets and local usage reports. No account access."""
import json
import re
import sys
from datetime import datetime
from common import RUN, digest, read, require, safe
from meter import summary
from nakama_contract import selected as nakama_selected

MODES = ("economy", "standard", "enhanced", "release")
EFFORTS = ("low", "medium", "high", "xhigh", "max")
DEFAULT_MODEL = "gpt-6.2-sol"
ASTRA = "gpt-6.3-astra"
# Correction rounds, minutes active and seconds per call, before local clamping.
CEILINGS = {"economy": (1, 60, 1200), "standard": (2, 120, 1800),
            "enhanced": (3, 240, 2700), "release": (3, 360, 3600)}


def routes(mode, allow_max=True):
    """One source for the installer, planner and worker. No implicit fallbacks."""
    require(mode in MODES and type(allow_max) is bool, "invalid autonomous profile")
    require(mode != "release" or allow_max, "release requires Max review and correction")
    sol_medium = dict(model=DEFAULT_MODEL, effort="medium")
    sol_high = dict(model=DEFAULT_MODEL, effort="high")
    high = dict(model=ASTRA, effort="high")
    extra = dict(model=ASTRA, effort="xhigh")
    maximum = dict(model=ASTRA, effort="max")
    worker, correction = {"economy": (sol_medium, sol_high), "standard": (sol_high, high),
                          "enhanced": (high, extra), "release": (extra, maximum)}[mode]
    result = dict(worker=worker, repair=correction, verdict=correction.copy())
    if mode == "enhanced" and allow_max:
        result["escalation"] = maximum
    return result


def autonomous(package, limits, *, mode="enhanced", max_calls=None, budget_tokens=None,
               allow_max=True, reserve="strict", binding_timeout=None):
    """Derive the effective ceilings BEFORE approval. Leave legacy plans unchanged."""
    policy = select(package, mode=mode, max_calls=max_calls, budget_tokens=budget_tokens)
    require(reserve in ("strict", "local"), "choose strict or local allowance fallback")
    require(isinstance(limits, dict) and all(type(limits.get(k)) is int and limits[k] >= floor
            for k, floor in (("max_minutes", 1), ("agent_seconds", 1), ("repairs", 0))),
            "invalid local policy limits")
    require(binding_timeout is None or type(binding_timeout) is int and binding_timeout > 0,
            "invalid Codex binding timeout")
    count = len(package["units"])
    require(count, "no units to execute")
    repairs, minutes, seconds = CEILINGS[policy["mode"]]
    effective = dict(repairs=min(repairs, limits["repairs"]),
                     max_minutes=min(minutes, limits["max_minutes"]),
                     agent_seconds=min(seconds, limits["agent_seconds"], binding_timeout or seconds))
    full_replay = (count + 1) * (effective["repairs"] + 1)
    require(max_calls is None or max_calls >= count + 1, "reserve one launch per unit and one review")
    policy.update(routes(policy["mode"], allow_max))
    policy.setdefault("escalation", None)
    policy.update(limits=effective, max_calls=min(max_calls or full_replay, full_replay),
                  reserve=reserve, autonomous=True)
    return policy


def route(policy, role, repairing=False, escalate=False):
    require(role in ("worker", "verdict"), "unknown role")
    if escalate:
        require(repairing and role == "worker" and policy.get("escalation"),
                "Max escalation outside approved repair policy")
        return policy["escalation"]
    if repairing and role == "worker" and "repair" in policy:
        return policy["repair"]
    return policy[role]


def reserve_calls(policy, totals, remaining_units):
    """Return the blocking reason, counting the next unit and one final review."""
    require(type(remaining_units) is int and remaining_units >= 0, "invalid remaining unit count")
    reason = blocked(policy, totals)
    if not reason and policy["max_calls"] is not None and (
            totals["calls"] + remaining_units + 1 > policy["max_calls"]):
        return "insufficient calls to complete remaining units and reserve review"
    return reason


# A conservative routing hint, never a substitute for a producer's assessment.
SENSITIVE = re.compile(r"auth(?!or(?:s|ing)?(?:\.|/|$))|credential|login|session|password|secret|"
                       r"token|permiss|identit|secur|network|multiplayer|nakama|persist|"
                       r"savegame|storage|database|migration|wallet|payment|purchase|"
                       r"entitlement|inventory|reward|matchmak|server|replicat|transport", re.I)


def select(package, *, mode=None, model=DEFAULT_MODEL, review_model=None, effort=None,
           review_effort=None, budget_tokens=None, max_calls=None):
    for name, value in (("budget-tokens", budget_tokens), ("max-calls", max_calls)):
        require(value is None or type(value) is int and value > 0, name + " must be positive")
    for name in (model, review_model if review_model is not None else model):
        require(type(name) is str and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", name),
                "invalid model ID")
    reasons = sorted({p["module"]["layer"] for p in package["placements"]
                      if p["module"]["layer"] in ("framework", "server", "online")})
    if nakama_selected(package):
        reasons.append("Nakama")
    if any(SENSITIVE.search(path) for u in package["units"] for path in u["paths"]):
        reasons.append("sensitive path")
    if package["profile"] == "release":
        reasons.append("release profile")
        minimum = "release"
    else:
        minimum = "enhanced" if reasons else "economy"
    if mode is None:
        mode = "standard" if minimum == "economy" else minimum
    require(mode in MODES and MODES.index(mode) >= MODES.index(minimum),
            "mode requires at least " + minimum + " for " + ", ".join(reasons))
    require(mode != "release" or package["profile"] == "release",
            "release mode needs an approved release verification profile")
    strict = mode in ("enhanced", "release")
    review = "independent" if strict else package["review"]
    for setting in (effort, review_effort):
        require(setting is None or setting in EFFORTS, "unsupported reasoning effort")
    for target, setting in ((model, effort), (review_model or model, review_effort)):
        if setting in ("xhigh", "max"):
            require(target in (DEFAULT_MODEL, ASTRA), "unsupported model for elevated reasoning effort")
    return dict(mode=mode, reasons=reasons, review=review, budget_tokens=budget_tokens,
                max_calls=max_calls, speed="default",
                worker=dict(model=model, effort=effort or ("low" if mode == "economy" else "medium")),
                verdict=dict(model=review_model or model, effort=review_effort or ("high" if strict else "medium")))


def describe(policy):
    print("Mode", policy["mode"], "| review", policy["review"], "| Standard speed",
          "| routing", ", ".join(policy["reasons"]) or "ordinary")
    for key in ("worker", "repair", "escalation", "verdict"):
        if selected := policy.get(key):
            detail = "(optional advisory)" if key == "verdict" and not policy.get("autonomous") else ""
            print(key, selected["model"], selected["effort"], detail)
    print("Plan caps | tokens", policy["budget_tokens"] or "monitor only",
          "| calls", policy["max_calls"] or "monitor only")
    if policy.get("autonomous"):
        print("Effective limits", policy["limits"], "| weekly reserve 25% warning, 5% pause",
              "| telemetry fallback", policy["reserve"])


def blocked(policy, totals):
    limit, budget = policy["max_calls"], policy["budget_tokens"]
    if totals["pending"]:
        return "interrupted invocation"
    if limit is not None and totals["calls"] >= limit:
        return "call limit reached"
    if budget is not None:
        if totals["incomplete"]:
            return "incomplete token telemetry"
        if totals["total_tokens"] >= budget:
            return "token budget reached"
    return ""


def notices(before, after, policy):
    for level in sorted(set(after["warnings"]) - set(before["warnings"])):
        print(f"WARNING {level}% of plan token budget reached", file=sys.stderr)
    if after["incomplete"] > before["incomplete"]:
        print("WARNING incomplete usage. Totals count known tokens only.", file=sys.stderr)
    if reason := blocked(policy, after):
        print("No further automatic calls in this plan /", reason, file=sys.stderr)


def brief(policy, totals):
    cap = policy["budget_tokens"] or "uncapped"
    limit = policy["max_calls"] or "uncapped"
    note = " | partial usage" if totals["incomplete"] else ""
    return (f"{policy['mode']} | {policy['review']} | calls {totals['calls']}/{limit} | "
            f"known tokens {totals['total_tokens']}/{cap}{note}")


def report(data, archived=False):
    state = data["state"]
    record = dict(task=state["task"], plan=state["plan"], phase=state["phase"], archived=archived,
                  synthetic=data["plan"]["config"]["synthetic"])
    policy = data["plan"].get("execution")
    if not policy:
        return dict(record, metered=False)
    calls = data["calls"]
    totals = summary(calls, policy["budget_tokens"])
    accepted = state["phase"] == "ACCEPTED"
    count = len(data["plan"]["package"]["units"])
    average = (round(totals["total_tokens"] / count, 2)
               if accepted and not totals["incomplete"] and calls else None)
    if policy.get("autonomous"):
        record["allowance"] = data.get("allowance", [])
        record["allowance_note"] = ("Shared usage includes concurrent activity. Raw tokens do not "
                                    "measure subscription allowance or purchased credits.")
        record["pilot"] = _pilot(data, totals)
    return dict(record, metered=True, policy=policy, summary=totals, invocations=calls,
                units=count, tokens_per_accepted_unit=average,
                stop_reason=blocked(policy, totals) or None)


def _pilot(data, totals):
    """Comparable per-plan measurements, including blocked and paused attempts."""
    state = data["state"]
    history = state["history"]
    elapsed = None
    if data["started"] and history:
        start = datetime.fromisoformat(data["started"])
        end = datetime.fromisoformat(history[-1]["at"])
        elapsed = max(0, int((end - start).total_seconds()))
    reviews = data["reviews"]
    ids = [issue["id"] for row in reviews for issue in row.get("assessment", {}).get("findings", [])]
    full = {c["id"] for c in data["plan"]["package"]["checks"]}
    first = next((record["results"] for record in data["evidence"]
                  if {item["id"] for item in record["results"]} == full), None)
    verified = state["phase"] in ("READY_FOR_HUMAN_REVIEW", "ENGINEERING_COMPLETE", "ACCEPTED") and bool(state["review"])
    return dict(verified=verified, seconds_to_last_transition=elapsed,
                first_full_suite_pass=all(item["status"] == "PASS" for item in first) if first else None,
                first_review_pass=reviews[0]["verdict"]["verdict"] == "PASS" if reviews else None,
                review_rounds=len(reviews), distinct_findings=len(set(ids)),
                repeated_findings=len(ids) - len(set(ids)),
                pauses=sum(event["phase"] == "PAUSED" for event in history),
                failed_calls=sum(row["status"] == "failed" for row in data["calls"]),
                tokens_per_verified_milestone=totals["total_tokens"] if verified and not totals["incomplete"] else None)


def usage(active, history, as_json):
    rows = []
    if active:
        rows.append(report(active))
    if history:
        for path in sorted(safe(RUN / "archive").glob("*.json")):
            saved = read(safe(path))
            require(digest(saved["data"]) == saved["sha256"], "damaged plan archive " + path.name)
            rows.append(report(saved["data"], archived=True))
    else:
        require(rows, "no active plan. Use usage --history for archived runs")
    if as_json:
        print(json.dumps(dict(plans=rows), indent=2))
        return
    if not rows:
        print("No active or archived plans")
    for row in rows:
        print(row["task"], row["plan"][:12], row["phase"], "archived" if row["archived"] else "active",
              "synthetic" if row["synthetic"] else "game")
        if not row["metered"]:
            print("Usage unavailable for this earlier release")
            continue
        s = row["summary"]
        print(brief(row["policy"], s))
        print("input", s["input_tokens"], "(cached", s["cached_input_tokens"], ")",
              "output", s["output_tokens"], "(reasoning", s["reasoning_output_tokens"], ")",
              "repairs", s["repairs"], "agent ms", s["duration_ms"])
        for key, subtotal in s["by_unit"].items():
            print(" ", key, subtotal["calls"], "calls,", subtotal["total_tokens"], "known tokens")
        if row.get("allowance"):
            latest = row["allowance"][-1]
            print("Last allowance observation", latest["status"], latest["reason"])
            if latest["remaining"] is not None:
                print("Shared weekly remaining", latest["remaining"], "% | reset (Unix)", latest["reset"])
            print(row["allowance_note"])
        if "pilot" in row:
            print("Review rounds", row["pilot"]["review_rounds"],
                  "| findings", row["pilot"]["distinct_findings"],
                  "| repeated", row["pilot"]["repeated_findings"])
        if row["tokens_per_accepted_unit"] is not None:
            print("Tokens per accepted unit incl. overhead", row["tokens_per_accepted_unit"])
        if row["stop_reason"]:
            print("Automatic calls stopped /", row["stop_reason"])

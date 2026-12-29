"""Producer-selected execution policy and local usage reports. No account access."""
import json
import re
import sys
from common import RUN, digest, read, require, safe
from meter import summary
from nakama_contract import selected as nakama_selected

MODES = ("economy", "standard", "enhanced", "release")
EFFORTS = ("low", "medium", "high")
DEFAULT_MODEL = "gpt-6.2-sol"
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
    return dict(mode=mode, reasons=reasons, review=review, budget_tokens=budget_tokens,
                max_calls=max_calls, speed="default",
                worker=dict(model=model, effort=effort or ("low" if mode == "economy" else "medium")),
                verdict=dict(model=review_model or model, effort=review_effort or ("high" if strict else "medium")))


def describe(policy):
    print("Mode", policy["mode"], "| review", policy["review"], "| Standard speed",
          "| routing", ", ".join(policy["reasons"]) or "ordinary")
    for key in ("worker", "verdict"):
        route = policy[key]
        print(key, route["model"], route["effort"], "(optional advisory)" if key == "verdict" else "")
    print("Plan caps | tokens", policy["budget_tokens"] or "monitor only",
          "| calls", policy["max_calls"] or "monitor only")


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
    return dict(record, metered=True, policy=policy, summary=totals, invocations=calls,
                units=count, tokens_per_accepted_unit=average,
                stop_reason=blocked(policy, totals) or None)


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
        if row["tokens_per_accepted_unit"] is not None:
            print("Tokens per accepted unit incl. overhead", row["tokens_per_accepted_unit"])
        if row["stop_reason"]:
            print("Automatic calls stopped /", row["stop_reason"])

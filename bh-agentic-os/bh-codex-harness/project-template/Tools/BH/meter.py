"""Read local Codex JSONL without retaining messages, commands or tool output."""
import re
from collections import defaultdict

from common import parse, require


COUNTS = ("input_tokens", "output_tokens")
SUBSETS = {"cached_input_tokens": "input_tokens", "reasoning_output_tokens": "output_tokens"}
LINE_LIMIT = 16 * 1024 * 1024


def thread_id(path):
    """Validate a single fresh startup. Cross-invocation uniqueness belongs to the plan."""
    identity = None
    reported = set()
    try:
        with path.open("rb") as events:
            while raw := events.readline(LINE_LIMIT + 1):
                require(len(raw) <= LINE_LIMIT, "oversized Codex event")
                if not raw.strip():
                    continue
                event = parse(raw.decode("utf-8-sig"))
                require(isinstance(event, dict) and isinstance(event.get("type"), str), "invalid event")
                if event["type"] == "thread.started":
                    require(identity is None, "duplicate thread startup")
                    identity = event.get("thread_id")
                    require(isinstance(identity, str) and
                            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,199}", identity),
                            "missing Codex thread ID")
                elif event["type"].startswith("turn."):
                    require(identity is not None, "turn before Codex thread startup")
                if "thread_id" in event:
                    require(identity is not None and event["thread_id"] == identity, "mixed Codex threads")
                if event["type"] in ("thread.started", "turn.started", "turn.completed"):
                    model = event.get("model")
                    if model is not None:
                        require(isinstance(model, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", model),
                                "invalid model in Codex events")
                        reported.add(model)
    except (OSError, ValueError, RecursionError):
        require(False, "missing or invalid Codex thread identity")
    require(identity is not None, "missing Codex thread ID")
    require(len(reported) <= 1, "conflicting reported models in one Codex invocation")
    return identity


def parse_events(path):
    """Sum only turn.completed usage. Preserve known counts on a partial stream."""
    counts = dict.fromkeys((*COUNTS, *SUBSETS), 0)
    models, seen = set(), set()
    turns, reason = 0, ""
    pending = started = False
    try:
        with path.open("rb") as stream:
            while raw := stream.readline(LINE_LIMIT + 1):
                if len(raw) > LINE_LIMIT:
                    reason = reason or "oversized event"
                    while raw and not raw.endswith(b"\n"):
                        raw = stream.readline(LINE_LIMIT + 1)
                    continue
                if not raw.strip():
                    continue
                try:
                    event = parse(raw.decode("utf-8-sig"))
                    kind = event.get("type") if isinstance(event, dict) else None
                    require(isinstance(kind, str) and kind, "unknown event")
                except (ValueError, RecursionError):
                    reason = reason or "invalid event"
                    continue
                if kind in ("error", "turn.failed", "turn.cancelled", "turn.aborted"):
                    reason = reason or "failed stream"
                if kind not in ("thread.started", "turn.started", "turn.completed"):
                    continue
                model = event.get("model")
                if isinstance(model, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,99}", model):
                    models.add(model)
                if kind == "turn.started":
                    if pending:
                        reason = reason or "unfinished turn"
                    pending = started = True
                if kind != "turn.completed":
                    continue
                ident = event.get("turn_id")
                if (started and not pending) or (isinstance(ident, str) and ident in seen):
                    reason = reason or "duplicate completion"
                    continue
                if isinstance(ident, str):
                    seen.add(ident)
                pending = False
                turns += 1
                usage = event.get("usage")
                if not isinstance(usage, dict):
                    usage = {}
                for key in counts:
                    value = usage.get(key)
                    if key in SUBSETS and value is None:
                        counts[key] = None   # Absent breakdowns do not imply zero.
                    elif type(value) is not int or value < 0 or (
                            key in SUBSETS and (type(usage.get(SUBSETS[key])) is not int
                                                or value > usage[SUBSETS[key]])):
                        reason = reason or "invalid usage"
                        if key in SUBSETS:
                            counts[key] = None
                    elif counts[key] is not None:
                        counts[key] += value
    except OSError:
        reason = reason or "unreadable stream"
    if pending or not turns:
        reason = reason or "missing completion"
        for key in SUBSETS:
            counts[key] = None
    return dict(counts, turns=turns, complete=not reason, reason=reason,
                model=next(iter(models)) if len(models) == 1 else None)


def _totals(rows):
    uses = [record.get("usage") or {} for record in rows]
    totals = {k: sum(u.get(k, 0) for u in uses) for k in COUNTS}
    for key in SUBSETS:
        totals[key] = (sum(u[key] for u in uses)
                       if all(u.get(key) is not None for u in uses) else None)
    return dict(totals, total_tokens=totals["input_tokens"] + totals["output_tokens"],
                calls=len(rows), incomplete=sum(u.get("complete") is not True for u in uses),
                pending=sum(r.get("status") == "pending" for r in rows),
                repairs=sum(bool(r.get("repair")) for r in rows),
                duration_ms=sum(r.get("duration_ms") or 0 for r in rows))


def summary(records, budget):
    """The raw token budget counts cached input and reasoning output only once."""
    require(budget is None or (type(budget) is int and budget > 0), "invalid token budget")
    result = _totals(records)
    result["budget"] = budget
    result["warnings"] = [t for t in (70, 85, 95)
                          if budget is not None and result["total_tokens"] * 100 >= budget * t]
    for field in ("role", "unit"):
        groups = defaultdict(list)
        for record in records:
            groups[record[field]].append(record)
        result["by_" + field] = {k: _totals(v) for k, v in groups.items()}
    routes = defaultdict(list)
    for record in records:
        routes[(record.get("model"), record.get("effort"))].append(record)
    result["by_route"] = [dict(model=model, effort=effort, **_totals(group))
                          for (model, effort), group in routes.items()]
    return result

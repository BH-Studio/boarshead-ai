"""Read-only Codex qualification and reserve checks. No threads, turns or billing actions."""
import json
import os
import re
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from common import BH, DISTRIBUTION, Stop, now, parse, read, require, safe, sha

WEEK_MINUTES = 7 * 24 * 60
TIMEOUT = 15
MAX_LINE = 8 * 1024 * 1024
ROLES = ("worker", "repair", "escalation", "verdict")
EXEC_FLAGS = ("--ephemeral", "--json", "--sandbox", "--no-read-memories",
              "--ignore-user-config", "--output-schema", "--output-last-message", "--skip-git-repo-check")


class Unavailable(Exception):
    """The local server could not supply a usable observation."""


def _environment():
    omitted = {"OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL", "GITHUB_TOKEN",
               "GH_TOKEN", "BH_NAKAMA_TEST_KEY", "OPENAI_ORG_ID", "OPENAI_PROJECT_ID"}
    return {k: v for k, v in os.environ.items() if k.upper() not in omitted}


def _stdio(pipe, method):
    """Use only the documented JSONL handshake and two read methods. Discard raw data."""
    def send(payload):
        pipe.stdin.write((json.dumps(payload) + "\n").encode())
        pipe.stdin.flush()

    def request(number, name, params=None):
        payload = dict(method=name, id=number)
        if params is not None:
            payload["params"] = params
        send(payload)
        for _ in range(128):
            raw = pipe.stdout.readline(MAX_LINE + 1)
            if not raw or len(raw) > MAX_LINE or not raw.endswith(b"\n"):
                raise Unavailable
            try:
                reply = parse(raw.decode("utf-8-sig"))
            except (ValueError, RecursionError):
                raise Unavailable from None
            if not isinstance(reply, dict):
                raise Unavailable
            if "method" in reply and "id" not in reply:
                continue  # notification, never an approval request
            if type(reply.get("id")) is not int or reply["id"] != number or "method" in reply:
                raise Unavailable
            if "error" in reply:
                error = reply["error"]
                if isinstance(error, dict) and error.get("code") in (-32601, -32001):
                    raise Unavailable
                if name == "account/rateLimits/read":
                    raise Unavailable
                raise Stop("Codex denied " + name + ". Check the selected CLI and account permissions")
            if not isinstance(reply.get("result"), dict):
                raise Unavailable
            return reply["result"]
        raise Unavailable

    require(method in ("model/list", "account/rateLimits/read"), "unsupported account operation")
    request(1, "initialize", dict(clientInfo=dict(name="bh_harness", title="BH Harness",
                                                 version=DISTRIBUTION)))
    send(dict(method="initialized"))
    if method == "account/rateLimits/read":
        return request(2, method)
    rows = []
    params = dict(limit=100, includeHidden=False)
    for page in range(2, 12):
        result = request(page, method, params)
        require(isinstance(result.get("data"), list), "invalid Codex account catalog")
        rows.extend(result["data"])
        if not result.get("nextCursor"):
            return rows
        params["cursor"] = result["nextCursor"]
        require(isinstance(params["cursor"], str) and len(params["cursor"]) <= 4096,
                "invalid model continuation")
    raise Stop("incomplete Codex model catalog")


def _query(executable, method):
    """Start stdio in an empty directory. A single wall timer bounds even a partial line."""
    try:
        with tempfile.TemporaryDirectory() as directory, subprocess.Popen(
                [str(executable), "app-server", "--listen", "stdio://", "--forced-login-method", "chatgpt"],
                cwd=directory, env=_environment(), stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as pipe:
            timer = threading.Timer(TIMEOUT, pipe.kill)
            timer.start()
            try:
                return _stdio(pipe, method)
            finally:
                timer.cancel()
                timer.join()
                pipe.kill()
    except (OSError, subprocess.SubprocessError):
        raise Unavailable from None


def pairs(policy):
    """Ordered unique routes for the explicit installation smoke test."""
    return list(dict.fromkeys((policy[key]["model"], policy[key]["effort"])
                              for key in ROLES if policy.get(key)))


def validate_exec(help_text):
    for option in EXEC_FLAGS:
        require(option.encode() in help_text, "Codex exec lacks required " + option)


def supported(rows, routes, *, bundled=False):
    """Require each requested pair in the same catalog, including conditional Max."""
    require(isinstance(rows, list), "invalid Codex model list")
    level_key = "supported_reasoning_levels" if bundled else "supportedReasoningEfforts"
    field = "effort" if bundled else "reasoningEffort"
    for model, effort in pairs(routes):
        found = [row for row in rows if isinstance(row, dict) and
                 (row.get("slug") if bundled else row.get("model", row.get("id"))) == model
                 and (bundled or not row.get("hidden"))]
        require(len(found) == 1, "expected one available model " + model)
        levels = found[0].get(level_key)
        require(isinstance(levels, list) and
                effort in [v.get(field) if isinstance(v, dict) else v for v in levels],
                model + " lacks required reasoning level " + effort)


def _local(executable, *args):
    """Read a local capability, without exposing authentication output or logs."""
    with tempfile.TemporaryDirectory() as directory:
        try:
            result = subprocess.run([str(executable), *args], cwd=directory, timeout=TIMEOUT,
                                    stdin=subprocess.DEVNULL, env=_environment(), capture_output=True)
        except (OSError, subprocess.SubprocessError):
            raise Stop("unable to inspect Codex CLI " + args[0]) from None
    require(result.returncode == 0, "Codex " + args[0] + " unavailable. Check the pinned CLI and login")
    return result


def _probed(executable, policy):
    path = safe(BH / "install/managed.json")
    hint = ("model/list unavailable. Qualify selected routes with a separately approved installer "
            "--profile " + policy["mode"] + " --probe or restore model/list access")
    require(path.is_file(), hint)
    managed = read(path)
    receipt = managed.get("preflight") if isinstance(managed, dict) else None
    require(isinstance(receipt, dict) and receipt.get("mode") == "codex" and receipt.get("auth") == "chatgpt" and
            receipt.get("executable") == str(executable) and receipt.get("sha256") == sha(executable), hint)
    probe = receipt.get("probe")
    require(isinstance(probe, dict) and probe.get("complete") is True and
            isinstance(probe.get("routes"), list), hint)
    passed = {(row["model"], row["effort"]) for row in probe["routes"]
              if isinstance(row, dict) and row.get("complete") is True and
              isinstance(row.get("model"), str) and isinstance(row.get("effort"), str)
              and type(row.get("total_tokens")) is int and row["total_tokens"] > 0}
    require(set(pairs(policy)) <= passed, hint)


def qualify(executable, policy, *, synthetic=False):
    """Call only after pinning. A bundled list by itself never attests account access."""
    if synthetic:
        return "synthetic"
    executable = Path(executable)
    require(executable.is_absolute() and executable.name.lower() ==
            ("codex.exe" if os.name == "nt" else "codex"), "native Codex executable required")
    login = _local(executable, "login", "status")
    require(re.search(rb"(?im)^\s*logged in using chatgpt\b", login.stdout + b"\n" + login.stderr),
            "ChatGPT login required. API key authentication is outside this profile")
    validate_exec(_local(executable, "exec", "--help").stdout)
    try:
        rows = _query(executable, "model/list")
    except Unavailable:
        _probed(executable, policy)
        catalog = parse(_local(executable, "debug", "models", "--bundled").stdout)
        supported(catalog.get("models") if isinstance(catalog, dict) else catalog, policy, bundled=True)
        return "bundled + matching prior probes (current account access unconfirmed)"
    supported(rows, policy)
    return "model/list"


def _observation(status, reason, remaining=None, reset=None, *, pause=False):
    return dict(status=status, remaining=remaining, reset=reset, pause=pause, reason=reason, at=now())


def assess(result, policy):
    """Use only the Codex weekly bucket, never unrelated product limits or credits."""
    strict = policy.get("reserve") != "local"
    unavailable = _observation("unavailable", "weekly usage unavailable" +
                               (" / strict reserve" if strict else " / approved local caps only"),
                               pause=strict)
    if not isinstance(result, dict):
        return unavailable
    buckets = result.get("rateLimitsByLimitId")
    bucket = buckets.get("codex") if isinstance(buckets, dict) else None
    if bucket is None:
        bucket = result.get("rateLimits")
    if not isinstance(bucket, dict) or bucket.get("limitId") not in (None, "codex"):
        return unavailable
    if bucket.get("rateLimitReachedType"):
        return _observation("pause", "Codex reports a reached limit", pause=True)
    valid = []
    for name in ("primary", "secondary"):
        window = bucket.get(name)
        if not isinstance(window, dict) or window.get("windowDurationMins") != WEEK_MINUTES:
            continue
        used, reset = window.get("usedPercent"), window.get("resetsAt")
        if type(used) not in (int, float) or not 0 <= used <= 100:
            continue
        if type(reset) is not int or reset <= time.time():
            continue
        valid.append((100 - used, reset))
    if not valid:
        return unavailable
    remaining, reset = min(valid)
    if remaining <= 5:
        return _observation("pause", "weekly allowance at or below 5% remaining", remaining, reset, pause=True)
    if remaining <= 25:
        return _observation("warn", "weekly allowance at or below 25% remaining", remaining, reset)
    return _observation("ok", "shared weekly allowance", remaining, reset)


def check(executable, policy, *, synthetic=False):
    if synthetic:
        return _observation("ok", "synthetic run / no account access")
    try:
        return assess(_query(executable, "account/rateLimits/read"), policy)
    except Unavailable:
        return assess(None, policy)

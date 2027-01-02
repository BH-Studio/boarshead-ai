"""Codex compatibility checks for install.py only. Never installed in a game."""
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

MINIMUM = (0, 171, 0)
MODEL = "gpt-6.2-sol"
EFFORTS = ("low", "medium", "high")
PROMPT = "Respond with exactly MODEL_TEST_SUCCESS. Do not use tools or inspect files."


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def windows_desktop():
    """Best-effort discovery of the current user's desktop package. No admin or scanning."""
    local = os.environ.get("LOCALAPPDATA")
    if local:
        yield Path(local) / "Programs/Codex/resources/codex.exe"
        yield Path(local) / "OpenAI/Codex/bin/codex.exe"
    system = os.environ.get("SystemRoot")
    if not system:
        return
    ps = Path(system) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    script = ("[Console]::OutputEncoding=[Text.Encoding]::UTF8; "
              "Get-AppxPackage -Name 'OpenAI.Codex*' | Select-Object -ExpandProperty InstallLocation")
    try:
        result = subprocess.run([ps, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script],
                                capture_output=True, stdin=subprocess.DEVNULL, timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return
    if not result.returncode:
        for line in result.stdout.decode("utf-8-sig", "replace").splitlines():
            if line.strip() and Path(line.strip()).is_absolute():
                for name in ("app/resources/codex.exe", "resources/codex.exe"):
                    yield Path(line.strip()) / name


def discover():
    """List distinct native candidates. Never execute competing binaries to decide which wins."""
    found = []
    names = ("codex.exe",) if os.name == "nt" else ("codex",)
    paths = [Path(part.strip('"')) / name for part in os.get_exec_path()
             if part and Path(part.strip('"')).is_absolute() for name in names]
    if os.name == "nt":
        paths.extend(windows_desktop())
    for path in paths:
        try:
            if path.is_file() and os.access(path, os.X_OK):
                path = path.resolve(strict=True)
                if path not in found:
                    found.append(path)
        except (OSError, RuntimeError):
            continue
    return found


def choose(explicit):
    found = discover()
    if explicit is not None:
        path = Path(explicit)
        require(path.is_absolute(), "supply an absolute --codex path")
        path = path.resolve(strict=True)
    else:
        require(found, "no native Codex found. Supply --codex FULL_PATH or select --manual")
        require(len(found) == 1, "multiple Codex installations. Choose --codex FULL_PATH from "
                + " | ".join(str(p) for p in found))
        path = found[0]
    require(path.is_file() and os.access(path, os.X_OK) and
            path.name.lower() == ("codex.exe" if os.name == "nt" else "codex"),
            "choose the native codex executable (codex.exe on Windows), not a script shim")
    return path, [str(p) for p in found if p != path]


def invoke(exe, args, directory, *, live=False):
    env = os.environ.copy()
    for name in ("OPENAI_API_KEY", "CODEX_API_KEY", "OPENAI_BASE_URL", "GITHUB_TOKEN",
                 "GH_TOKEN", "BH_NAKAMA_TEST_KEY"):
        env.pop(name, None)
    label = " ".join(args[:2])
    try:
        result = subprocess.run([str(exe), *args], cwd=directory, env=env, capture_output=True,
                                stdin=subprocess.DEVNULL, timeout=120 if live else 30)
    except subprocess.TimeoutExpired:
        raise ValueError("Codex timed out during " + label + ". No retry.") from None
    # Never print CLI logs, auth details, transcripts or the model catalog.
    if result.returncode:
        reason = ""
        if b"model_not_in_accessible_catalog" in result.stdout + result.stderr:
            reason = " Service rejected the requested model for this account."
        elif args[0] == "login":
            reason = " Check ChatGPT login on this executable."
        elif args[0] == "debug":
            reason = " The CLI must support debug models --bundled."
        raise ValueError(f"Codex {label} failed (exit {result.returncode})." + reason)
    return result


def version_number(output):
    match = re.fullmatch(r"(?:codex(?:-cli)?\s+)?v?((\d+)\.(\d+)\.(\d+)(-[\w.-]+)?(?:\+[\w.-]+)?)",
                         output.strip(), re.I)
    require(match, "unrecognized Codex version output")
    numeric = tuple(map(int, match.group(2, 3, 4)))
    require(numeric > MINIMUM or (numeric == MINIMUM and not match.group(5)),
            f"Codex {match.group(1)} is below the BH minimum 0.171.0. Select a newer native --codex path")
    return match.group(1)


def _tools():
    """Use only the source distribution helpers verified by install.shared_checks()."""
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(__file__).resolve().parent / "project-template/Tools/BH"))
    try:
        import allowance
        import efficiency
        return allowance, efficiency
    finally:
        sys.path.pop(0)


def check_catalog(raw, routes=None):
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):
        raise ValueError("invalid Codex bundled catalog JSON") from None
    models = data.get("models") if isinstance(data, dict) else data
    require(isinstance(models, list), "invalid Codex bundled model list")
    if routes is not None:
        allowance, _ = _tools()
        return allowance.supported(models, routes, bundled=True)
    rows = [m for m in models if isinstance(m, dict) and m.get("slug") == MODEL]
    require(len(rows) == 1, "expected one " + MODEL + " in the bundled catalog")
    levels = rows[0].get("supported_reasoning_levels")
    require(isinstance(levels, list), "missing reasoning levels for " + MODEL)
    available = [x.get("effort") if isinstance(x, dict) else x for x in levels]
    missing = [name for name in EFFORTS if name not in available]
    require(not missing, MODEL + " lacks required reasoning levels " + ", ".join(missing))


def inspect(explicit, *, profile=None, allow_max=True):
    path, others = choose(explicit)
    sha = fingerprint(path)
    routes = None
    if profile is not None:
        allowance, efficiency = _tools()
        routes = efficiency.routes(profile, allow_max)
    with tempfile.TemporaryDirectory() as tmp:
        version = version_number(invoke(path, ["--version"], tmp).stdout.decode("utf8", "replace"))
        login = invoke(path, ["login", "status"], tmp)
        require(re.search(rb"(?im)^\s*logged in using chatgpt\b", login.stdout + b"\n" + login.stderr),
                "a ChatGPT login is required. API key authentication is outside this profile")
        check_catalog(invoke(path, ["debug", "models", "--bundled"], tmp).stdout, routes)
        if routes:
            allowance.validate_exec(invoke(path, ["exec", "--help"], tmp).stdout)
    require(fingerprint(path) == sha, "Codex changed during inspection. Preview again")
    receipt = dict(mode="codex", executable=str(path), version=version, sha256=sha,
                   auth="chatgpt", catalog="bundled", alternatives=others, probe=None)
    if routes:
        receipt.update(profile=profile, routes=routes, probe_calls=len(allowance.pairs(routes)),
                       model=routes["worker"]["model"],
                       efforts=list(dict.fromkeys(x["effort"] for x in routes.values())))
    else:
        receipt.update(model=MODEL, efforts=list(EFFORTS))
    return receipt


def probe(receipt):
    """Meter every distinct authorized pair. No retry, downgrade or synthetic success."""
    if "routes" not in receipt:
        return _probe_one(receipt, MODEL, "medium")
    allowance, efficiency = _tools()
    routes = receipt["routes"]
    require(routes == efficiency.routes(receipt["profile"], "escalation" in routes),
            "changed route selection")
    tested = []
    for model, effort in allowance.pairs(routes):
        try:
            result = _probe_one(receipt, model, effort)
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            spent = sum(row["total_tokens"] for row in tested)
            raise ValueError(f"Probe {len(tested)+1} stopped at {model} {effort}. "
                             f"{spent} prior known raw tokens. Failed attempt usage unknown. {exc}") from None
        tested.append(dict(result, model=model, effort=effort, reported_model=result["model"]))
    return dict(complete=True, routes=tested, calls=len(tested),
                total_tokens=sum(row["total_tokens"] for row in tested))


def _probe_one(receipt, model, effort):
    """One authorized inference in an empty repository, with no retry or fallback."""
    path = Path(receipt["executable"])
    require(fingerprint(path) == receipt["sha256"], "Codex changed before probe")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "empty"
        subprocess.run(["git", "init", "-q", str(work)], check=True, capture_output=True, timeout=20)
        answer = Path(tmp) / "answer.txt"
        args = ["exec", "--ephemeral", "--json", "--ignore-user-config", "--sandbox", "read-only",
                "--model", model, "-c", "model_reasoning_effort=" + json.dumps(effort), "-c", 'service_tier="default"',
                "-c", "features.multi_agent=false", "-c", "features.multi_agent_v2=false",
                "--output-last-message", str(answer), PROMPT]
        if "routes" in receipt:
            args.insert(-1, "--no-read-memories")
        reply = invoke(path, args, work, live=True)
        require(answer.is_file() and answer.read_bytes().strip() == b"MODEL_TEST_SUCCESS",
                "probe did not return the exact success marker")
        log = Path(tmp) / "events.jsonl"
        log.write_bytes(reply.stdout)
        # Reuse the release-verified event parser with bytecode disabled.
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(Path(__file__).resolve().parent / "project-template/Tools/BH"))
        try:
            from meter import parse_events
            usage = parse_events(log)
        finally:
            sys.path.pop(0)
        require(usage["complete"] and usage["turns"] == 1 and usage["input_tokens"] > 0
                and usage["output_tokens"] > 0, "probe requires one complete nonempty usage event")
        for raw in reply.stdout.splitlines():
            if not raw.strip():
                continue
            event = json.loads(raw)
            require(event.get("model") in (None, model), "unexpected model in probe events")
            if event["type"].startswith("item."):
                item = event.get("item")
                require(isinstance(item, dict) and item.get("type") in ("reasoning", "agent_message"),
                        "unexpected tool or action during probe")
        require(fingerprint(path) == receipt["sha256"], "Codex changed during probe")
        return dict(usage, total_tokens=usage["input_tokens"] + usage["output_tokens"])

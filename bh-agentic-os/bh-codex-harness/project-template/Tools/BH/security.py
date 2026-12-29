"""Optional producer-approved routes and bounded local policy observations."""
import ast
import os
import re
import sys
import warnings
from datetime import datetime
from pathlib import Path

from common import ROOT, RUN, Stop, digest, parse, relative, require, safe, save, sha, under

NAME = "SecurityPolicy"
SCRIPT = "Tools/BH/security.py"
POLICY = "Tools/Tests/Security/policy.json"
PASS = "security-policy-pass"
FINDINGS = frozenset({"PY-ASSERT", "PY-SYNTAX", "SECRET-LITERAL", "DEP-PIN",
                      "IMAGE-PIN", "IMAGE-USER", "IMAGE-FORMAT"})
GROUPS = {"python", "text", "requirements", "dockerfile"}
HINTS = {
    "identity": ("identity", "account", "user", "login", "auth", "session", "token"),
    "authorization": ("auth", "permission", "owner", "access", "role", "account"),
    "persistence": ("reward", "persist", "ledger", "inventory", "save", "storage", "database"),
    "authority": ("server", "authority", "multiplayer", "network", "online", "nakama"),
    "dependencies": ("dependenc", "vendor", "requirements", "package.", "lock", "dockerfile",
                     "containerfile", "pyproject", "thirdparty", "cargo.", "vcpkg", "conan"),
}


def infer(m, changed=()):
    paths = [p.casefold() for u in m["units"] for p in u["paths"]] + [p.casefold() for p in changed]
    risks = {risk for risk, terms in HINTS.items() if any(t in p for t in terms for p in paths)}
    layers = {p["module"]["layer"] for p in m["placements"]}
    if layers & {"online", "server"}:
        risks.update(("identity", "authorization", "authority"))
    return risks


def strings(items):
    return (type(items) is list and all(type(s) is str and s.strip() for s in items)
            and len({s.casefold() for s in items}) == len(items))


def source(name, limit):
    path = safe(ROOT / relative(name))
    require(path.is_file() and path.stat().st_nlink == 1, "expected ordinary input")
    with path.open("rb") as f:
        raw = f.read(limit + 1)
    require(0 < len(raw) <= limit and b"\0" not in raw, "invalid input")
    return raw


def policy(m):
    """Fail closed on malformed policy. Never interpolate producer text into errors."""
    try:
        raw = source(POLICY, 65536)
        p = parse(raw.decode("utf-8-sig"))
        require(type(p) is dict and set(p) == {"version", "project", "synthetic", "approval",
                "threat_model", "always", "routes", "files", "evidence"} and p["version"] == "security/1"
                and p["project"] == m["project"] and p["synthetic"] is m["synthetic"], "scope")
        for field, keys in (("approval", {"by", "source", "at"}),
                            ("threat_model", {"assets", "boundary", "abuse"})):
            row = p[field]
            require(type(row) is dict and set(row) == keys and all(
                isinstance(v, str) and 0 < len(v.strip()) <= 512 for v in row.values()), "record")
        require(datetime.fromisoformat(p["approval"]["at"]).tzinfo, "approval zone")
        require(strings(p["always"]) and set(p["always"]) <= HINTS.keys(), "domains")
        routes = p["routes"]
        require(type(routes) is dict and routes.keys() == HINTS.keys(), "routes")
        for domain, ids in routes.items():
            require(strings(ids) and all(re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", s)
                    and (s.casefold() != NAME.casefold() or
                         (s == NAME and domain == "dependencies")) for s in ids), "check IDs")
        evidence = p["evidence"]
        require(type(evidence) is dict and set(evidence) ==
                {s for ids in routes.values() for s in ids} - {NAME}, "evidence scope")
        for spec in evidence.values():
            require(type(spec) is dict and set(spec) == {"runner", "kind", "expect"}
                    and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", spec["runner"])
                    and spec["kind"] in ("junit", "observations", "output")
                    and spec["expect"] and strings(spec["expect"]), "evidence spec")
        files = p["files"]
        require(type(files) is dict and set(files) == GROUPS
                and all(strings(v) for v in files.values()), "file groups")
        names = [s for group in files.values() for s in group]
        require(strings(names) and 0 < len(names) <= 64, "scope size")
        for s in names:
            path = relative(s).casefold()
            require(not any(under(path, root) for root in (".bh", ".codex", ".agents", "secrets"))
                    and path != POLICY.casefold(), "private path")
            group = known_group(path)
            require(not group or s in files[group], "incorrect file group")
        return p, digest(raw)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        raise Stop("security policy missing, unsafe, unapproved or malformed") from None


def known_group(path):
    base = path.rsplit("/", 1)[-1]
    if base.startswith(("dockerfile", "containerfile")):
        return "dockerfile"
    if base.startswith("requirements") and base.endswith(".txt"):
        return "requirements"
    if base.endswith(".py"):
        return "python"
    return None


def evaluate(m, tracked=None, changed=()):
    risks = infer(m, changed)
    reserved = [c for c in m["checks"] if NAME.casefold() in
                (c["id"].casefold(), c["runner"].casefold())]
    try:
        path = safe(ROOT / POLICY)
        path.stat()
    except FileNotFoundError:
        require(not reserved, "SecurityPolicy requires a protected approved policy")
        return dict(active=False, risks=sorted(risks), required=[], files={},
                    protected=False, ready=False), None
    except (Stop, OSError):
        raise Stop("security policy inaccessible or linked") from None
    p, fingerprint = policy(m)
    files = p["files"]
    if tracked is not None:
        inputs = {s for names in files.values() for s in names}
        require({SCRIPT, POLICY} | inputs <= set(tracked), "untracked security policy, runner or target")
    risks.update(p["always"])
    if files["requirements"] or files["dockerfile"]:
        risks.add("dependencies")
    needed = {name for risk in risks for name in p["routes"][risk]}
    protected = any(under(POLICY, path) for path in m["protected"])
    complete = all(p["routes"][risk] for risk in risks)
    if NAME in needed and not files["requirements"] and not files["dockerfile"]:
        complete = False
    # Identifiable source and manifest paths cannot be silently downgraded to plain text.
    scope = {s for u in m["units"] for s in u["paths"]} | set(changed)
    for path in scope:
        group = known_group(path.casefold())
        if group and path not in files[group]:
            complete = False
        if not group and any(term in path.casefold() for term in HINTS["dependencies"]):
            if not set(p["routes"]["dependencies"]) - {NAME}:
                complete = False
    gate = reserved[0] if len(reserved) == 1 else None
    earlier = {c["id"]: c for c in m["checks"][:m["checks"].index(gate)]} if gate else {}
    for name in needed - {NAME}:
        if name not in earlier or any(earlier[name][k] != v for k, v in p["evidence"][name].items()):
            complete = False
    ready = bool(protected and complete and gate and gate["id"] == gate["runner"] == NAME
                 and gate["kind"] == "observations" and gate["expect"] == [PASS]
                 and gate["minimum"] == 1 and needed - {NAME} <= set(gate["after"]))
    return dict(active=True, risks=sorted(risks), required=sorted(needed | {NAME}),
                files={k: len(v) for k, v in files.items()}, protected=protected,
                ready=ready), fingerprint


def report(m):
    """No runner, binding inspection or target reads. Ready describes the package only."""
    return evaluate(m)[0]


def check_paths(m, paths):
    """Apply routes again to actual changes within broadly declared unit paths."""
    plan = evaluate(m, changed=paths)[0]
    require(not plan["active"] or plan["ready"], "security coverage missing for changed paths")


def enforce(m, bindings, files=None):
    plan, fingerprint = evaluate(m, files)
    if not plan["active"]:
        return False
    require(plan["ready"], "security coverage incomplete: check protection, routes, inputs and prerequisites")
    local = bindings() if callable(bindings) else bindings
    runner = local.get(NAME)
    require(runner and runner["name"] == NAME and Path(runner["exe"]) == Path(sys.executable).resolve()
            and runner["args"] == ["-B", SCRIPT], "use the built-in SecurityPolicy runner")
    inputs = {entry["path"]: entry["sha256"] for entry in runner["inputs"]}
    require(len(inputs) == len(runner["inputs"]) and inputs.get(POLICY) == fingerprint
            and inputs.get(SCRIPT) == sha(safe(ROOT / SCRIPT)), "pin the current security policy and runner")
    if files is not None:
        require(inputs.keys() <= set(files), "untracked security runner input")
    return True


# Deliberately narrow local checks. No commands, package resolution or external services.
LITERAL = re.compile(r"""(?i)\b(?:password|passwd|secret|api[_-]?key|access[_-]?token|token)\b["']?\s*[:=]\s*(?:["'][^"'\s]+|[a-z0-9_./+=-]{8,}\s*$)""")
PRIVATE_KEY = re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----")


def inspect(group, text):
    issues = set()
    lines = text.splitlines()
    require(text.strip() and len(lines) <= 20000 and all(len(line) <= 8192 for line in lines),
            "unsupported input")
    if any(LITERAL.search(line) or PRIVATE_KEY.search(line) for line in lines):
        issues.add("SECRET-LITERAL")
    if group == "python":
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                tree = ast.parse(text)
            if any(isinstance(node, ast.Assert) for node in ast.walk(tree)):
                issues.add("PY-ASSERT")
        except SyntaxError:
            issues.add("PY-SYNTAX")
    statements = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if group == "requirements":
        if not statements or not all(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]*==[0-9]+(?:\.[0-9]+)*",
                                               line) for line in statements):
            issues.add("DEP-PIN")
    if group == "dockerfile":
        # Only one stage, no continuation/parser directives or extra instructions.
        if len(statements) != 2 or any(re.match(r"(?i)^\s*#\s*(?:syntax|escape|check)\s*=", line)
                                       for line in lines):
            issues.add("IMAGE-FORMAT")
        if not statements or not re.fullmatch(r"FROM [A-Za-z0-9_./:-]+@sha256:[0-9a-f]{64}", statements[0]):
            issues.add("IMAGE-PIN")
        if len(statements) < 2 or not re.fullmatch(r"USER [1-9][0-9]{0,8}", statements[-1]):
            issues.add("IMAGE-USER")
    return issues


def scan():
    p, _ = policy(parse(source(".bh/project.json", 65536).decode("utf-8-sig")))
    issues = set()
    remaining = 4 * 1024 * 1024
    for group, names in p["files"].items():
        for name in names:
            raw = source(name, min(remaining, 1024 * 1024))
            remaining -= len(raw)
            issues.update(inspect(group, raw.decode("utf-8-sig")))
    return sorted(issues)


def main():
    try:
        directory = safe(Path(os.environ["BH_RUN"]))
        result = safe(Path(os.environ["BH_RESULT"]))
        require(directory.is_relative_to(RUN / "runs") and directory.is_dir()
                and result == directory / "result" and not result.exists(), "invalid result path")
        findings = scan()
    except (KeyError, OSError, ValueError, TypeError, OverflowError, RecursionError):
        return 2
    try:
        save(result, {"observations": findings or [PASS]}, new=True)
    except (ValueError, OSError):
        return 3
    return int(bool(findings))


if __name__ == "__main__":
    try:
        status = main()
    except Exception:
        status = 3  # Never echo source, exception text, or environment on runner failure.
    sys.exit(status)

"""Local data contracts, content inventory and repository safety checks."""
import hashlib
import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BH = ROOT / ".bh"
RUN = BH / "runtime"
DOC = ROOT / "Docs/BH"
VERSION = "1.0.0"  # Stable record format.
DISTRIBUTION = "1.6.1.4"
PROFILES = ("fast", "feature", "milestone", "release")


class Stop(ValueError):
    """A failed precondition. No implicit repair, reset or escalation."""


def require(ok, message):
    if not ok:
        raise Stop(message)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON field")
    return obj


def parse(raw):
    def invalid(token):
        raise Stop("nonfinite number " + token)
    return json.loads(raw, object_pairs_hook=unique, parse_constant=invalid)


def read(path):
    return parse(path.read_text(encoding="utf-8-sig"))


def digest(value):
    if not isinstance(value, bytes):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True,
                           separators=(",", ":"), allow_nan=False).encode()
    return hashlib.sha256(value).hexdigest()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def relative(name):
    require(isinstance(name, str) and name and len(name) <= 512, "bad path")
    for part in name.split("/"):
        require(re.fullmatch(r"[A-Za-z0-9_. -]+", part)
                and not part.endswith((".", " ")) and part == part.strip()
                and part.casefold() != ".git"
                and not re.fullmatch(r"(?i:con|prn|aux|nul|com[0-9]|lpt[0-9])(?:\..*)?", part),
                "unsafe or nonportable path " + name)
    return name


def safe(path):
    require(path.is_relative_to(ROOT), "path outside project")
    p = ROOT
    for part in path.relative_to(ROOT).parts:
        p = p / part
        require(not (p.is_symlink() or p.is_junction()), "linked path " + str(p))
    require(path.resolve().is_relative_to(ROOT), "escaped root")
    return path


def under(path, root):
    return path == root or path.startswith(root + "/")


def intersect(a, b):
    a, b = a.casefold(), b.casefold()
    return under(a, b) or under(b, a)


def save(path, value, *, new=False):
    safe(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    content = value if isinstance(value, str) else json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    with tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf8",
                                     delete=False, newline="\n") as f:
        f.write(content)
        f.flush()
        os.fsync(f.fileno())
    tmp = Path(f.name)
    try:
        if new:
            if os.name == "nt":
                os.rename(tmp, path)  # Windows rename fails if destination exists.
            else:
                os.link(tmp, path)
        else:
            os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def contract(kind, data):
    """Only the keywords used by bh.schema.json. Reject unsupported schema changes."""
    defs = read(safe(BH / "bh.schema.json"))["$defs"]

    def visit(s, v, loc):
        if "$ref" in s:
            return visit(defs[s["$ref"].split("/")[-1]], v, loc)
        require(not set(s).difference({"type", "enum", "minimum", "const", "items",
                "minLength", "pattern", "minItems", "additionalProperties", "required",
                "properties"}), "unsupported schema keyword at " + loc)
        if "const" in s:
            require(v == s["const"], loc + " incompatible constant/version")
        if "enum" in s:
            require(v in s["enum"], loc + " invalid choice")
        if "type" in s:
            typ = {dict: "object", list: "array", str: "string", bool: "boolean",
                   int: "integer", type(None): "null"}.get(type(v))
            require(typ in (s["type"] if isinstance(s["type"], list) else [s["type"]]),
                    loc + " wrong type")
        if isinstance(v, dict):
            require(set(v) == set(s["required"]), loc + " missing or unknown keys " +
                    str(set(v) ^ set(s["required"])))
            for k in v:
                visit(s["properties"][k], v[k], loc + "." + k)
        if isinstance(v, list):
            require(len(v) >= s.get("minItems", 0), loc + " too few entries")
            for i, item in enumerate(v):
                visit(s["items"], item, f"{loc}[{i}]")
        if isinstance(v, str):
            require(len(v.strip()) >= s.get("minLength", 0), loc + " empty")
            if "pattern" in s:
                require(re.fullmatch(s["pattern"], v), loc + " invalid format")
        if "minimum" in s and v is not None:
            require(v >= s["minimum"], loc + " below minimum")

    visit(defs[kind], data, kind)
    return data


def git(*args, raw=False):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, timeout=90,
                       env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    require(r.returncode == 0, "git " + args[0] + " failed, inspect locally")
    return r.stdout if raw else r.stdout.decode("utf-8").strip()


def head():
    return git("rev-parse", "--verify", "HEAD")


def clean():
    require(not git("status", "--porcelain=v1", "--untracked-files=all"),
            "commit or isolate changes in a clean game worktree first")


def snapshot():
    """All tracked and visible untracked files, with Git executable mode on the index."""
    mode = {}
    for row in git("ls-files", "--stage", "-z", raw=True).decode().split("\0"):
        if row:
            meta, path = row.split("\t", 1)
            m, _, stage = meta.split()
            require(stage == "0" and m in ("100644", "100755"), "unmerged, linked or nested " + path)
            mode[path] = m
    for path in git("ls-files", "--others", "--exclude-standard", "-z", raw=True).decode().split("\0"):
        if path:
            mode[path] = "100644"
    require(len(mode) == len({p.casefold() for p in mode}), "case collision in inventory")
    result = {}
    for name, m in mode.items():
        require(not any(under(name, p) for p in (".bh/runtime", ".bh/install",
                ".bh/local.json", ".bh/scratch")), "local control data in Git " + name)
        p = safe(ROOT / name)
        if p.exists():
            require(p.is_file(), "nested repo or directory " + name)
            if os.name != "nt":
                m = "100755" if p.stat().st_mode & 0o111 else "100644"
            result[name] = m + ":" + sha(p)
    return result


def changed(a, b):
    return sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))


def project():
    cfg = contract("project", read(safe(BH / "project.json")))
    require(cfg["project"] != "Unconfigured", "configure .bh/project.json")
    require(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", cfg["remote"]), "bad remote name")
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == ROOT, "wrong repository")
    return cfg


@contextmanager
def lock():
    safe(RUN).mkdir(exist_ok=True)
    path = safe(RUN / "lock")
    try:
        with path.open("x", encoding="utf8") as f:
            f.write(f"{os.getpid()} {now()}\n")
    except FileExistsError:
        raise Stop("another writer or interrupted run, inspect .bh/runtime/lock")
    try:
        yield
    finally:
        path.unlink(missing_ok=True)

"""Read a studio module snapshot without traversing checkouts or contacting Git."""
import re
from difflib import SequenceMatcher

from common import Stop, intersect, parse, relative, require
from rules import RESERVED, distinct, graph, index

MAX_BYTES = 1024 * 1024
NUMBER = r"(?:0|[1-9][0-9]{0,8})"


def check_id(value):
    require(isinstance(value, str) and re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,63}", value),
            "invalid project or module ID")
    return value


def check_pin(version, commit):
    require(isinstance(version, str) and re.fullmatch(rf"{NUMBER}\.{NUMBER}\.{NUMBER}", version),
            "expected a numeric major.minor.patch version")
    require(isinstance(commit, str) and re.fullmatch("[0-9a-f]{40}", commit) and commit != "0" * 40,
            "expected a full nonzero lowercase Git commit")


def _fields(record, names, label):
    require(isinstance(record, dict) and record.keys() == set(names.split()),
            "missing or unknown fields in " + label)


def _rows(data, key, maximum, minimum=0):
    values = data[key]
    require(isinstance(values, list) and minimum <= len(values) <= maximum, "invalid " + key + " list")
    return values


def _label(value):
    require(isinstance(value, str) and 1 <= len(value) <= 128 and value == value.strip()
            and value.isprintable(), "expected a short printable name or query")
    return value


def validate(data):
    """Verify the current versions and the graph. Older consumer pins remain visible."""
    modern = isinstance(data, dict) and data.get("version") == "1.1.0"
    _fields(data, "version repositories modules pins" + (" planned" if modern else ""), "registry")
    require(modern or data["version"] == "1.0.0", "unknown registry version")
    repos = _rows(data, "repositories", 256, 1)
    for repo in repos:
        _fields(repo, "id role repository", "repository")
        require(check_id(repo["id"]).casefold() != "unconfigured", "unconfigured project")
        require(repo["role"] in ("game", "framework"), "unknown repository role")
        name = repo["repository"]
        require(isinstance(name, str) and re.fullmatch(
            r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}", name)
            and not name.lower().endswith((".", ".git")), "expected repository owner/name")
    distinct([r["repository"] for r in repos], "repository name")
    by_id = index(repos)

    modules = _rows(data, "modules", 512)
    for m in modules:
        _fields(m, "id owner path layer capabilities version commit api depends targets", "module")
        check_id(m["id"])
        owner = check_id(m["owner"])
        require(owner in by_id and by_id[owner]["role"] == "framework", "expected framework owner")
        require(m["layer"] in ("framework", "module"), "unsupported shared layer")
        check_pin(m["version"], m["commit"])
        root = relative(m["path"])
        require(not any(intersect(root, r) for r in RESERVED), "reserved module root")
        require(relative(m["api"]).startswith(root + "/"), "API must be under module root")
        for value in _rows(m, "capabilities", 64, 1):
            _label(value)
        for dep in _rows(m, "depends", 64):
            check_id(dep)
        distinct([_label(t) for t in _rows(m, "targets", 64)], "target")
    # Reuse local layer, cycle, capability and ownership rules. Roots are unique
    # within their repository, while IDs and capabilities are studio-wide.
    shared = index(modules)
    graph({key: dict(m, roots=["Studio/" + m["owner"] + "/" + m["path"]])
           for key, m in shared.items()})

    if modern:
        plans = _rows(data, "planned", 512)
        for plan in plans:
            _fields(plan, "id owner path layer capabilities", "planned module")
            check_id(plan["id"])
            owner = check_id(plan["owner"])
            require(owner in by_id and by_id[owner]["role"] == "framework", "expected framework owner")
            require(plan["layer"] in ("framework", "module"), "unsupported planned layer")
            root = relative(plan["path"])
            require(not any(intersect(root, r) for r in RESERVED), "reserved planned root")
            for cap in _rows(plan, "capabilities", 64, 1):
                _label(cap)
        # Plans participate in ownership checks only. The earlier graph excludes
        # them so a real dependency or a game pin cannot resolve to a plan.
        combined = index(modules + plans)
        graph({key: dict(m, depends=[], roots=["Studio/" + m["owner"] + "/" + m["path"]])
               for key, m in combined.items()})

    seen = set()
    for pin in _rows(data, "pins", 4096):
        _fields(pin, "consumer module version commit", "pin")
        consumer, module = check_id(pin["consumer"]), check_id(pin["module"])
        require(consumer in by_id and by_id[consumer]["role"] == "game", "expected game consumer")
        require(module in shared, "unknown pinned module")
        require((consumer, module) not in seen, "duplicate consumer pin")
        seen.add((consumer, module))
        check_pin(pin["version"], pin["commit"])
    return data


def load(path):
    require(not path.is_symlink() and path.is_file(), "expected a regular registry snapshot")
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "registry exceeds 1 MiB")
    try:
        return validate(parse(raw.decode("utf-8-sig")))
    except RecursionError as exc:
        raise Stop("registry nested too deeply") from exc


def _score(query, label):
    label = label.casefold()
    if query == label:
        return 1.0
    if query in label:
        return 0.9
    return SequenceMatcher(None, query, label).ratio()


def search(data, query, local):
    """Return the best candidate per source and module in stable order."""
    needle = _label(query).casefold()
    graph(index(local))
    repositories = index(data["repositories"])
    candidates = []
    for source, modules in (("local", local), ("registry", data["modules"]), ("planned", data.get("planned", []))):
        for m in modules:
            score, cap = max((_score(needle, label), label) for label in m["capabilities"])
            row = dict(source=source, id=m["id"], layer=m["layer"],
                       capability=cap, matched_on="capability")
            by_name = _score(needle, m["id"])
            if by_name > score:
                row["matched_on"], score = "id", by_name
            if score < 0.55:
                continue
            if source != "planned":
                row["version"] = m["version"]
            if source == "planned":
                row.update(owner=m["owner"], repository=repositories[m["owner"]]["repository"],
                           path=m["path"], action="request creation", available=False)
            elif source == "registry":
                row.update(owner=m["owner"], repository=repositories[m["owner"]]["repository"],
                           path=m["path"], api=m["api"], commit=m["commit"], targets=m["targets"])
            else:
                row.update(public_contract=m["public_contract"])
            row.update(match="exact" if score == 1 else "approximate", score=round(score, 4))
            candidates.append(row)
    candidates.sort(key=lambda r: (-r["score"], r["source"], r["id"]))
    return dict(query=query, candidates=candidates, authority="recommendation only")


def impact(data, module_id):
    """Conservatively include games using any module downstream in today's graph."""
    modules = index(data["modules"])
    require(module_id not in index(data.get("planned", [])), "planned module has no published impact")
    require(check_id(module_id) in modules, "unknown module for impact")
    affected = {module_id}
    while True:
        extra = {k for k, m in modules.items() if affected.intersection(m["depends"])} - affected
        if not extra:
            break
        affected.update(extra)
    consumers = []
    for pin in data["pins"]:
        key = pin["module"]
        if key in affected:
            m = modules[key]
            current = all(m[k] == pin[k] for k in ("version", "commit"))
            consumers.append(dict(pin, status="current" if current else "drift",
                                  direct=key == module_id, current_version=m["version"],
                                  current_commit=m["commit"]))
    consumers.sort(key=lambda p: (p["consumer"], p["module"]))
    return dict(module=module_id, dependents=sorted(affected - {module_id}),
                consumers=consumers, authority="review current graph and actual consumer builds")

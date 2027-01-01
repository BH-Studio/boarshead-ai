"""Offline, producer-routed framework requests. Never operate on another checkout."""
import json
import re
from pathlib import Path

import registry
from identity import checkout
from common import (ROOT, RUN, clean, digest, git, head, parse, relative, require,
                    safe, save, under)
from rules import catalog, distinct, index

QUEUE = RUN / "coordination"
LIMIT = 128 * 1024
FORMAT = "1.0.0"


def commands(sub):
    for name, actions in (("registry", ("check", "search", "impact", "compare", "owner")),
                          ("fmr", ("request", "receive", "list", "show", "evidence", "deliver", "decline",
                                   "integrate", "reject", "propose"))):
        group = sub.add_parser(name, help="offline module discovery" if name == "registry"
                               else "private Framework Module Request exchange")
        options = group.add_subparsers(dest="action", required=True)
        for action in actions:
            p = options.add_parser(action, allow_abbrev=False)
            if name == "registry" or action in ("request", "receive", "propose"):
                p.add_argument("registry", type=Path)
            if action in ("impact", "search"):
                p.add_argument("query", metavar="MODULE" if action == "impact" else "CAPABILITY")
            if action == "compare":
                p.add_argument("copies", type=Path, nargs="+", metavar="SNAPSHOT")
            if action == "owner":
                p.add_argument("owner", metavar="PROJECT")
            if action in ("request", "receive"):
                p.add_argument("file", type=Path)
            if action == "receive":
                p.add_argument("--expect", required=True, help="sender's independently confirmed digest")
            if action in ("show", "evidence", "deliver", "decline", "integrate", "reject", "propose"):
                p.add_argument("id")
            if action in ("deliver", "decline", "integrate", "reject"):
                p.add_argument("--by", required=True)
                p.add_argument("--source", required=True, help="producer decision reference")
                if action in ("decline", "reject"):
                    p.add_argument("--reason", required=True)
                else:
                    p.add_argument("--evidence", required=True, help="committed test evidence path")
                    if action == "deliver":
                        p.add_argument("--version", required=True)
                        p.add_argument("--api", required=True)
                    else:
                        p.add_argument("--pin", required=True, help="committed game dependency JSON path")


def describe(snapshot):
    index_by_id = index(snapshot["modules"])
    return dict(sha256=digest(snapshot), repositories=len(snapshot["repositories"]),
                modules=len(snapshot["modules"]), planned=len(snapshot.get("planned", [])), pins=len(snapshot["pins"]),
                drift=[p for p in snapshot["pins"] if any(
                    p[k] != index_by_id[p["module"]][k] for k in ("version", "commit"))])


def fields(obj, names):
    require(isinstance(obj, dict) and obj.keys() == set(names.split()), "missing or unknown FMR fields")


def label(value, maximum=512):
    require(isinstance(value, str) and value.strip() == value and 0 < len(value) <= maximum
            and value.isprintable(), "expected bounded printable FMR text")


def read_record(path):
    require(path.is_file() and not path.is_symlink(), "regular FMR file required")
    with path.open("rb") as stream:
        raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT, "oversized FMR file")
    return parse(raw.decode("utf-8-sig"))


def location(key):
    require(isinstance(key, str) and re.fullmatch(r"FMR-[A-Z0-9][A-Z0-9_-]{0,58}", key),
            "expected FMR- followed by an uppercase request ID")
    return safe(QUEUE / (key + ".json"))


def validate_request(q, requester):
    fields(q, "id milestone owner module path layer targets kind priority capability interface "
           "requirements acceptance depends consumers")
    location(q["id"])
    for name in ("owner", "module"):
        registry.check_id(q[name])
    require(q["owner"] != requester and q["kind"] in ("create", "extend", "promote"),
            "expected distinct provider and create, extend or promote")
    require(q["priority"] in ("low", "normal", "high", "blocking"), "invalid priority")
    require(q["layer"] in ("framework", "module"), "unsupported framework layer")
    relative(q["path"])
    label(q["milestone"], 128)
    label(q["capability"], 128)
    label(q["interface"], 2048)
    for name in ("requirements", "acceptance", "targets", "depends", "consumers"):
        items = q[name]
        require(isinstance(items, list) and (0 if name == "depends" else 1) <= len(items) <= 32,
                "invalid request " + name)
        for item in items:
            if name in ("depends", "consumers"):
                registry.check_id(item)
            else:
                label(item)
        distinct(items, name)
    require(requester in q["consumers"], "requesting game must be an affected consumer")
    if q["kind"] == "promote":
        require(len(q["consumers"]) >= 2, "promotion needs two distinct consumers")


def checked_sha(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value), "invalid digest")


def validate_proof(value):
    fields(value, "path sha256")
    relative(value["path"])
    checked_sha(value["sha256"])


def pin(data):
    result = data["response"]
    return dict(module=data["request"]["module"], version=result["version"], commit=result["commit"])


def validate(data, cfg):
    fields(data, "version synthetic registry requester repositories base request prior response outcome")
    require(data["version"] == FORMAT and data["synthetic"] is cfg["synthetic"],
            "incompatible FMR version or fixture mode")
    checked_sha(data["registry"])
    game = registry.check_id(data["requester"])
    registry.check_pin("0.0.0", data["base"])
    q, prior, reply, outcome = (data[k] for k in ("request", "prior", "response", "outcome"))
    validate_request(q, game)
    require(cfg["project"] in (game, q["owner"]), "wrong project for request")
    require(isinstance(data["repositories"], dict) and
            data["repositories"].keys() == {game, q["owner"]}, "wrong repository mapping")
    if q["kind"] == "extend":
        fields(prior, "version commit")
        registry.check_pin(prior["version"], prior["commit"])
    else:
        require(prior is None, "unexpected previous version")
    for item, success, failure in ((reply, "delivered", "declined"), (outcome, "integrated", "rejected")):
        if item is None:
            continue
        require(isinstance(item, dict) and item.get("status") in (success, failure), "bad FMR transition")
        label(item.get("by"), 128)
        label(item.get("source"))
        if item["status"] == failure:
            fields(item, "status by source reason")
            label(item["reason"])
            continue
        delivery = success == "delivered"
        fields(item, "status by source commit evidence " + ("version api" if delivery else "pin"))
        registry.check_pin(item["version"] if delivery else "0.0.0", item["commit"])
        validate_proof(item["evidence"])
        ref = item["api" if delivery else "pin"]
        validate_proof(ref)
        require(ref["path"].casefold() != item["evidence"]["path"].casefold(),
                "provide separate test evidence")
        if delivery:
            require(under(ref["path"], q["path"]) and ref["path"] != q["path"],
                    "API outside requested module")
            if prior:
                require(tuple(map(int, item["version"].split("."))) >
                        tuple(map(int, prior["version"].split("."))) and item["commit"] != prior["commit"],
                        "extension needs a newer version and a different commit")
    require(outcome is None or (reply and reply["status"] == "delivered"),
            "integration requires delivery")


def check_checkout(repository, cfg):
    if not cfg["synthetic"]:
        _, actual = checkout(ROOT, cfg["remote"])
        require(actual and actual.casefold() == repository.casefold(),
                "configured GitHub remote differs from registered project")


def proposal(snapshot, data):
    """Validate proposed ownership and dependencies, even before a delivery exists."""
    require(digest(snapshot) == data["registry"], "registry changed, use the request snapshot")
    q, game = data["request"], data["requester"]
    repos = index(snapshot["repositories"])
    require(all(c in repos and repos[c]["role"] == "game" for c in q["consumers"]),
            "unknown game consumer")
    require(all(k in repos and v == repos[k]["repository"] for k, v in data["repositories"].items()),
            "repository mapping differs from registry")
    modules = index(snapshot["modules"])
    old = modules.get(q["module"])
    if q["kind"] == "extend":
        require(old and all(old[k] == q[k] for k in ("owner", "path", "layer"))
                and all(old[k] == data["prior"][k] for k in ("version", "commit")),
                "extension must match the registered owner, location and revision")
        require(set(old["depends"]) <= set(q["depends"]) and set(old["targets"]) <= set(q["targets"]),
                "review removed dependencies or targets as a separate migration")
    else:
        require(old is None, "registered module exists, inspect reuse or extension")
    module = {k: q[k] for k in ("owner", "path", "layer", "depends", "targets")}
    plans = index(snapshot.get("planned", []))
    plan = plans.get(q["module"])
    if plan:
        require(all(plan[k] == q[k] for k in ("owner", "path", "layer")),
                "planned owner, path or layer differs")
        require(q["capability"].casefold() in {c.casefold() for c in plan["capabilities"]},
                "choose a registered planned capability")
        # Only publish the requested capability. Other discovery keywords
        # are not evidence of additional behavior.
    caps = list(old["capabilities"]) if old else []
    if q["capability"].casefold() not in {v.casefold() for v in caps}:
        caps.append(q["capability"])
    # Temporary values exist only to type-check the prospective graph before implementation.
    module.update(id=q["module"], capabilities=caps, api=q["path"] + "/api",
                  version="0.0.0", commit=data["base"])
    if data["response"] and data["response"]["status"] == "delivered":
        result = data["response"]
        module.update(api=result["api"]["path"], version=result["version"], commit=result["commit"])
    modules[q["module"]] = module
    pins = list(snapshot["pins"])
    if data["outcome"] and data["outcome"]["status"] == "integrated":
        pins = [p for p in pins if (p["consumer"], p["module"]) != (game, q["module"])]
        pins.append(dict(consumer=game, **pin(data)))
    result = dict(snapshot, modules=list(modules.values()), pins=pins)
    if plan:
        result["planned"] = [p for p in plans.values() if p != plan]
    return registry.validate(result)


def phase(data):
    return (data["outcome"] or data["response"] or {"status": "requested"})["status"]


def summary(data):
    q = data["request"]
    state = phase(data)
    return dict(id=q["id"], module=q["module"], requester=data["requester"], owner=q["owner"],
                milestone=q["milestone"], priority=q["priority"], status=state,
                next_project={"requested": q["owner"], "delivered": data["requester"]}.get(state),
                packet=location(q["id"]).relative_to(ROOT).as_posix(), sha256=digest(data))


def packet(path, cfg):
    env = read_record(path)
    fields(env, "sha256 data")
    require(env["sha256"] == digest(env["data"]), "damaged FMR packet")
    validate(env["data"], cfg)
    return env["data"]


def local(key, cfg):
    data = packet(location(key), cfg)
    require(data["request"]["id"] == key, "FMR filename mismatch")
    return data


def store(data, cfg, new):
    validate(data, cfg)
    env = dict(sha256=digest(data), data=data)
    require(len(json.dumps(env, indent=2, ensure_ascii=False).encode()) + 1 <= LIMIT, "oversized FMR packet")
    save(location(data["request"]["id"]), env, new=new)
    return summary(data)


def request(a, cfg, snapshot):
    q = read_record(a.file)
    validate_request(q, cfg["project"])
    require(not location(q["id"]).exists(), "FMR ID already used")
    old = index(snapshot["modules"]).get(q["module"])
    prior = {k: old[k] for k in ("version", "commit")} if old else None
    repos = index(snapshot["repositories"])
    require(q["owner"] in repos, "unknown provider")
    mapping = {k: repos[k]["repository"] for k in (cfg["project"], q["owner"])}
    data = dict(version=FORMAT, registry=digest(snapshot), synthetic=cfg["synthetic"], repositories=mapping,
                requester=cfg["project"], base=head(), request=q, prior=prior, response=None, outcome=None)
    require((old is not None) == (q["kind"] == "extend"), "check module ID and request type")
    validate(data, cfg)
    proposal(snapshot, data)
    require(set(q["targets"]).intersection(cfg["targets"]), "request has no target in common with requester")
    current = catalog()
    matches = registry.search(snapshot, q["capability"], current)["candidates"]
    if q["kind"] == "create":
        require(not any(m["id"].casefold() == q["module"].casefold() for m in current),
                "local module already exists")
        require(not any(c["match"] == "exact" and c["source"] != "planned" for c in matches), "exact match, inspect reuse or promotion")
    if q["kind"] == "promote":
        require(any(c["source"] == "local" and c["id"] == q["module"] and c["match"] == "exact"
                    and c["matched_on"] == "capability"
                    and c["layer"] in ("game", "module") and c["layer"] != q["layer"] for c in matches),
                "promotion needs a matching local source and new layer")
    return dict(store(data, cfg, new=True), candidates=matches)


def receive(a, cfg, snapshot):
    data = packet(a.file, cfg)
    require(digest(data) == a.expect, "unexpected transfer digest")
    proposal(snapshot, data)
    key = data["request"]["id"]
    project = cfg["project"]
    if data["response"] is None:
        require(project == data["request"]["owner"], "only provider receives requests")
        require(set(data["request"]["targets"]) <= set(cfg["targets"]),
                "request exceeds provider project targets, inspect the owner configuration")
        require(not location(key).exists(), "duplicate or stale request")
        return store(data, cfg, new=True)
    previous = local(key, cfg)
    if data["outcome"] is None:
        require(project == data["requester"], "only game receives provider response")
        expected = dict(data, response=None)
    else:
        require(project == data["request"]["owner"], "only provider receives game outcome")
        expected = dict(data, outcome=None)
    require(previous == expected, "stale or conflicting FMR history")
    return store(data, cfg, new=False)


def proof(commit, path):
    """Hash Git object bytes, independent of working-tree line endings."""
    relative(path)
    require(safe(ROOT / path).is_file(), "missing evidence, API or pin")
    row = git("ls-tree", "-z", commit, "--", path, raw=True)
    require(row.startswith((b"100644 blob ", b"100755 blob ")) and row.endswith(b"\t" + path.encode() + b"\0"),
            "expected a committed regular file")
    obj = row.split(b"\t", 1)[0].split()[-1].decode("ascii")
    require(0 < int(git("cat-file", "-s", obj)) <= 8 * 1024 * 1024, "empty or oversized proof")
    content = git("cat-file", "blob", obj, raw=True)
    require(content.strip(), "blank proof file")
    return dict(path=path, sha256=digest(content)), content


def evidence_template(data):
    require(phase(data) in ("requested", "delivered"), "no next evidence for a closed request")
    q = data["request"]
    return dict(request=q["id"], subject=digest(data), checks=[
        dict(criterion=i, status="PENDING", observed="") for i in range(1, len(q["acceptance"]) + 1)])


def verified_summary(raw, data):
    result = parse(raw.decode("utf-8-sig"))
    fields(result, "request subject checks")
    template = evidence_template(data)
    require(result["request"] == template["request"] and result["subject"] == template["subject"],
            "evidence belongs to a different request or stage")
    checks = result["checks"]
    require(isinstance(checks, list) and len(checks) == len(template["checks"]),
            "missing or extra acceptance result")
    for i, row in enumerate(checks, 1):
        fields(row, "criterion status observed")
        require(type(row["criterion"]) is int and row["criterion"] == i and row["status"] == "PASS",
                "expected one ordered PASS for each acceptance criterion")
        label(row["observed"], 2048)


def respond(a, cfg, data):
    q = data["request"]
    provider = a.action in ("deliver", "decline")
    require(cfg["project"] == (q["owner"] if provider else data["requester"]),
            "wrong project for this action")
    require(phase(data) == ("requested" if provider else "delivered"), "wrong FMR phase")
    item = dict(by=a.by, source=a.source)
    if a.action in ("decline", "reject"):
        item.update(status="declined" if provider else "rejected", reason=a.reason)
    else:
        clean()
        commit = head()
        ref, raw = proof(commit, a.evidence)
        verified_summary(raw, data)
        item.update(commit=commit, evidence=ref)
        if provider:
            item.update(status="delivered", version=a.version, api=proof(commit, a.api)[0])
        else:
            ref, content = proof(commit, a.pin)
            require(parse(content.decode("utf-8-sig")) == pin(data), "committed pin differs from delivery")
            item.update(status="integrated", pin=ref)
        require(head() == commit, "checkout advanced during FMR operation")
    data["response" if provider else "outcome"] = item
    return store(data, cfg, new=False)


def run(a, cfg):
    if hasattr(a, "registry"):
        snapshot = registry.load(a.registry)
        if a.command == "registry":
            if a.action == "check":
                return describe(snapshot)
            if a.action == "compare":
                expected = digest(snapshot)
                for path in a.copies:
                    require(digest(registry.load(path)) == expected, "registry drift in " + str(path))
                return dict(sha256=expected, matching_copies=len(a.copies))
            if a.action == "owner":
                repo = index(snapshot["repositories"]).get(a.owner)
                require(repo and repo["role"] == "framework", "unknown framework owner")
                return dict(repository=repo, **{
                    key: [m for m in snapshot.get(key, []) if m["owner"] == a.owner]
                    for key in ("modules", "planned")})
            if a.action == "impact":
                return registry.impact(snapshot, a.query)
            return registry.search(snapshot, a.query, catalog())
        repo = index(snapshot["repositories"]).get(cfg["project"])
        require(repo, "current project absent from registry")
        check_checkout(repo["repository"], cfg)
        if a.action == "request":
            return request(a, cfg, snapshot)
        if a.action == "receive":
            return receive(a, cfg, snapshot)
        data = local(a.id, cfg)
        require(phase(data) in ("delivered", "integrated"), "no usable delivery")
        return proposal(snapshot, data)
    if a.action == "list":
        return [summary(local(p.stem, cfg)) for p in sorted(safe(QUEUE).glob("*.json"))]
    data = local(a.id, cfg)
    if a.action == "show":
        return dict(summary(data), data=data)
    if a.action == "evidence":
        return evidence_template(data)
    check_checkout(data["repositories"][cfg["project"]], cfg)
    return respond(a, cfg, data)

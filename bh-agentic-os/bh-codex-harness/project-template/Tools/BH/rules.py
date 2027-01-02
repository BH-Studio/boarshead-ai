"""Placement, capability discovery, dependency and milestone closure rules."""
import re
from nakama_contract import validate_nakama
from datetime import datetime
from common import (BH, DOC, ROOT, PROFILES, VERSION, contract, digest, intersect,
                    read, relative, require, safe, save, under)

ROLE = dict(foundation="framework", capability="module", rules="game",
            authority="server", provider="online", host="adapter")
EDGES = dict(framework={"framework"}, module={"framework", "module"},
             game={"framework", "module", "game"}, server={"framework", "module", "game", "server"},
             online={"framework", "online"},
             adapter={"framework", "module", "game", "server", "online", "adapter"})
RESERVED = [".bh", ".codex", ".agents", ".github", "AGENTS.md", "Tools/BH",
            "Docs/BH", ".gitattributes", ".gitmodules", ".gitignore"]


def windows_scope(units):
    """Explicit host roots and shader paths. A native target alone can be a headless server."""
    for unit in units:
        for path in unit.get("paths", ()):
            if (re.search(r"(?:^|/)(?:client/(?:native|windows)|platforms/windows|windowsclient|"
                          r"nativeclient|d3d12|direct3d12|sdl3)(?:/|$)", path, re.I)
                    or path.lower().endswith((".hlsl", ".hlsli"))):
                return True
    return False


def cpp_scope(units):
    """A routing hint from explicit paths. Directory-only ownership stays subject to inspection."""
    return windows_scope(units) or any(path.lower().endswith((".cpp", ".cc", ".cxx", ".h", ".hpp", ".hxx", ".inl", ".ixx", ".cppm"))
               for unit in units for path in unit.get("paths", ()))


def interface_scope(units):
    """Return the skill hints for explicit ownership paths, never package prose."""
    ui, inputs = False, windows_scope(units)
    for unit in units:
        for path in unit.get("paths", ()):
            # Split PascalCase, acronym prefixes, kebab-case and file extensions.
            parts = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", path)
            parts = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", parts)
            words = set(re.findall(r"[a-z0-9]+", parts.lower()))
            ui |= bool(words & {"ui", "hud", "menu", "menus", "overlay", "overlays", "widget",
                                "widgets", "dialog", "dialogs", "viewmodel", "screens", "reticle"}
                       or path.lower().endswith((".css", ".html", ".tsx", ".jsx", ".vue", ".svelte", ".uxml")))
            inputs |= bool(words & {"gamepad", "gamepads", "keybinds", "keybindings", "rebind",
                                    "input", "inputs", "rebinding", "hotkeys"})
    return ui, inputs


def distinct(items, label):
    require(len({s.casefold() for s in items}) == len(items), "duplicate " + label)
    return set(items)


def index(rows):
    distinct([row["id"] for row in rows], "ID")
    return {row["id"]: row for row in rows}


def catalog():
    return contract("catalog", read(safe(BH / "modules.json")))["modules"]


def graph(modules):
    todo = dict(modules)
    roots, owners = {}, {}
    distinct(list(modules), "module ID")
    for name, m in modules.items():
        for r in m["roots"]:
            relative(r)
            require(not any(intersect(r, p) for p in [*roots, *RESERVED]), "root collision " + r)
            roots[r] = name
        for c in m["capabilities"]:
            require(c.casefold() not in owners, "inspect existing capability before creating " + c)
            owners[c.casefold()] = name
        for d in distinct(m["depends"], "dependency"):
            require(d in modules and modules[d]["layer"] in EDGES[m["layer"]],
                    f"forbidden or unresolved dependency {name} -> {d}")
    while todo:
        ready = [k for k in todo if not set(todo[k]["depends"]) & todo.keys()]
        require(ready, "module dependency cycle")
        for k in ready:
            del todo[k]
    return roots


def task(m):
    return f"{m['id']}/r{m['revision']}"


def location(m):
    return safe(DOC / "Milestones" / task(m) / "package.json")


def projections(m):
    return {safe(DOC / k["area"] / task(m) / (relative(k["name"]) + ".md")):
            k["text"].rstrip() + "\n" for k in m["knowledge"]}


def ingest(path, cfg):
    m = validate(read(path), cfg)
    files = projections(m)
    for target, body in files.items():
        if target.exists():
            require(target.read_text(encoding="utf8") == body, "immutable knowledge conflict")
    dest = location(m)
    if dest.exists():
        require(read(dest) == m, "immutable package conflict")
    for target, body in files.items():
        if not target.exists():
            save(target, body, new=True)
    if not dest.exists():
        save(dest, m, new=True)
    print("Ready for producer inspection", dest.relative_to(ROOT), digest(m))


def validate(m, cfg):
    contract("milestone", m)
    require((m["project"], m["synthetic"]) == (cfg["project"], cfg["synthetic"]), "project or fixture mismatch")
    require(distinct(m["targets"], "target") <= set(cfg["targets"]), "unknown platform")
    require(datetime.fromisoformat(m["design_approval"]["at"]).tzinfo, "use zoned approval time")
    require(cfg["review"] == "advisory" or m["review"] == "independent", "review downgrade")
    distinct([k["area"] + "/" + k["name"] for k in m["knowledge"]], "knowledge page")
    require({k["area"] for k in m["knowledge"]} == {"Project", "Design", "Architecture", "Decisions"},
            "supply all four knowledge areas")
    protected = [relative(p) for p in cfg["protected"] + m["protected"]]
    criteria, checks, units = map(index, (m["criteria"], m["checks"], m["units"]))
    covered, earlier = set(), set()
    for name, c in checks.items():
        require(c["criterion"] in criteria and criteria[c["criterion"]]["kind"] == "automated",
                "unmapped check " + name)
        require(distinct(c["after"], "check prerequisite") <= earlier, "order check prerequisites first")
        require(PROFILES.index(c["profile"]) <= PROFILES.index(m["profile"]), "profile skips check")
        require(all(PROFILES.index(checks[d]["profile"]) <= PROFILES.index(c["profile"]) for d in c["after"]),
                "later profile prerequisite")
        distinct(c["expect"], "expected observation")
        require(c["runner"].casefold() != "codex", "reserved agent binding")
        covered.add(c["criterion"])
        earlier.add(name)
    require(covered == {k for k, c in criteria.items() if c["kind"] == "automated"}, "criterion without check")
    modules = index(catalog())
    graph(modules)
    actions = {}
    for p in m["placements"]:
        a, new = p["action"], p["module"]
        name, layer = new["id"], new["layer"]
        require(name not in actions, "duplicate placement")
        actions[name] = a
        require(ROLE[p["purpose"]] == layer, "split by responsibility " + name)
        require(not p["title_policy"] or layer == "game", "title policy belongs to game")
        require(layer not in {"framework", "module"} or p["portable"], "portable core required")
        prior = modules.get(name)
        require((prior is None) == (a == "create"), "inventory mismatch " + name)
        require(not new["verified_targets"] or (prior and new["verified_targets"] == prior["verified_targets"]),
                "target evidence requires separate catalog review")
        if prior:
            if a in ("reuse", "configure"):
                require(new == prior, "unchanged consumer dependency required")
            else:
                require(new["roots"] == prior["roots"], "move requires separate migration")
                require(tuple(map(int, new["version"].split("."))) >
                        tuple(map(int, prior["version"].split("."))), "bump contract version")
                require(a == "promote" or layer == prior["layer"], "promotion required")
        if a == "promote":
            require(layer in ("module", "framework") and prior["layer"] in ("game", "module")
                    and layer != prior["layer"] and len(distinct(new["consumers"], "consumer")) >= 2
                    and p["consumer_check"] in checks, "promotion needs two consumers and a regression check")
        modules[name] = new
    graph(modules)
    done, tested, writers = set(), set(), set()
    for key, u in units.items():
        require(distinct(u["after"], "unit prerequisite") <= done, "unit order or cycle")
        used = distinct(u["modules"], "unit module")
        require(used <= actions.keys(), "undeclared placement")
        roots = {r: n for n in used if actions[n] not in ("reuse", "configure") for r in modules[n]["roots"]}
        for path in u["paths"]:
            relative(path)
            require(not any(intersect(path, p) for p in protected + RESERVED), "protected " + path)
            owner = [name for r, name in roots.items() if under(path, r)]
            require(len(owner) == 1, "unowned or read-only path " + path)
            writers.update(owner)
        test = distinct(u["checks"], "unit check")
        require(test <= checks.keys(), "unknown unit check")
        tested.update(test)
        done.add(key)
    require(writers == {n for n, a in actions.items() if a not in ("reuse", "configure")}, "unused writable placement")
    require(tested == checks.keys(), "unassigned check")
    validate_nakama(m, checks, actions)
    return m


def proposed(m):
    current = index(catalog())
    current.update({p["module"]["id"]: p["module"] for p in m["placements"]})
    return contract("catalog", dict(version=VERSION, modules=list(current.values())))


def audit(m, paths):
    """Conservative include scan. Require toolchain checks for the resolved build graph."""
    mods = index(proposed(m)["modules"])
    roots = graph(mods)
    for path in paths:
        file = safe(ROOT / path)
        if not file.exists() or file.suffix.lower() not in {".cpp", ".cc", ".c", ".h", ".hpp", ".inl", ".ixx", ".cxx"}:
            continue
        owner = next((n for r, n in roots.items() if under(path, r)), None)
        require(owner is not None, "source without ownership")
        for name in re.findall(r'^\s*#\s*include\s*[<"]([^">]+)', file.read_text(encoding="utf-8-sig"), re.M):
            name = name.replace("\\", "/")
            if mods[owner]["layer"] in ("framework", "module"):
                require(not re.search(r"(?i)(^|/)(windows\.h|winsock2.h|coreminimal.h|unity|unreal|nakama|steam|emscripten|android|SDL|vulkan|directx|metal|unistd.h|sys/)", name),
                        "platform or provider in portable source " + path)
            resolved = (file.parent / name).resolve()
            require(resolved.is_relative_to(ROOT), "external relative include " + path)
            for r, other in roots.items():
                if under(name, r) or under(resolved.relative_to(ROOT).as_posix(), r):
                    require(other == owner or other in mods[owner]["depends"], "undeclared include " + name)


def classify(capability, purpose, title_policy, host_api):
    """Shortlist existing owners. Classification informs ChatGPT, never grants scope."""
    from difflib import SequenceMatcher
    modules = index(catalog())
    graph(modules)
    expected = ROLE[purpose]
    rows = []
    for key, item in modules.items():
        for cap in item["capabilities"]:
            score = SequenceMatcher(None, capability.casefold(), cap.casefold()).ratio()
            if score >= 0.55:
                rows.append((score, key, item["layer"], cap, item["public_contract"]))
    recommendations = [expected]
    if title_policy and expected != "game":
        recommendations.append("game")
    if host_api and expected not in ("adapter", "online"):
        recommendations.append("adapter")
    exact = [r for r in rows if r[0] == 1]
    if len(recommendations) > 1:
        action = "split responsibilities and seek design confirmation"
    elif exact:
        action = ("inspect reuse, configuration or extension" if exact[0][2] == expected else
                  "resolve conflicting owner or explicit promotion")
    else:
        action = "inspect semantic matches and callers before proposing creation"
    return dict(layers=recommendations, next=action, candidates=sorted(rows, reverse=True),
                authority="recommendation only")

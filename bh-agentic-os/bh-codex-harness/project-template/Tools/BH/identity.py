"""Shared, offline installer and preflight checks. Never import code from a target checkout."""
import re
import subprocess
from pathlib import Path

from common import BH, DISTRIBUTION, ROOT, VERSION, digest, read, relative, require, safe
import registry
from rules import distinct, graph, index

MIRROR = "Registry/BH-Framework-Registry.json"
TARGETS = ("native", "web")
EXAMPLES = {"orbit", "example", "placeholder", "changeme", "yourproject", "projectid", "replace-me", "todo"}
EDITABLE = {".bh/modules.json", ".bh/project.json"}
GITHUB = re.compile(
    r"(?:https://github\.com(?::443)?/|git@github\.com:|ssh://git@(?:github\.com(?::22)?|ssh\.github\.com:443)/)"
    r"([A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}?)(?:\.git)?/?", re.I)


def under_checkout(root, name):
    """The installer reads a separate project. common.safe is bound to the running checkout."""
    p = root
    for part in relative(name).split("/"):
        p = p / part
        require(not p.is_symlink() and not p.is_junction(), "linked path " + name)
    require(p.resolve().is_relative_to(root), "outside checkout " + name)
    return p


def checkout(root, remote=None):
    """Identify the effective fetch and push destinations, without printing raw URLs."""
    def query(*args):
        r = subprocess.run(["git", "-C", str(root), "remote", *args], capture_output=True, timeout=15)
        require(r.returncode == 0, "cannot read Git remotes, inspect git remote -v locally")
        return r.stdout.decode().splitlines()

    names = query()
    if remote is None:
        require(len(names) <= 1, "ambiguous remotes, select the intended name with --remote")
        remote = names[0] if names else "origin"
    require(isinstance(remote, str) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]*", remote),
            "invalid remote name")
    if not names and remote == "origin":
        return remote, None
    require(remote in names, "configured remote is missing, inspect git remote -v or specify --remote")
    urls = query("get-url", "--all", remote) + query("get-url", "--push", "--all", remote)
    matches = [GITHUB.fullmatch(url) for url in urls]
    if matches and all(matches):
        require(len({m[1].casefold() for m in matches}) == 1,
                "Git fetch/push repository conflict, reconcile the remote URLs")
        return remote, matches[0][1]
    require(len(set(urls)) == 1 and not any("github.com" in url.casefold() for url in urls),
            "conflicting or unsupported GitHub URLs, use matching HTTPS or SSH fetch and push URLs")
    return remote, None


def snapshot(root, registry_path):
    mirror = under_checkout(root, MIRROR)
    local = registry.load(mirror) if mirror.exists() else None
    if registry_path is None:
        return local
    approved = registry.load(Path(registry_path))
    require(not local or digest(local) == digest(approved),
            "registry drift, reconcile the owner copy with the approved snapshot")
    return approved


def platforms(values):
    require(isinstance(values, list) and values and all(t in TARGETS for t in values)
            and len(values) == len(set(values)),
            "invalid platform selection, use --platform native and/or --platform web once each")
    return set(values)


def portable_name(repository):
    return repository and (repository.casefold().startswith("bh-studio/bhf-")
                           or repository.casefold() == "bh-studio/er-lom")


def resolve(root, project=None, targets=None, *, remote=None, registry_path=None, synthetic=False, custom=False):
    """Resolve the desired values. The caller supplies any settings that should be preserved."""
    remote, repo = checkout(root, remote)
    data = snapshot(root, registry_path)
    rows = data["repositories"] if data else []
    # BHF repositories use their exact registered repository name as their project ID.
    # External projects can use an independently assigned registry ID.
    for row in rows:
        org, name = row["repository"].split("/")
        if org.casefold() == "bh-studio" and (name.casefold().startswith("bhf-") or name.casefold() == "er-lom"):
            expected_role = "game" if name.casefold() == "er-lom" else "framework"
            require(row["role"] == expected_role and row["id"] == name,
                    "registry identity or role mismatch for " + row["repository"] + ", reconcile against Core")
    registered = next((r for r in rows if repo and r["repository"].casefold() == repo.casefold()), None)
    basename = repo.split("/")[1] if repo else None
    studio = bool(repo and repo.casefold().startswith("bh-studio/"))
    framework = studio and basename.casefold().startswith("bhf-")
    notices = []
    if project is None:
        project = registered["id"] if registered else basename
    require(project is not None, "cannot infer project, configure a GitHub remote or supply --project for local work")
    registry.check_id(project)
    key = project.casefold()
    require(key != "unconfigured", "unconfigured project, supply --project or repair the installation")
    existing = next((r for r in rows if r["id"].casefold() == key), None)
    if synthetic and not repo and existing:
        registered = existing
    if registered:
        expected = registered["id"]
        require(project == expected, f"project mismatch for {registered['repository']}, expected {expected}. "
                                     "Use --project with the exact ID and preview repair for existing installations")
        repo = registered["repository"] if repo else None
    else:
        require(not existing, "project is registered to a different or missing remote, verify owner/name")
        require(not data or synthetic, "repository absent from registry, verify the remote or register the project")
        if not synthetic:
            require(key not in EXAMPLES or key == (basename or root.name).casefold(),
                    "example or placeholder project ID differs from this repository, use the actual project ID")
            if basename and project != basename:
                require(not portable_name(repo) and custom, f"project mismatch, expected {basename}. "
                        "For an intentional unregistered custom project supply --custom-id")
                notices.append("Using a custom project ID different from the GitHub repository name.")
    if not repo:
        notices.append("GitHub identity unavailable. Check the remote before coordination.")
    role = registered["role"] if registered else ("framework" if framework else "unregistered")
    portable = portable_name(repo) or (studio and role == "framework")
    recommended = list(TARGETS) if portable else ["native"]
    if data:
        owned = [m for m in data["modules"] if m["owner"] == project]
        declared = {t for m in owned for t in m["targets"]}
        if declared and not portable:
            recommended = [t for t in TARGETS if t in declared]
    elif framework:
        notices.append("No framework snapshot. Supply --registry before coordinating shared work.")
    selected = recommended if targets is None else targets
    available = platforms(selected)
    if data:
        require(declared <= available, "registered module requires targets missing from project configuration")
    if set(recommended) - available:
        notices.append("Review omitted recommended targets. Existing declarations are preserved unless repaired.")
    return dict(project=project, targets=selected, remote=remote, repository=repo, role=role,
                registry_digest=digest(data) if data else None, recommended_targets=recommended, warnings=notices)


def check_modules(data, project, targets, modules, warnings, *, root=ROOT):
    """Check declarations separately from evidence. A module can support only a subset."""
    local = index(modules)
    graph(local)
    for name, m in local.items():
        require(distinct(m["verified_targets"], "verified target") <= set(targets),
                "catalog verification outside declared project targets for " + name)
    if not data:
        return
    shared = index(data["modules"])
    for name, module in shared.items():
        declared = set(module["targets"])
        for dep in module["depends"]:
            supported = shared[dep]["targets"]
            require(not supported or declared <= set(supported),
                    f"incompatible registry dependency targets for {name} -> {dep}")
        if module["owner"] != project:
            continue
        item = local.get(name)
        require(item, "registered module missing from owner catalog, reconcile " + name)
        require(module["path"] in item["roots"] and item["layer"] == module["layer"]
                and item["version"] == module["version"] and set(item["depends"]) == set(module["depends"]),
                "owner catalog and registry disagree for " + name)
        require(not declared or set(item["verified_targets"]) <= declared,
                "catalog verification outside module targets for " + name)
        require(under_checkout(root, module["api"]).is_file(), "registered API missing for " + name)
    for pin in data["pins"]:
        if pin["consumer"] != project:
            continue
        m = shared[pin["module"]]
        if any(m[key] != pin[key] for key in ("commit", "version")):
            warnings.append("Historical dependency pin differs from current registry. Review " + pin["module"])
        elif m["targets"] and not set(m["targets"]).intersection(targets):
            warnings.append("No common declared target with pinned dependency " + pin["module"])


def verify_files(files):
    require(isinstance(files, dict) and {"Tools/BH/bh.py", "Tools/BH/identity.py", *EDITABLE} <= files.keys(),
            "incomplete installation inventory, preview a controlled upgrade")
    for name, expected in files.items():
        p = safe(ROOT / relative(name))
        require(p.is_file(), "missing harness file " + name)
        if name not in EDITABLE:
            raw = p.read_bytes()
            require(expected in (digest(raw), digest(raw.replace(b"\r\n", b"\n"))),
                    "installed file drift, inspect changes before upgrade: " + name)


def preflight(cfg, modules, registry_path=None, release_path=None):
    receipt = safe(BH / "install/managed.json")
    managed = read(receipt) if receipt.exists() else {}
    require(isinstance(managed, dict), "invalid private installation receipt")
    result = resolve(ROOT, cfg["project"], cfg["targets"], remote=cfg["remote"], registry_path=registry_path,
                     synthetic=cfg["synthetic"], custom=managed.get("custom", not receipt.exists()) is True)
    notices = result["warnings"]
    if receipt.exists():
        require(managed.get("project") == cfg["project"], "private installation project mismatch, preview repair")
        require(managed.get("version") == DISTRIBUTION,
                "installed version drift, preview a controlled upgrade of the private installation")
        recorded = managed.get("repository")
        require(recorded is None or isinstance(recorded, str) and recorded.casefold() ==
                (result["repository"] or "").casefold(), "repository changed since installation, inspect the remote")
        verify_files(managed.get("files"))
    else:
        notices.append("Private installer receipt absent in this clone. Use --release for payload comparison.")
    if release_path:
        release = read(release_path)
        require(release["version"] == DISTRIBUTION and release["contract_version"] == VERSION,
                "release version drift, preview a controlled upgrade")
        verify_files(release["payload"])
    data = snapshot(ROOT, registry_path)
    require((digest(data) if data else None) == result["registry_digest"], "registry changed during preflight")
    check_modules(data, cfg["project"], cfg["targets"], modules, notices)
    return result

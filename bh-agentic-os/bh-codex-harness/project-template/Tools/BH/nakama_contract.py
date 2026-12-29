"""Opt-in Nakama design checks for an Architecture/NakamaIntegration knowledge page."""
from common import parse, require

PAGE = "NakamaIntegration"
TOPOLOGIES = {"dedicated": {"allocator", "authority", "results"},
              "nakama": {"match_handler", "authority", "results"},
              "relayed": {"host_loss"}}
COMMON = {"identity", "socket", "admission", "two_peer", "reconnect", "shutdown", "capacity"}
SERVICES = {"parties", "matchmaker", "listing", "chat", "storage", "leaderboards",
            "friends", "groups", "notifications", "wallet", "rpc", "tournaments"}
DETAILS = {"auth", "entry", "protocol", "recovery", "persistence", "authority",
           "environment", "shutdown", "capacity"}
FIELDS = DETAILS | {"profile", "scope", "topology", "runtime", "provider", "services",
                    "server_pin", "clients", "proof", "deferred"}


def selected(package):
    return [k for k in package["knowledge"] if k["area"] == "Architecture" and
            k["name"].casefold() == PAGE.casefold()]


def present(value):
    return type(value) is str and value.strip().casefold() not in {
        "", "todo", "tbd", "unknown", "latest", "*", "n/a", "placeholder"
    }


def pinned(value):
    return present(value) and not value.strip().casefold().endswith(":latest")


def validate_nakama(package, checks, actions):
    pages = selected(package)
    if not pages:
        return
    require(len(pages) == 1 and pages[0]["name"] == PAGE, "use exact NakamaIntegration name")
    profile = parse(pages[0]["text"])
    require(isinstance(profile, dict) and set(profile) == FIELDS, "Nakama profile missing or unknown fields")
    require(profile["profile"] == "nakama/1" and profile["scope"] in ("slice", "integration"),
            "Nakama profile or scope")
    for k in DETAILS | {"provider", "server_pin", "runtime", "topology"}:
        require(present(profile[k]), "Nakama requires a concrete " + k)
    require(pinned(profile["server_pin"]), "pin the Nakama server build")
    mode = profile["topology"]
    runtime = profile["runtime"]
    require(mode in TOPOLOGIES, "Nakama topology must be dedicated, nakama or relayed")
    require(runtime in ("none", "go", "typescript", "lua"), "unsupported Nakama runtime")
    require(mode != "nakama" or runtime != "none", "Nakama authority needs a runtime handler")
    layers = {p["module"]["id"]: p["module"]["layer"] for p in package["placements"]}
    provider = profile["provider"]
    require(provider in actions and layers[provider] == "online", "Nakama provider needs online placement")
    clients = profile["clients"]
    require(isinstance(clients, dict) and set(clients) == set(package["targets"])
            and all(pinned(c) for c in clients.values()), "pin each Nakama client target")
    for name in ("services", "deferred"):
        items = profile[name]
        require(isinstance(items, list) and all(present(i) for i in items)
                and len(items) == len(set(items)), "invalid Nakama " + name)
    services = set(profile["services"])
    require(services <= SERVICES, "unknown Nakama service")
    proof = profile["proof"]
    require(isinstance(proof, dict) and proof, "Nakama proof map is empty")
    expected = COMMON | TOPOLOGIES[mode] | services | {"target/" + t for t in clients}
    if runtime != "none":
        expected.add("runtime")
    require(set(proof) <= expected, "irrelevant Nakama proof topic")
    for topic, identifier in proof.items():
        require(present(identifier) and identifier in checks, "no automated check for Nakama " + topic)
    if profile["scope"] == "slice":
        require(profile["deferred"], "Nakama slice requires explicit deferrals")
        return
    missing = expected - set(proof)
    require(not missing, "missing Nakama integration proof " + ", ".join(sorted(missing)))
    require(not profile["deferred"], "a deferred Nakama integration must be a slice")
    require(package["profile"] in ("milestone", "release"), "full Nakama integration needs milestone checks")
    require("adapter" in layers.values(), "full Nakama integration needs a host adapter")
    if mode == "dedicated":
        require("server" in layers.values(), "dedicated integration needs a headless server placement")
    for topic in expected:
        check = checks[proof[topic]]
        require(check["kind"] in ("observations", "junit"), "use measured Nakama outcomes for " + topic)
        require("nakama." + topic in check["expect"], "missing distinct Nakama expectation for " + topic)
        require(check["runner"].casefold() != "nakamarelayprobe", "transport probe cannot prove integration")

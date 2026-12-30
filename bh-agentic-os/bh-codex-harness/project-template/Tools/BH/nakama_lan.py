"""Explicit workstation-only Nakama health and disposable relay validation."""
import argparse
import base64
import getpass
import http.client
import ipaddress
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile
import uuid
import warnings

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import DISTRIBUTION, ROOT, digest, now, parse, require, sha
import nakama_wire

REPO = ROOT.parent if ROOT.name == "project-template" else ROOT
if REPO.parent.name == "bh-agentic-os":
    REPO = REPO.parents[1]
API = "/v2/account"
CUSTOM = API + "/authenticate/custom"
LIMIT = 65536
INDEX = "evidence-manifest.json"
FILES = ("cleanup.json", "summary.json")
HEALTH = ["nakama.health"]
RELAY = HEALTH + ["nakama.two-owned", "nakama.refresh", "relay.two-way", "relay.rejoin",
                  "relay.client-dedup", "relay.leave", "nakama.removal-confirmed"]
WIRE = dict(connections=3, deliveries=2, applications=1)


def private(path):
    """Reject shared redirections before creating or opening a local artifact."""
    require(path.is_absolute() and not str(path).startswith(("//", "\\\\"))
            and ".." not in path.parts, "absolute local path required")
    for item in [*reversed(path.parents), path]:
        require(not item.is_symlink() and not item.is_junction(), "linked path")
    require(not path.resolve().is_relative_to(REPO), "use storage outside the checkout")
    return path


def read_bytes(path, maximum=LIMIT):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= maximum,
            "unexpected local file")
    raw = path.read_bytes()
    require(len(raw) == info.st_size, "changed file")
    return raw


def profile(path, endpoint):
    raw = read_bytes(private(path), 2048)
    config = parse(raw.decode("utf-8-sig"))
    require(type(config) is dict and set(config) == {"version", "host", "port", "allow_plaintext"}
            and type(config["version"]) is int and config["version"] == 1
            and config["allow_plaintext"] is True and type(config["port"]) is int
            and config["port"] == 7350 and type(config["host"]) is str, "unsupported profile")
    host = config["host"]
    ip = ipaddress.IPv4Address(host)
    allowed = host == "127.0.0.1" or (host.split(".")[-1] not in ("0", "255") and any(
        ip in ipaddress.IPv4Network(block) for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))
    require(allowed and str(ip) == host and endpoint == host + ":7350", "host not approved")
    return host, config["port"], digest(raw)


class Unavailable(Exception):
    pass


class Client:
    def __init__(self, host, port):
        self.host, self.port = host, port

    def send(self, method, path, auth=None, payload=None, expected=200):
        # A single direct request. No redirect handling, cookies, environment proxies or retries.
        conn = http.client.HTTPConnection(self.host, self.port, timeout=5)
        try:
            headers = {"Accept": "application/json", "Connection": "close"}
            body = None
            if auth:
                headers["Authorization"] = auth
            if payload is not None:
                body = json.dumps(payload).encode()
                headers["Content-Type"] = "application/json"
            conn.request(method, path, body, headers)
            reply = conn.getresponse()
            if reply.status != expected:
                raise Unavailable
            raw = reply.read(LIMIT + 1)
            require(len(raw) <= LIMIT, "oversize response")
            data = parse(raw.decode("utf8"))
            require(isinstance(data, dict), "expected object")
            return data
        finally:
            conn.close()


def dependency():
    try:
        from websockets import __version__
        from websockets.sync.client import connect
        if __version__ != "16.0" or not callable(connect):
            raise Unavailable
    except ImportError:
        raise Unavailable from None


def credentials(prompt):
    key = os.environ.pop("BH_NAKAMA_TEST_KEY", "")
    if prompt:
        if not sys.stdin.isatty() or key:
            raise Unavailable
        with warnings.catch_warnings():
            warnings.simplefilter("error", getpass.GetPassWarning)
            key = getpass.getpass("Disposable game server key (hidden): ")
    if not key or len(key) > 1024 or ":" in key or not key.isprintable() or key != key.strip():
        raise Unavailable
    return "Basic " + base64.b64encode((key + ":").encode()).decode()


def token(data, name="token"):
    value = data[name]
    require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9._=-]{1,8192}", value), "invalid token")
    return value


def owner(client, peer, bearer):
    data = client.send("GET", API, "Bearer " + bearer)
    user = data["user"]
    uid = user["id"]
    require(data["custom_id"] == peer["custom"] and user["username"] == peer["record"]["username"]
            and str(uuid.UUID(uid)) == uid and uuid.UUID(uid).int != 0
            and peer.get("user_id", uid) == uid, "unverified ownership")
    return uid


def write_new(path, data):
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


def journal(out, records):
    # A local non-secret locator survives interruption during account creation.
    with tempfile.NamedTemporaryFile(mode="w", dir=out, encoding="utf8", delete=False) as f:
        json.dump(records, f, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(f.name, out / "cleanup.json")


def remove(client, peer, basic):
    # Only a positive creation result and a matching fresh self-lookup authorize deletion.
    require(peer["created"] is True, "unowned")
    bearer = peer["token"]
    owner(client, peer, bearer)
    require(client.send("DELETE", API, "Bearer " + bearer) == {}, "deletion not acknowledged")
    missing = client.send("POST", CUSTOM + "?create=false", basic, {"id": peer["custom"]}, expected=404)
    require(type(missing.get("code")) is int and missing["code"] == 5, "absence unconfirmed")
    peer["record"]["state"] = "removed"


def exercise(client, out, summary, prompt=False):
    records, peers = [], []
    journal(out, records)

    def step(name):
        summary["stage"] = name

    def checkpoint():
        journal(out, records)

    basic = None
    try:
        step("health")
        require(client.send("GET", "/healthcheck") == {}, "unexpected health response")
        summary["observations"] = HEALTH.copy()
        if summary["mode"] == "relay":
            step("websockets-16.0")
            dependency()
            step("server-key")
            basic = credentials(prompt)
            for i in (1, 2):
                step("custom-auth-" + str(i))
                entry = dict(username="bh151" + uuid.uuid4().hex[:16], state="unconfirmed")
                peer = dict(custom="bh151" + uuid.uuid4().hex, record=entry, created=False)
                records.append(entry)
                peers.append(peer)
                checkpoint()
                data = client.send("POST", CUSTOM + "?create=true&username=" + entry["username"],
                                   basic, {"id": peer["custom"]})
                require(data.get("created") is True, "not a new account")
                peer["created"] = True
                summary["created"] += 1
                entry["state"] = "created"
                peer["token"] = token(data)
                step("identity-" + str(i))
                peer["user_id"] = owner(client, peer, peer["token"])
                checkpoint()
                step("refresh-" + str(i))
                fresh = client.send("POST", API + "/session/refresh", basic,
                                    {"token": token(data, "refresh_token")})
                updated = token(fresh)
                token(fresh, "refresh_token")
                owner(client, peer, updated)
                peer["token"] = updated
            step("distinct-identities")
            require(peers[0]["user_id"] != peers[1]["user_id"], "duplicate peer")
            summary["observations"] += RELAY[1:3]
            public = [dict(token=p["token"], user_id=p["user_id"]) for p in peers]
            counts = nakama_wire.relay(client.host, client.port, public, step)
            require(digest(counts) == digest(WIRE), "incomplete transport")
            summary.update(wire=counts, observations=RELAY[:-1])
        summary["status"] = "PASS"
    except Unavailable:
        summary["status"] = "BLOCKED"
    except (Exception, KeyboardInterrupt):
        summary["status"] = "HOLD"
    finally:
        for peer in reversed(peers):
            if peer["created"]:
                try:
                    remove(client, peer, basic)
                    summary["deleted"] += 1
                except (Exception, KeyboardInterrupt):
                    peer["record"]["state"] = "unresolved"
            try:
                checkpoint()
            except (OSError, KeyboardInterrupt):
                summary.update(status="HOLD", stage="journal")
    if any(row["state"] != "removed" for row in records):
        summary["cleanup"] = "unresolved"
        if summary["status"] == "PASS":
            step("cleanup")
        summary["status"] = "HOLD"
    elif summary["status"] == "PASS":
        if summary["mode"] == "relay":
            require(summary["deleted"] == summary["created"] == 2, "wrong cleanup count")
            summary["observations"] = RELAY.copy()
        step("complete")
    return summary


def verify(out, expected):
    private(out)
    require(re.fullmatch(r"[a-fA-F0-9]{64}", expected) and {p.name for p in out.iterdir()} == {*FILES, INDEX},
            "unapproved files")
    raw = read_bytes(out / INDEX)
    require(digest(raw) == expected.lower(), "wrong manifest")
    files = {name: read_bytes(out / name) for name in FILES}
    require(parse(raw.decode()) == {k: digest(v) for k, v in files.items()}, "changed evidence")
    summary = parse(files["summary.json"].decode())
    records = parse(files["cleanup.json"].decode())
    require(summary["version"] == DISTRIBUTION and summary["mode"] in ("health", "relay")
            and summary["status"] in ("PASS", "BLOCKED", "HOLD"), "invalid record")
    if summary["status"] == "PASS":
        live = summary["mode"] == "relay"
        require(summary["stage"] == "complete" and summary["cleanup"] == "clear"
                and summary["created"] == summary["deleted"] == len(records) == (2 if live else 0)
                and all(row["state"] == "removed" for row in records)
                and summary["observations"] == (RELAY if live else HEALTH)
                and summary.get("wire") == (WIRE if live else None), "incomplete proof")
    return summary


def run(args):
    host, port, fp = profile(args.profile, args.endpoint)
    out = private(args.out)
    out.mkdir(mode=0o700, parents=True, exist_ok=False)
    builds = [Path(__file__).resolve(), Path(nakama_wire.__file__).resolve(),
              Path(__file__).resolve().with_name("common.py")]
    summary = dict(version=DISTRIBUTION, mode="relay" if args.confirm_disposable else "health",
                   run=uuid.uuid4().hex, started=now(), status="HOLD", stage="setup", profile_sha256=fp,
                   endpoint_sha256=digest(args.endpoint.encode()), tools={p.name: sha(p) for p in builds},
                   created=0, deleted=0, cleanup="clear", observations=[])
    exercise(Client(host, port), out, summary, args.prompt_key)
    summary["ended"] = now()
    require(profile(args.profile, args.endpoint)[2] == fp and
            summary["tools"] == {p.name: sha(p) for p in builds}, "inputs changed")
    write_new(out / "summary.json", summary)
    write_new(out / INDEX, {name: digest(read_bytes(out / name)) for name in FILES})
    stamp = sha(out / INDEX)
    verify(out, stamp)
    print("Manifest SHA256", stamp)
    return summary


class Parser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "BLOCKED. Check the arguments with --help. Never pass credentials on the command line.\n")


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--endpoint", help="Exact approved IPv4:7350")
    parser.add_argument("--out", type=Path, help="New absolute local evidence directory")
    parser.add_argument("--confirm-disposable", action="store_true",
                        help="Create and self-delete two temporary users on a disposable development target")
    parser.add_argument("--prompt-key", action="store_true", help="Prompt privately in a real terminal")
    parser.add_argument("--verify", type=Path, help="Offline verification of an existing evidence directory")
    parser.add_argument("--manifest-sha256")
    args = parser.parse_args(argv)
    try:
        require(sys.version_info >= (3, 12) and __debug__, "Python 3.12+ required")
        if args.verify:
            require(args.manifest_sha256 and not any((args.profile, args.endpoint, args.out, args.prompt_key,
                                                      args.confirm_disposable)), "offline only")
            summary = verify(args.verify, args.manifest_sha256)
        else:
            require(args.profile and args.endpoint and args.out and not args.manifest_sha256
                    and (not args.prompt_key or args.confirm_disposable)
                    and not any(k in os.environ for k in ("BH_RUN", "BH_RESULT")), "operator-only")
            summary = run(args)
    except (Exception, KeyboardInterrupt):
        print("HOLD. Check local prerequisites, new private paths and profile. Inspect any cleanup journal.",
              file=sys.stderr)
        return 3
    print(summary["status"], summary["mode"], summary["stage"], "created", summary["created"],
          "deleted", summary["deleted"], "cleanup", summary["cleanup"])
    return {"PASS": 0, "BLOCKED": 2, "HOLD": 3}[summary["status"]]


if __name__ == "__main__":
    sys.exit(main())

"""On-demand two-peer Nakama relay. Account ownership stays with the caller."""
import base64
import ipaddress
import json
import logging
import re
import secrets
import time

from common import parse, require

TIMEOUT = 5
LIMIT = 65536


def _connect(host, port, token):
    # The synchronous 16.0 client performs one handshake. Never follow redirects or
    # inherit environment proxies. Disable library logging of handshake headers.
    from websockets import __version__
    from websockets.sync.client import connect
    require(__version__ == "16.0", "unapproved WebSocket library")
    quiet = logging.Logger("bh.nakama", level=logging.CRITICAL + 1)
    return connect(f"ws://{host}:{port}/ws?format=json&status=false",
                   additional_headers={"Authorization": "Bearer " + token},
                   proxy=None, compression=None, logger=quiet, open_timeout=TIMEOUT,
                   close_timeout=2, ping_interval=None, max_size=LIMIT, max_queue=8)


def _receive(ws, key=None, cid=None):
    deadline = time.monotonic() + TIMEOUT
    for _ in range(32):
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError
        raw = ws.recv(timeout=remaining)
        require(isinstance(raw, str) and len(raw) <= LIMIT, "bad realtime frame")
        message = parse(raw)
        require(isinstance(message, dict) and "error" not in message, "realtime failure")
        if cid is not None and message.get("cid") == cid:
            if key is None:
                require(set(message) == {"cid"}, "unexpected leave response")
                return
            require(key in message, "missing match")
            return message[key]
        if cid is None and key in message:
            if key == "match_presence_event" and not message[key].get("leaves"):
                continue  # A delayed join can arrive after both challenges.
            return message[key]
        # A connection may receive presence and notification events between replies.
        require(set(message) & {"match_presence_event", "status_presence_event", "notifications"},
                "unexpected realtime reply")
    raise TimeoutError


def _identity(presence):
    who, session = presence["user_id"], presence["session_id"]
    require(all(isinstance(s, str) and 0 < len(s) <= 128 for s in (who, session)), "missing identity")
    return who, session


def _enter(ws, user, cid, mid=None, owner=None):
    request = {"match_join": {"match_id": mid}} if mid else {"match_create": {}}
    ws.send(json.dumps(dict(request, cid=cid)))
    match = _receive(ws, "match", cid)
    actual = match["match_id"]
    require(isinstance(actual, str) and 1 < len(actual) <= 128 and actual.endswith(".")
            and (mid is None or actual == mid) and match.get("authoritative", False) is False,
            "wrong relay match")
    me = _identity(match["self"])
    members = [_identity(p) for p in match.get("presences", [])]
    require(me[0] == user and members == ([owner] if owner else [])
            and (not owner or me[1] != owner[1]), "unexpected match participants")
    return actual, me


def _deliver(sender, receiver, mid, identity, nonce):
    sender.send(json.dumps({"match_data_send": dict(match_id=mid, op_code="901",
                                                   data=nonce, reliable=True)}))
    event = _receive(receiver, "match_data")
    require(event["match_id"] == mid and _identity(event["presence"]) == identity
            and str(event["op_code"]) == "901" and event["data"] == nonce, "wrong relay data")
    return event["match_id"], event["presence"]["user_id"], event["data"]


def _leave(ws, mid, cid):
    ws.send(json.dumps({"cid": cid, "match_leave": {"match_id": mid}}))
    _receive(ws, cid=cid)


def relay(host, port, peers, progress):
    """Use only after the caller checks its local profile and verifies both accounts."""
    progress("wire-connect")
    ip = ipaddress.IPv4Address(host)
    require(str(ip) == host and (host == "127.0.0.1" or any(ip in ipaddress.IPv4Network(block)
            for block in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")))
            and type(port) is int and 1 <= port <= 65535 and port != 7351, "wrong LAN endpoint")
    a, b = peers
    require(a["user_id"] != b["user_id"] and a["token"] != b["token"]
            and all(re.fullmatch(r"[A-Za-z0-9._=-]{1,8192}", p["token"]) for p in peers),
            "invalid identities")
    ping, command = (base64.b64encode(secrets.token_bytes(16)).decode("ascii") for _ in range(2))
    seen = set()
    deliveries = applications = 0

    def accept(key):
        nonlocal deliveries, applications
        deliveries += 1
        # Reconnect replaces the transport session. The application key remains stable.
        if key not in seen:
            seen.add(key)
            applications += 1

    with _connect(host, port, a["token"]) as owner:
        progress("wire-create")
        mid, first = _enter(owner, a["user_id"], "1")
        progress("wire-join")
        with _connect(host, port, b["token"]) as guest:
            _, prior = _enter(guest, b["user_id"], "2", mid, first)
            progress("wire-two-way")
            _deliver(owner, guest, mid, first, ping)
            accept(_deliver(guest, owner, mid, prior, command))
            progress("wire-disconnect")
        # Wait for the server to untrack the old socket before rejoining.
        departed = _receive(owner, "match_presence_event")
        require(departed["match_id"] == mid and [_identity(p) for p in departed["leaves"]] == [prior],
                "missing disconnect")
        progress("wire-rejoin")
        with _connect(host, port, b["token"]) as new_guest:
            _, current = _enter(new_guest, b["user_id"], "3", mid, first)
            require(current != prior, "stale socket")
            progress("wire-duplicate")
            accept(_deliver(new_guest, owner, mid, current, command))
            require(deliveries == 2 and applications == 1, "client deduplication failed")
            progress("wire-leave")
            _leave(new_guest, mid, "4")
        _leave(owner, mid, "5")
    return dict(connections=3, deliveries=deliveries, applications=applications)

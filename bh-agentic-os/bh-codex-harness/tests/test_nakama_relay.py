"""Loopback protocol double. Never substitutes for a Nakama or game build test."""
import base64
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DIST = Path(__file__).resolve().parents[1]
PROBE = DIST / "project-template/Tools/BH/Test-NakamaRelay.ps1"


class Fixture(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        auth = self.headers["Authorization"]
        if self.path == "/v2/session/logout":
            assert auth == "Bearer " + body["token"]
            self.server.logouts.add(body["token"])
            reply = {}
        else:
            assert auth == "Basic " + base64.b64encode(b"temporary-key:").decode()
            if self.path == "/v2/account/authenticate/custom?create=true":
                assert body["id"].startswith("bhlab")
                n = len(self.server.users) + 1
                self.server.users.add(body["id"])
                reply = dict(token="first" + str(n), refresh_token="refresh" + str(n))
            elif self.path == "/v2/account/session/refresh":
                uid = body["token"][-1]
                reply = dict(token="private-token" + uid, refresh_token="new" + uid)
            else:
                self.send_error(404)
                return
        raw = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def emit(self, obj):
        data = json.dumps(obj).encode()
        # Send two fragments to exercise assembly before JSON parsing.
        for code, part in [(1, data[:8]), (128, data[8:])]:
            n = len(part)
            wire = bytes([n]) if n < 126 else b"\x7e" + n.to_bytes(2, "big")
            self.connection.sendall(bytes([code]) + wire + part)

    def frame(self):
        head = self.rfile.read(2)
        if not head or head[0] & 15 == 8:
            return None
        assert head[0] == 129 and head[1] & 128
        size = head[1] & 127
        if size == 126:
            size = int.from_bytes(self.rfile.read(2), "big")
        assert size < 4096
        mask = self.rfile.read(4)
        return json.loads(bytes(v ^ mask[i % 4] for i, v in enumerate(self.rfile.read(size))))

    def do_GET(self):
        self.close_connection = True
        self.connection.settimeout(12)
        assert self.path == "/ws?format=json&status=false"
        assert self.headers["Authorization"].startswith("Bearer private-token")
        uid = self.headers["Authorization"][-1]
        self.server.peers[uid] = self
        key = self.headers["Sec-WebSocket-Key"] + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
        self.send_response(101)
        self.send_header("Connection", "Upgrade")
        self.send_header("Upgrade", "websocket")
        self.send_header("Sec-WebSocket-Accept", base64.b64encode(hashlib.sha1(key.encode()).digest()).decode())
        self.end_headers()
        match_id = "fixture."
        mine = dict(user_id="user" + uid, session_id="session" + uid)
        try:
            while data := self.frame():
                if "match_create" in data or "match_join" in data:
                    prior = []
                    if uid == "2":
                        assert data["match_join"]["match_id"] == match_id
                        prior = [dict(user_id="user1", session_id="session1")]
                    self.emit(dict(cid=data["cid"], match=dict(match_id=match_id, self=mine, presences=prior)))
                elif "match_data_send" in data:
                    packet = data["match_data_send"]
                    assert packet["match_id"] == match_id
                    assert len(base64.b64decode(packet["data"])) == 16
                    dest = self.server.peers["1" if uid == "2" else "2"]
                    if self.server.fault == "error":
                        dest.emit({"error": {"message": "private-token1"}})
                    else:
                        if self.server.fault == "wrong":
                            packet["data"] = "bad"
                        dest.emit(dict(match_data=dict(packet, presence=mine)))
                elif "match_leave" in data:
                    assert data["match_leave"]["match_id"] == match_id
                    self.server.left.add(uid)
                    self.emit(dict(cid=data["cid"]))
                else:
                    self.emit({"error": {"message": "invalid"}})
        except (ConnectionError, TimeoutError):
            pass


@unittest.skipUnless(shutil.which("pwsh"), "optional PowerShell not installed")
class Relay(unittest.TestCase):
    def run_probe(self, fault="", confirm=True):
        with tempfile.TemporaryDirectory() as root:
            result = Path(root) / "result.json"
            with ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as http:
                http.peers, http.logouts, http.left, http.users = {}, set(), set(), set()
                http.fault = fault
                thread = threading.Thread(target=http.serve_forever, daemon=True)
                thread.start()
                try:
                    cmd = ["pwsh", "-NoProfile", "-NonInteractive", "-File", str(PROBE),
                           "-Port", str(http.server_port), "-Seconds", "4"]
                    if confirm:
                        cmd.append("-ConfirmDisposable")
                    status = subprocess.run(cmd, capture_output=True, text=True, timeout=30,
                                            env=dict(os.environ, BH_NAKAMA_TEST_KEY="temporary-key",
                                                     BH_RESULT=str(result)))
                finally:
                    http.shutdown()
                    thread.join()
                self.assertNotIn("private-token", status.stdout + status.stderr)
                self.assertNotIn("temporary-key", status.stdout + status.stderr)
                if not confirm:
                    self.assertFalse(http.users)
                else:
                    self.assertEqual(len(http.users), 2, status.stderr)
                    self.assertEqual(http.logouts, {"private-token1", "private-token2"}, status.stderr)
                if fault or not confirm:
                    self.assertEqual(status.returncode, 2, status.stderr)
                    self.assertFalse(result.exists())
                else:
                    self.assertEqual(status.returncode, 0, status.stderr)
                    self.assertEqual(http.left, {"1", "2"})
                    self.assertEqual(json.loads(result.read_bytes())["observations"],
                                     ["relay.auth-refreshed", "relay.two-way", "relay.leave-logout"])

    def test_two_peers(self):
        self.run_probe()

    def test_reject_wrong_message(self):
        self.run_probe("wrong")

    def test_no_error_leak(self):
        self.run_probe("error")

    def test_requires_confirmation(self):
        self.run_probe(confirm=False)

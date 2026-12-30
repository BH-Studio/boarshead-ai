"""Offline account ownership, lifecycle, endpoint and evidence controls."""
import contextlib
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project-template/Tools/BH"))
import nakama_lan as lan
sys.path.pop(0)

HOST = "10.40.1.7"
ENDPOINT = HOST + ":7350"
CONFIG = dict(version=1, host=HOST, port=7350, allow_plaintext=True)


class Fixture:
    """Model exactly the account operations. No network or server keys needed."""
    host, port = HOST, 7350

    def __init__(self, fault=""):
        self.fault = fault
        self.accounts = []
        self.removed = []
        self.calls = []

    def send(self, method, path, auth=None, payload=None, expected=200):
        self.calls.append((method, path))
        if path == "/healthcheck":
            assert method == "GET" and auth is None
            return {} if self.fault != "bad-health" else {"not": "nakama"}
        if "?create=true" in path:
            assert auth.startswith("Basic ")
            if self.fault == "lost-response" and self.accounts:
                raise TimeoutError("secret-key")
            user = {"username": path.split("=")[-1], "id": str(uuid.uuid4())}
            self.accounts.append({"user": user, "custom_id": payload["id"]})
            n = str(len(self.accounts))
            return dict(created=self.fault != "existing", token="session-private" + n,
                        refresh_token="refresh-private" + n)
        if path == lan.API + "/session/refresh":
            if self.fault == "refresh":
                raise lan.Unavailable
            n = payload["token"][-1]
            return dict(token="refreshed-private" + n, refresh_token="again-private" + n)
        if path == lan.API:
            assert auth.startswith("Bearer ")
            n = int(auth[-1])
            if method == "GET":
                account = self.accounts[n-1]
                if self.fault == "custom":
                    return dict(account, custom_id="another")
                if self.fault == "user":
                    return dict(account, user=dict(account["user"], username="another"))
                if self.fault == "switch" and "refreshed-private" in auth:
                    return dict(account, user=dict(account["user"], id=str(uuid.uuid4())))
                return account
            assert method == "DELETE"
            if self.fault == "deletion" and n == 2:
                raise OSError("sensitive")
            self.removed.append(n)
            return {}
        if path == lan.CUSTOM + "?create=false":
            assert expected == 404 and auth.startswith("Basic ")
            assert payload["id"] == self.accounts[self.removed[-1]-1]["custom_id"]
            return dict(code=5 if self.fault != "unknown" else 0)
        raise AssertionError("unexpected request")


class Lan(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.root = Path(private.name).resolve()
        self.path = self.root / "profile.json"
        self.path.write_text(json.dumps(CONFIG))
        self.out = self.root / "evidence"
        self.args = ["--profile", str(self.path), "--endpoint", ENDPOINT, "--out", str(self.out)]
        env = patch.dict(os.environ, BH_NAKAMA_TEST_KEY="secret-key")
        env.start()
        self.addCleanup(env.stop)
        os.environ.pop("BH_RUN", None)
        os.environ.pop("BH_RESULT", None)

    def test_private_addresses_and_explicit_endpoint(self):
        for addr in ["10.0.1.2", "172.16.0.3", "172.31.0.4", "192.168.1.5", "127.0.0.1"]:
            self.path.write_text(json.dumps(dict(CONFIG, host=addr)))
            self.assertEqual(lan.profile(self.path, addr + ":7350")[:2], (addr, 7350))
            with self.assertRaises(ValueError):
                lan.profile(self.path, ENDPOINT)

    def test_invalid_destinations(self):
        for addr in ["example.org", "10.1.2.3/path", "127.1", "172.32.0.2", "192.0.2.1", "::1",
                     "127.0.0.2", "169.254.1.2", "10.0.0.255", "010.0.0.1", "0.0.0.0", "224.1.1.1"]:
            self.path.write_text(json.dumps(dict(CONFIG, host=addr)))
            with self.subTest(addr=addr), self.assertRaises(ValueError):
                lan.profile(self.path, addr + ":7350")

    def test_profile_rejects_secrets_coercion_duplicates_and_wrong_port(self):
        for update in [dict(key="unknown"), dict(allow_plaintext=False), dict(allow_plaintext=1),
                       dict(port=7351), dict(port="7350"), dict(version=True)]:
            self.path.write_text(json.dumps(dict(CONFIG, **update)))
            with self.assertRaises(ValueError):
                lan.profile(self.path, f"{HOST}:{update.get('port',7350)}")
        self.path.write_text('{"version":1,' + json.dumps(CONFIG)[1:])
        with self.assertRaises(ValueError):
            lan.profile(self.path, ENDPOINT)

    def test_local_paths(self):
        with self.assertRaises(ValueError):
            lan.private(Path("relative"))
        with self.assertRaises(ValueError):
            lan.private(lan.REPO / "results")
        os.link(self.path, self.root / "copy")
        with self.assertRaises(ValueError):
            lan.profile(self.path, ENDPOINT)

    def test_no_redirect_following_or_unbounded_reply(self):
        for code, raw in [(302, b'{}'), (200, b'a' * (lan.LIMIT+1)), (200, b'{"x":1,"x":1}')]:
            reply = Mock(status=code)
            reply.read.return_value = raw
            with patch.object(lan.http.client, "HTTPConnection") as conn:
                conn.return_value.getresponse.return_value = reply
                with self.assertRaises((ValueError, lan.Unavailable)):
                    lan.Client(HOST,7350).send("GET","/healthcheck")
                conn.assert_called_once_with(HOST,7350,timeout=5)
                conn.return_value.request.assert_called_once()
                conn.return_value.close.assert_called_once()

    def invoke(self, fault="", *, live=True, expected=0, wire=None):
        service = Fixture(fault)
        captured = io.StringIO()
        with patch.object(lan, "Client", return_value=service), patch.object(lan, "dependency"), \
                patch.object(lan.nakama_wire, "relay", side_effect=wire, return_value=lan.WIRE), \
                contextlib.redirect_stdout(captured), contextlib.redirect_stderr(captured):
            code = lan.main(self.args + (["--confirm-disposable"] if live else []))
        self.assertEqual(code, expected, captured.getvalue())
        raw = captured.getvalue() + "".join(p.read_text() for p in self.out.iterdir())
        for secret in ["secret-key", "sensitive", "session-private", "refreshed-private", "refresh-private",
                       HOST, *[r["custom_id"] for r in service.accounts]]:
            self.assertNotIn(secret, raw)
        self.stamp = lan.sha(self.out / lan.INDEX)
        self.info = lan.verify(self.out, self.stamp)
        return service

    def test_health_has_no_account_or_key_operations(self):
        with patch.object(lan, "credentials") as creds:
            service = self.invoke(live=False)
            creds.assert_not_called()
        self.assertEqual(service.calls, [("GET", "/healthcheck")])
        self.assertEqual(self.info["observations"], lan.HEALTH)

    def test_invalid_health_stops_before_auth(self):
        self.assertFalse(self.invoke("bad-health", expected=3).accounts)

    def test_missing_key_is_blocked(self):
        del os.environ["BH_NAKAMA_TEST_KEY"]
        self.assertFalse(self.invoke(expected=2).accounts)
        with patch.object(sys.stdin, "isatty", return_value=False), self.assertRaises(lan.Unavailable):
            lan.credentials(True)

    def test_complete_pair_and_private_receipt(self):
        service = self.invoke()
        self.assertEqual(service.removed, [2, 1])
        self.assertEqual(self.info["observations"], lan.RELAY)
        self.assertEqual(self.info["wire"], lan.WIRE)
        self.assertEqual(self.info["deleted"], 2)

    def test_existing_account_not_deleted(self):
        self.assertEqual(self.invoke("existing", expected=3).removed, [])
        self.assertEqual(self.info["cleanup"], "unresolved")

    def test_wrong_owner_stops_cleanup(self):
        self.assertFalse(self.invoke("custom", expected=3).removed)

    def test_wrong_username_stops_cleanup(self):
        self.assertFalse(self.invoke("user", expected=3).removed)

    def test_refresh_switch_retains_only_original_identity_for_cleanup(self):
        self.assertEqual(self.invoke("switch", expected=3).removed, [1])
        self.assertEqual(self.info["stage"], "refresh-1")

    def test_lost_second_response_still_cleans_first(self):
        self.assertEqual(self.invoke("lost-response", expected=3).removed, [1])
        self.assertEqual(self.info["cleanup"], "unresolved")

    def test_empty_or_interrupted_relay_cleans_both(self):
        self.assertEqual(self.invoke(expected=3, wire=KeyboardInterrupt).removed, [2, 1])
        self.assertEqual(self.info["cleanup"], "clear")

    def test_deletion_failure_still_attempts_other_user(self):
        self.assertEqual(self.invoke("deletion", expected=3).removed, [1])
        self.assertEqual(self.info["deleted"], 1)
        self.assertEqual(self.info["stage"], "cleanup")

    def test_absence_needs_a_real_not_found(self):
        self.invoke("unknown", expected=3)
        self.assertEqual(self.info["deleted"], 0)
        self.assertEqual(self.info["cleanup"], "unresolved")

    def test_offline_recheck_requires_exact_files_and_trusted_stamp(self):
        self.invoke()
        with patch.object(lan, "Client") as dial, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lan.main(["--verify", str(self.out), "--manifest-sha256", self.stamp]), 0)
            dial.assert_not_called()
        with self.assertRaises(ValueError):
            lan.verify(self.out, "a"*64)
        extra = self.out / "extra"
        extra.touch()
        with self.assertRaises(ValueError):
            lan.verify(self.out, self.stamp)
        extra.unlink()
        (self.out / "summary.json").write_text("{}")
        with self.assertRaises(ValueError):
            lan.verify(self.out, self.stamp)

    def test_no_reuse_or_implicit_game_execution(self):
        with patch.object(lan, "Client") as dial, contextlib.redirect_stderr(io.StringIO()):
            with patch.dict(os.environ, BH_RESULT="unused"):
                self.assertEqual(lan.main(self.args), 3)
            self.out.mkdir()
            self.assertEqual(lan.main(self.args), 3)
            dial.assert_not_called()


if __name__ == "__main__":
    unittest.main()

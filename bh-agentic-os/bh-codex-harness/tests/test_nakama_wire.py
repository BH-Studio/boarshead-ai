"""Offline protocol assertions. No live API or third-party package is needed."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project-template/Tools/BH"))
import nakama_wire as wire
sys.path.pop(0)

PEERS = [dict(token="token-a", user_id="a"), dict(token="token-b", user_id="b")]


class Socket:
    """Minimal scripted match service. The second client loses its first socket."""

    def __init__(self, clients, fault):
        self.clients, self.fault, self.inbox = clients, fault, []
        self.closed = self.left = False
        self.mid = "fixture."
        self.index = len(clients)
        sid = 1 if self.index == 2 and fault == "old" else self.index
        self.identity = dict(user_id="b" if clients else "a", session_id=f"s{sid}")
        clients.append(self)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.closed = True
        if self.index == 1 and not self.left:
            prior = self.identity if self.fault != "wrong-leave" else self.clients[0].identity
            for update in [dict(joins=[self.identity]), dict(leaves=[prior])]:
                self.clients[0].inbox.append(dict(match_presence_event=dict(match_id=self.mid, **update)))

    def recv(self, timeout):
        assert 0 < timeout <= wire.TIMEOUT
        return json.dumps(self.inbox.pop(0))

    def send(self, raw):
        msg = json.loads(raw)
        if "match_data_send" in msg:
            packet = dict(msg["match_data_send"], presence=self.identity)
            if self.index == 2:
                assert self.clients[1].sent == packet["data"]
            self.sent = packet["data"]
            target = self.clients[1 if not self.index else 0]
            if self.fault == "error":
                target.inbox.append({"error": {"message": "secret-data"}})
                return
            if self.fault in ("match_id", "data", "op_code"):
                packet[self.fault] = "wrong"
            if self.fault in ("user_id", "session_id"):
                packet["presence"] = dict(self.identity, **{self.fault: "wrong"})
            target.inbox.append(dict(match_data=packet))
        elif "match_leave" in msg:
            assert msg["match_leave"]["match_id"] == self.mid
            self.left = True
            self.inbox.append(dict(cid=msg["cid"] if self.fault != "ack" else "other"))
        else:
            if self.index:
                assert msg["match_join"]["match_id"] == self.mid
            else:
                assert "match_create" in msg
            members = [self.clients[0].identity] if self.index and self.fault != "missing" else []
            match = dict(match_id=self.mid, self=self.identity, presences=members,
                         authoritative=self.fault == "authority")
            self.inbox.append(dict(cid=msg["cid"], match=match))


class Wire(unittest.TestCase):
    def exercise(self, fault=""):
        self.clients, self.stages = [], []

        def connect(host, port, token):
            self.assertEqual((host, port), ("127.0.0.1", 7350))
            self.assertEqual(token, PEERS[int(bool(self.clients))]["token"])
            return Socket(self.clients, fault)

        with patch.object(wire, "_connect", side_effect=connect):
            try:
                return wire.relay("127.0.0.1", 7350, PEERS, self.stages.append)
            finally:
                self.assertTrue(all(client.closed for client in self.clients))

    def test_relay_reconnect_and_receiver_dedup(self):
        self.assertEqual(self.exercise(), dict(connections=3, deliveries=2, applications=1))
        self.assertEqual([client.left for client in self.clients], [True, False, True])
        self.assertEqual(self.stages[-1], "wire-leave")

    def test_wrong_message_stops_before_retry(self):
        for name in ("match_id", "user_id", "session_id", "op_code", "data"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.exercise(name)
            self.assertEqual(self.stages[-1], "wire-two-way")

    def test_relay_identity_and_departure(self):
        for fault in ("authority", "missing", "wrong-leave", "old", "ack"):
            with self.subTest(fault=fault), self.assertRaises(ValueError):
                self.exercise(fault)

    def test_realtime_error_is_private(self):
        with self.assertRaises(ValueError) as caught:
            self.exercise("error")
        self.assertNotIn("secret-data", str(caught.exception))

    def test_invalid_or_duplicate_identities_never_connect(self):
        with patch.object(wire, "_connect") as connect:
            for key, val in [("user_id", "a"), ("token", "token-a"), ("token", "x\nheader")]:
                with self.assertRaises(ValueError):
                    wire.relay("127.0.0.1", 7350, [PEERS[0], dict(PEERS[1], **{key: val})], lambda s: None)
            connect.assert_not_called()

    def test_no_hostname_or_console(self):
        with patch.object(wire, "_connect") as connect:
            for host, port in [("localhost", 7350), ("127.0.0.1", 7351), ("::1", 7350),
                               ("192.0.2.1", 7350), ("10.1.2.3@site", 7350)]:
                with self.assertRaises(ValueError):
                    wire.relay(host, port, PEERS, lambda s: None)
            connect.assert_not_called()

    def test_bounded_messages_and_noise(self):
        ws = Mock()
        for raw in (b"{}", "x" * (wire.LIMIT + 1), '{"cid":"1","cid":"1"}', "null"):
            ws.recv.return_value = raw
            with self.assertRaises(ValueError):
                wire._receive(ws, cid="1")
        ws.recv.return_value = '{"notifications":{}}'
        ws.recv.reset_mock()
        with self.assertRaises(TimeoutError):
            wire._receive(ws, "match_data")
        self.assertEqual(ws.recv.call_count, 32)

    def test_client_pins_and_credential_location(self):
        package, dial = SimpleNamespace(__version__="16.0"), Mock()
        with patch.dict(sys.modules, {"websockets": package, "websockets.sync.client": SimpleNamespace(connect=dial)}):
            wire._connect("127.0.0.1", 7350, "fixture")
            args, kwargs = dial.call_args
            self.assertEqual(args, ("ws://127.0.0.1:7350/ws?format=json&status=false",))
            self.assertEqual(kwargs["additional_headers"], {"Authorization": "Bearer fixture"})
            self.assertIsNone(kwargs["proxy"])
            self.assertEqual(kwargs["max_size"], wire.LIMIT)
            package.__version__ = "other"
            with self.assertRaises(ValueError):
                wire._connect("127.0.0.1", 7350, "fixture")
            self.assertEqual(dial.call_count, 1)


if __name__ == "__main__":
    unittest.main()

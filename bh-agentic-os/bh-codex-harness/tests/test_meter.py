"""Offline CLI telemetry fixtures. No model, host account, or network is used."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "project-template/Tools/BH"))
import meter


def done(i=60, o=10, **usage):
    return dict(type="turn.completed", usage=dict(input_tokens=i, output_tokens=o, **usage))


def record(usage, unit="U1", role="worker", repair=False):
    return dict(usage=usage, unit=unit, role=role, model="requested", repair=repair,
                status="done", duration_ms=20)


class Meter(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "stdout"

    def stream(self, *events):
        self.path.write_bytes(b"\n".join(e if isinstance(e, bytes) else json.dumps(e).encode()
                                         for e in events))
        return meter.parse_events(self.path)

    def test_only_count_terminal_turns(self):
        event = done(cached_input_tokens=50, reasoning_output_tokens=7)
        start = dict(type="turn.started")
        result = self.stream(dict(type="thread.started", model="gpt-6.2-sol"), start,
                             dict(event, type="item.completed", model="fiction", text="private"),
                             event, start, event, dict(event, type="thread.completed"))
        self.assertEqual(result, dict(complete=True, reason="", turns=2, model="gpt-6.2-sol",
                                      input_tokens=120, output_tokens=20,
                                      cached_input_tokens=100, reasoning_output_tokens=14))
        self.assertEqual(meter.summary([record(result)], 200)["total_tokens"], 140)

    def test_optional_breakdowns_and_model(self):
        usage = self.stream(dict(done(), model="one"), dict(done(0, 0, cached_input_tokens=0),
                                                             model="two"))
        self.assertTrue(usage["complete"])
        self.assertIsNone(usage["model"])
        self.assertIsNone(usage["cached_input_tokens"])
        self.assertIsNone(usage["reasoning_output_tokens"])
        self.assertTrue(self.stream(done(0, 0))["complete"])

    def test_missing_partial_invalid_and_error(self):
        self.assertFalse(meter.parse_events(self.path)["complete"])
        for bad in (b"partial private", b"\xff", b"[]", b'{"type": "error", "type": "other"}',
                    dict(type="turn.started"), dict(type="turn.failed"),
                    dict(type="error", message="private"), dict(type="turn.completed"),
                    done(True), done(-1), done(o=2.2), done(cached_input_tokens=61),
                    done(reasoning_output_tokens=11)):
            with self.subTest(bad=bad):
                partial = self.stream(done(), bad)
                self.assertFalse(partial["complete"])
                self.assertGreaterEqual(partial["input_tokens"], 60)
                self.assertNotIn("private", str(partial))
        self.assertFalse(self.stream()["complete"])
        with patch.object(meter, "LINE_LIMIT", 128):
            large = self.stream(b"x" * 2048, done())
        self.assertFalse(large["complete"])
        self.assertEqual(large["input_tokens"], 60)

    def test_duplicate_completion(self):
        event = dict(done(), turn_id="repeat")
        for events in ((event, event), (dict(type="turn.started"), done(), done())):
            usage = self.stream(*events)
            self.assertFalse(usage["complete"])
            self.assertEqual(usage["turns"], 1)
            self.assertEqual(usage["input_tokens"], 60)

    def test_group_and_pending(self):
        usage = self.stream(done())
        rows = [record(usage), record(usage, repair=True), record(None, "review", "verdict")]
        result = meter.summary(rows, 145)
        self.assertEqual(result["warnings"], [70, 85, 95])
        self.assertEqual(result["calls"], 3)
        self.assertEqual(result["duration_ms"], 60)
        self.assertEqual(result["incomplete"], 1)
        self.assertEqual(result["repairs"], 1)
        self.assertEqual(result["by_unit"]["U1"]["total_tokens"], 140)
        self.assertEqual(result["by_role"]["verdict"]["incomplete"], 1)
        self.assertIsNone(result["cached_input_tokens"])

    def test_integer_thresholds(self):
        for tokens, expected in [(69, []), (70, [70]), (85, [70, 85]), (95, [70, 85, 95]),
                                 (101, [70, 85, 95])]:
            rows = [record(self.stream(done(tokens, 0)))]
            self.assertEqual(meter.summary(rows, 100)["warnings"], expected)
            self.assertEqual(meter.summary(rows, None)["warnings"], [])
        for bad in (0, -1, True, "100", 1.5):
            with self.assertRaises(ValueError):
                meter.summary([], bad)
        self.assertEqual(meter.summary([], None)["total_tokens"], 0)

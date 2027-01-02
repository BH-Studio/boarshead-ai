"""Autonomous design triage and correction prompts. No accounts, Git or live workers."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import independent
import runners
from common import Stop, digest
sys.path.pop(0)


class DesignAssessment(unittest.TestCase):
    def setUp(self):
        self.package = lab.read(lab.LAB / "package.json")
        self.path = self.package["units"][0]["paths"][0]
        self.fix = dict(id="B1", criterion="Neutral", path=self.path,
                        detail="Held input survives reset", reproducer="Hold, reset, sample")
        self.change = dict(id="D1", detail="Two modules claim reset authority",
                           impact="Lifecycle order becomes ambiguous", options="Choose one reset owner")
        self.clean = dict(verdict="PASS", criteria=["Neutral", "Specific", "Inspect"],
                          human_pending=["Inspect"], specification="Covered", quality="Checked",
                          findings=[], resolved=[], design_changes=[])

    def assess(self, **updates):
        return independent.assess(dict(self.clean, **updates), self.package, set(), [self.path])

    def test_mixed_assessment_queues_only_fixable_items(self):
        verdict, units = self.assess(verdict="ISSUES", findings=[self.fix], design_changes=[self.change])
        self.assertEqual(verdict["verdict"], "ISSUES")
        self.assertEqual(units, {"B1": ["U1"]})
        self.assertEqual(len(verdict["findings"]), 1)
        self.assertIn("B1", verdict["findings"][0])
        self.assertNotIn("D1", verdict["findings"][0])

    def test_design_hold_and_missing_proof_are_distinct(self):
        verdict, units = self.assess(verdict="DESIGN_HOLD", design_changes=[self.change])
        self.assertEqual((verdict["verdict"], units), ("BLOCKED", {}))
        blocked, _ = self.assess(verdict="BLOCKED", specification="Baseline missing")
        self.assertEqual(blocked["verdict"], "BLOCKED")
        for fields in (dict(design_changes=[self.change]), dict(verdict="DESIGN_HOLD"),
                       dict(verdict="DESIGN_HOLD", design_changes=[self.change], findings=[self.fix]),
                       dict(verdict="ISSUES", design_changes=[self.change])):
            with self.subTest(fields=fields), self.assertRaises(Stop):
                self.assess(**fields)

    def test_rejects_ambiguous_or_incomplete_decisions(self):
        for changes in ([self.change, self.change], [dict(self.change, id="B1")],
                        [dict(self.change, id="bad id")], [dict(self.change, impact="  ")],
                        [dict(self.change, options="")], [dict(self.change, auto_approved=True)]):
            with self.subTest(changes=changes), self.assertRaises(Stop):
                self.assess(verdict="ISSUES", findings=[self.fix], design_changes=changes)
        with self.assertRaises(Stop):
            independent.assess(dict(self.clean, verdict="DESIGN_HOLD", design_changes=[self.change]),
                               self.package, {"B1"}, [self.path])

    def test_packet_preserves_deferred_design_separately_from_repairs(self):
        holds = [dict(self.change, source="Reviewer")]
        prior = dict(assessment=dict(findings=[self.fix]))
        run = SimpleNamespace(m=self.package, plan=dict(base="abc", baseline={}),
                              data=dict(reviews=[prior], design_holds=holds))
        with tempfile.TemporaryDirectory() as tmp, patch.object(independent, "ROOT", Path(tmp)), \
                patch.object(independent, "safe", side_effect=lambda p: p), \
                patch("evidence.safe", side_effect=lambda p: p):
            file = Path(tmp) / self.path
            file.parent.mkdir(parents=True)
            file.write_bytes(b"candidate")
            skill = Path(tmp) / ".agents/skills/bh-review/SKILL.md"
            skill.parent.mkdir(parents=True)
            skill.write_text("Review approved scope.")
            run.exact = lambda: {self.path: "100644:" + digest(file.read_bytes())}
            prompt = independent.packet(run, dict(artifacts=[]))
        packet = json.loads(prompt.removeprefix(independent.INSTRUCTIONS))
        self.assertEqual(packet["outstanding"], [self.fix])
        self.assertEqual(packet["design_holds"], holds)

    def test_only_archived_proof_can_omit_classification(self):
        receipt = dict(plan="plan", candidate="candidate")
        old = self.clean.copy()
        del old["design_changes"]
        with self.assertRaises(Stop):
            independent.assess(old, self.package, set(), [self.path])
        evidence = dict(kind="isolated-codex", role="verdict", isolation="ephemeral-read-only-text-only",
                        base="abc", plan="plan", candidate="candidate", receipt="full",
                        portable_receipt=digest(receipt), invocation="review",
                        proof=dict(response=digest(old), session="b" * 64),
                        prior=[dict(id="write", role="worker", session="a" * 64)])
        paper = dict(provenance=evidence, receipt="full", assessment=old, independent=True,
                     units={}, verdict=self.assess()[0])
        independent.verify_paper(paper, self.package, [self.path], receipt, "abc", set())
        evidence["assessment_version"] = 2
        with self.assertRaises(Stop):
            independent.verify_paper(paper, self.package, [self.path], receipt, "abc", set())
        paper["assessment"] = self.clean
        evidence["proof"]["response"] = digest(self.clean)
        independent.verify_paper(paper, self.package, [self.path], receipt, "abc", set())
        for version in (1, 3, "2", None):
            evidence["assessment_version"] = version
            with self.subTest(version=version), self.assertRaisesRegex(Stop, "unknown assessment version"):
                independent.verify_paper(paper, self.package, [self.path], receipt, "abc", set())
        del evidence["assessment_version"]
        with self.assertRaisesRegex(Stop, "missing assessment version"):
            independent.verify_paper(paper, self.package, [self.path], receipt, "abc", set())

    def test_worker_gets_regression_duties_and_no_redesign_grant(self):
        review = dict(verdict=dict(verdict="ISSUES", findings=["B1 reset"]),
                      assessment=dict(design_changes=[self.change]))
        context = runners.compact_context("abc", review=review)
        self.assertEqual(context["design_hold_count"], 1)
        self.assertNotIn(self.change["options"], json.dumps(context))
        policy = dict(mode="enhanced", autonomous=True, speed="default",
                      worker=dict(model="fixture", effort="high"))
        def answer(item, args, target, seconds, prompt):
            lab.write(target / "response.json", dict(outcome="IMPLEMENTED", summary="Fixed", limitations=[]))
            return 0

        with tempfile.TemporaryDirectory() as tmp, patch.object(runners, "safe", side_effect=lambda p: p), \
                patch.object(runners, "bindings", return_value={"codex": dict(args=[])}), \
                patch.object(runners, "launch", side_effect=answer) as launch:
            folder = Path(tmp) / "agent"
            runners.agent("worker", self.package, self.package["units"][0], context, 10,
                          policy=policy, folder=folder)
            prompt = launch.call_args.args[-1]
            for phrase in ("regression coverage", "pinned checks", "DESIGN_CONFLICT",
                           "BLOCKED", "Leave design_changes for the Designer"):
                self.assertIn(phrase, prompt)

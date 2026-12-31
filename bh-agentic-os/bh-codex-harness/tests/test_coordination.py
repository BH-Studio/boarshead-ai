"""Exercise a real overlay install, exchange and committed acceptance summaries offline."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

import test_harness as lab

sys.path.insert(0, str(lab.DIST))
from examples.coordination import run as demo
sys.path.pop(0)


class RoundTrip(unittest.TestCase):
    def test_two_installs_rehearsal_consumes_delivered_commit(self):
        with tempfile.TemporaryDirectory() as folder:
            result = demo.exercise(Path(folder))
            self.assertEqual(result["status"], "PASS")
            self.assertEqual(result["provider"], result["consumer_pin"])
            self.assertTrue(result["ignored_later_revision"])


class Coordination(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.game, self.provider, self.registry = demo.setup(self.work)
        self.spec = lab.read(demo.HERE / "request.json")

    def start(self):
        path = self.work / "request.json"
        demo.write(path, self.spec)
        issue = demo.fmr(self.game, "request", self.registry, path)
        demo.transfer(self.game, self.provider, self.registry, issue)
        return issue

    def prepare(self):
        self.start()
        demo.write(self.provider / "Orbit/orbit.py", demo.NEW)
        demo.write(self.provider / demo.API, "Updated contract")
        demo.verify(self.provider, self.provider / "Orbit/orbit.py")
        demo.commit(self.provider)

    def deliver(self, version="1.1.0", api=demo.API, evidence=demo.PROOF):
        return demo.fmr(self.provider, "deliver", demo.KEY, "--version", version, "--api", api,
                        "--evidence", evidence, *demo.WHO)

    def received(self):
        self.prepare()
        reply = self.deliver()
        demo.transfer(self.provider, self.game, self.registry, reply)
        return demo.fmr(self.game, "show", demo.KEY)["data"]["response"]

    def test_discovery_and_classification(self):
        original = self.registry.read_bytes()
        label = self.spec["capability"]
        result = demo.bh(self.game, "classify", label, "--purpose", "capability", "--registry", self.registry)
        self.assertEqual(result["discovery"]["candidates"][0]["owner"], "BHF-Orbit")
        self.assertEqual(result["layers"], ["module"])
        self.assertEqual(demo.bh(self.game, "registry", "impact", self.registry, "Orbit")
                         ["consumers"][0]["status"], "current")
        self.assertEqual(original, self.registry.read_bytes())

    def test_new_module_request_and_provider_decline(self):
        self.spec.update(module="Clock", path="Clock", capability="integer tick", kind="create")
        self.start()
        reply = demo.fmr(self.provider, "decline", demo.KEY, "--reason", "Review scope", *demo.WHO)
        demo.transfer(self.provider, self.game, self.registry, reply)
        self.assertEqual(demo.fmr(self.game, "list")[0]["status"], "declined")
        with self.assertRaisesRegex(ValueError, "wrong FMR phase"):
            self.deliver()

    def test_promotion_with_local_owner_and_two_known_consumers(self):
        registry = lab.read(self.registry)
        registry["repositories"].append(dict(id="Scout", repository="Example/Scout", role="game"))
        demo.write(self.registry, registry)
        source = lab.read(lab.LAB / "package.json")["placements"][0]["module"]
        demo.write(self.game / ".bh/modules.json", dict(version="1.0.0", modules=[source]))
        self.spec.update(module=source["id"], path=source["id"], layer="framework", kind="promote",
                         capability=source["capabilities"][0], consumers=["Pilot", "Scout"])
        self.assertEqual(self.start()["next_project"], self.provider.name)

    def test_request_preserves_ignored_active_state_and_dirty_work(self):
        active = self.game / ".bh/runtime/active.json"
        demo.write(active, "fixture marker")
        demo.write(self.game / "working.txt", "unrelated work")
        self.start()
        self.assertEqual(active.read_text(), "fixture marker")
        self.assertEqual(demo.run(self.game, "git", "status", "--porcelain"), "?? working.txt")
        self.assertFalse((self.game / "Orbit").exists())

    def test_coordinator_lock_excludes_other_writer(self):
        locked = self.game / ".bh/runtime/lock"
        demo.write(locked, "fixture")
        with self.assertRaisesRegex(ValueError, "another writer"):
            self.start()
        self.assertEqual(locked.read_text(), "fixture")

    def test_release_identity_files_and_clean_commit(self):
        self.prepare()
        for version in ("1.0.0", "0.9.0", "next"):
            with self.assertRaisesRegex(ValueError, "newer version|major.minor.patch"):
                self.deliver(version)
        for api, reason in (("AGENTS.md", "API outside"), ("../AGENTS.md", "unsafe"),
                            ("Orbit/Missing", "missing evidence")):
            with self.assertRaisesRegex(ValueError, reason):
                self.deliver(api=api)
        demo.write(self.provider / demo.API, "uncommitted")
        with self.assertRaisesRegex(ValueError, "clean game worktree"):
            self.deliver()
        self.assertEqual(demo.fmr(self.provider, "list")[0]["status"], "requested")

    def test_summary_must_cover_criteria_in_order_and_match_subject(self):
        self.prepare()
        path = self.provider / demo.PROOF
        good = lab.read(path)
        first, *rest = good["checks"]
        cases = [dict(good, subject="0"*64), dict(good, checks=rest),
                 dict(good, checks=[*rest, first])]
        cases.extend(dict(good, checks=[dict(first, **changes), *rest]) for changes in
                     (dict(criterion=True), dict(status="FAIL"), dict(observed="")))
        for data in cases:
            demo.write(path, data)
            demo.commit(self.provider)
            with self.assertRaisesRegex(ValueError, "different request|acceptance|ordered PASS|printable"):
                self.deliver()
        self.assertEqual(demo.fmr(self.provider, "list")[0]["status"], "requested")

    def test_reject_bad_pin_and_return_rejection(self):
        response = self.received()
        demo.write(self.game / demo.PROOF, lab.read(self.provider / demo.PROOF))
        demo.commit(self.game)
        args = ("integrate", demo.KEY, "--pin", demo.PIN, "--evidence", demo.PROOF, *demo.WHO)
        with self.assertRaisesRegex(ValueError, "different request or stage"):
            demo.fmr(self.game, *args)
        demo.verify(self.game, self.provider / "Orbit/orbit.py")
        for fields in (dict(commit="a"*40), dict(version="1.2.0"), dict(module="Other")):
            bad = dict(module="Orbit", version=response["version"], commit=response["commit"])
            demo.write(self.game / demo.PIN, {**bad, **fields})
            demo.commit(self.game)
            with self.assertRaisesRegex(ValueError, "pin differs"):
                demo.fmr(self.game, *args)
        rejection = demo.fmr(self.game, "reject", demo.KEY, "--reason", "Regression", *demo.WHO)
        self.assertEqual(demo.transfer(self.game, self.provider, self.registry, rejection)["status"], "rejected")
        with self.assertRaisesRegex(ValueError, "no usable delivery"):
            demo.fmr(self.provider, "propose", self.registry, demo.KEY)

    def test_proposal_preserves_unmigrated_consumers(self):
        base = lab.read(self.registry)
        base["repositories"].append(dict(id="Scout", repository="Example/Scout", role="game"))
        base["pins"].append(dict(base["pins"][0], consumer="Scout"))
        demo.write(self.registry, base)
        response = self.received()
        proposed = demo.fmr(self.game, "propose", self.registry, demo.KEY)
        self.assertEqual(proposed["modules"][0]["commit"], response["commit"])
        self.assertEqual(proposed["pins"], base["pins"])
        self.assertEqual(lab.read(self.registry), base)


class Routing(unittest.TestCase):
    def test_worker_guidance_uses_architecture_page_only(self):
        from unittest.mock import patch
        sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
        import runners
        sys.path.pop(0)
        package = lab.read(lab.LAB / "package.json")
        seen = []

        def capture(item, args, folder, seconds, prompt):
            seen.append(prompt)
            lab.write(folder / "response.json", dict(outcome="BLOCKED", summary="Fixture", limitations=[]))
            return 0

        with tempfile.TemporaryDirectory() as tmp, patch.object(runners, "bindings",
                return_value={"codex": dict(args=[])}), patch.object(runners, "safe", side_effect=lambda p: p), \
                patch.object(runners, "launch", side_effect=capture):
            for area in ("Design", "Architecture"):
                package["knowledge"].append(dict(area=area, name="FrameworkDependencies", text="Example"))
                runners.agent("worker", package, package["units"][0], {}, 10, folder=Path(tmp) / area)
        self.assertNotIn("bh-coordination", seen[0])
        self.assertIn("bh-coordination", seen[1])
        self.assertIn("without crossing repositories", seen[1])
        self.assertIn("No Git writes", seen[1])

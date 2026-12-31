"""Keep planned work discoverable without turning it into a dependency."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest

from test_registry import registry, common, lab
from test_coordination import demo


def snapshot(path):
    plan = dict(id="Clock", owner="BHF-Orbit", path="Time/Clock", layer="module",
                capabilities=["integer tick", "clock sampling"])
    return dict(lab.read(path), version="1.1.0", planned=[plan])


class Planned(unittest.TestCase):
    def setUp(self):
        self.path = lab.DIST / "examples/coordination/registry.json"
        self.data = snapshot(self.path)

    def test_no_phantom_release(self):
        result = registry.search(registry.validate(self.data), "integer tick", [])
        row = result["candidates"][0]
        self.assertEqual((row["source"], row["path"], row["available"]), ("planned", "Time/Clock", False))
        self.assertFalse(set(row) & {"api", "commit", "version"})
        with self.assertRaises(common.Stop):
            registry.impact(self.data, "Clock")

    def test_no_planned_dependency_or_pin(self):
        for key, field in (("modules", {"depends": ["Clock"]}), ("pins", {"module": "Clock"})):
            data = deepcopy(self.data)
            data[key][0].update(field)
            with self.assertRaises(common.Stop):
                registry.validate(data)

    def test_ownership_collisions(self):
        for changes in (dict(id="orbit"), dict(owner="Pilot"), dict(owner="Missing"), dict(path="Orbit/Sub"),
                        dict(path=".bh/cache"), dict(layer="game"), dict(capabilities=["Orbit Sampling"]),
                        dict(path="../escape"), dict(capabilities=[]), dict(commit="a"*40)):
            data = deepcopy(self.data)
            data["planned"][0].update(changes)
            with self.subTest(changes=changes), self.assertRaises(common.Stop):
                registry.validate(data)

    def test_legacy_and_new_contracts_are_strict(self):
        self.assertEqual(registry.load(self.path)["version"], "1.0.0")
        for bad in (dict(self.data, version="1.0.0"), dict(self.data, planned=[None]),
                    dict(self.data, planned=self.data["planned"] * 513),
                    dict(self.data, planned=self.data["planned"] * 2),
                    dict(lab.read(self.path), version="1.1.0")):
            with self.assertRaises(common.Stop):
                registry.validate(bad)


class Transfer(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.game, self.provider, self.path = demo.setup(self.root)
        self.data = snapshot(self.path)
        demo.write(self.path, self.data)
        self.q = dict(lab.read(demo.HERE / "request.json"), kind="create", module="Clock",
                      capability="integer tick", path="Time/Clock")

    def request(self, **changes):
        f = self.root / "draft.json"
        demo.write(f, dict(self.q, **changes))
        return demo.fmr(self.game, "request", self.path, f)

    def test_owner_and_mirror(self):
        other = self.root / "copy.json"
        lab.write(other, self.data)
        def run(verb, *args):
            return demo.bh(self.game, "registry", verb, self.path, *args)
        self.assertEqual(run("check")["planned"], 1)
        self.assertEqual(run("owner", "BHF-Orbit")["planned"], self.data["planned"])
        self.assertEqual(run("compare", other)["matching_copies"], 1)
        lab.write(other, dict(self.data, planned=[]))
        with self.assertRaisesRegex(ValueError, "registry drift"):
            run("compare", other)
        with self.assertRaisesRegex(ValueError, "unknown framework"):
            run("owner", "Pilot")

    def test_route_rejects_location_layer_capability_and_alias(self):
        for changes in (dict(path="Other"), dict(layer="framework"), dict(capability="unrelated"),
                        dict(path="Other", module="Other")):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.request(**changes)

    def test_create_transfer_and_propose_uses_delivered_api(self):
        issue = self.request()
        demo.transfer(self.game, self.provider, self.path, issue)
        demo.write(self.provider / "Time/Clock/api.md", "Integer clock")
        demo.write(self.provider / "Time/Clock/clock.py", demo.NEW)
        demo.verify(self.provider, self.provider / "Time/Clock/clock.py")
        commit = demo.commit(self.provider)
        delivered = demo.fmr(self.provider, "deliver", demo.KEY, "--version", "1.0.0",
                             "--api", "Time/Clock/api.md", "--evidence", demo.PROOF, *demo.WHO)
        demo.transfer(self.provider, self.game, self.path, delivered)
        result = demo.fmr(self.game, "propose", self.path, demo.KEY)
        self.assertEqual(result["planned"], [])
        self.assertEqual(result["modules"][-1]["commit"], commit)
        self.assertEqual(result["modules"][-1]["capabilities"], ["integer tick"])
        self.assertEqual(result["pins"], self.data["pins"])
        self.assertEqual(lab.read(self.path), self.data)

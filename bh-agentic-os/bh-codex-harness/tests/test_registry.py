"""Read-only framework discovery, graph and consumer impact tests."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

import test_harness as lab

sys.path.insert(0, str(lab.DIST / "project-template/Tools/BH"))
import common
import registry
sys.path.pop(0)


class Registry(unittest.TestCase):
    def setUp(self):
        self.path = lab.DIST / "examples/coordination/registry.json"
        self.data = registry.load(self.path)
        self.orbit = self.data["modules"][0]
        self.pilot = self.data["pins"][0]

    def reject_changes(self, section, **values):
        for key, alternatives in values.items():
            for value in alternatives:
                data = copy.deepcopy(self.data)
                data[section][0][key] = value
                with self.subTest(section=section, key=key, value=value), self.assertRaises(common.Stop):
                    registry.validate(data)

    def add_module(self, name, **changes):
        entry = dict(self.orbit, id=name, path=name, depends=[], api=name + "/api.md", capabilities=[name])
        entry.update(changes)
        self.data["modules"].append(entry)
        return entry

    def test_strict_bounded_file(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "snapshot.json"
            original = self.path.read_bytes()
            for raw in (original.replace(b'"pins":', b'"pins": [], "pins":'),
                        original.replace(b'"module": "Orbit"', b'"module": NaN'),
                        original + b" " * registry.MAX_BYTES, b"[" * 2048 + b"]" * 2048, b"\xff"):
                path.write_bytes(raw)
                with self.assertRaises(ValueError):
                    registry.load(path)
            path.write_bytes(b"\xef\xbb\xbf" + original)
            self.assertEqual(registry.load(path), self.data)
            with self.assertRaises(common.Stop):
                registry.load(path.parent)

    def test_snapshot_shape_and_bounds(self):
        for data in (None, {}, dict(self.data, version="2.0.0"), dict(self.data, repositories=[]),
                     dict(self.data, modules=[None]), dict(self.data, modules=self.data["modules"] * 513),
                     dict(self.data, pins={}), dict(self.data, instructions="extra")):
            with self.assertRaises(common.Stop):
                registry.validate(data)
        self.reject_changes("modules", capabilities=[[], None, ["x"] * 65, ["  "], ["x\ny"], ["x" * 129]],
                            targets=[["native", "Native"], [None]], depends=[None, "Orbit", [[]]])

    def test_repository_identity(self):
        self.reject_changes("repositories", id=["a" * 65, "1", {}, None, "Unconfigured"],
                            role=["maintainer", "framework"],
                            repository=["owner", "/Pilot", "org/.", "../x", "https://host/org/repo",
                                        "org/repo.git", "org/repo/main", "org/repo?token=x"])
        for repo_id, name in [("pilot", "Example/Demo"), ("Other", "example/pilot")]:
            with self.assertRaises(common.Stop):
                registry.validate(dict(self.data, repositories=self.data["repositories"] + [
                    dict(id=repo_id, role="game", repository=name)]))

    def test_module_owner_and_pins(self):
        self.reject_changes("modules", owner=["Pilot", "Elsewhere", "bhf-orbit"], layer=["game", "server"])
        self.reject_changes("pins", consumer=["BHF-Orbit", "Other"], module=["orbit", "Unknown"], flag=[True])
        with self.assertRaises(common.Stop):
            registry.validate(dict(self.data, pins=[self.pilot, self.pilot]))

    def test_version_and_commit(self):
        for key in ("modules", "pins"):
            self.reject_changes(key, version=[None, "v1.0", "1.0.0-rc", "01.2.3", "1.2.x", "1.2.3\n"],
                                commit=["HEAD", "0" * 40, "a" * 39, "B" * 40, "f" * 41, True])

    def test_api_and_path_ownership(self):
        self.reject_changes("modules", api=["Orbit", "Orbit2/api.md", "Orbit/../README", "Orbit/.git/config",
                                            "Orbit/COM1.txt", "Orbit/Out.", "Orbit\\api", "/api.md"])
        for root in [".bh", "Tools/BH", "../Orbit", "Orbit/../Orbit", "D:/Orbit", "/etc", "CON"]:
            with self.assertRaises(common.Stop):
                registry.validate(dict(self.data, modules=[dict(self.orbit, path=root, api=root + "/api")]))

    def test_only_different_repositories_can_share_module_paths(self):
        other = self.add_module("Camera", path="orbit/View", api="orbit/View/api.md")
        with self.assertRaisesRegex(common.Stop, "root collision"):
            registry.validate(self.data)
        self.data["repositories"].append(dict(id="BHF-Visual", role="framework", repository="Example/Visual"))
        other["owner"] = "BHF-Visual"
        self.assertEqual(registry.validate(self.data), self.data)
        for bad in [dict(other, id="orbit"), dict(other, capabilities=["Orbit Sampling"])]:
            with self.assertRaises(common.Stop):
                registry.validate(dict(self.data, modules=[self.orbit, bad]))

    def test_dependency_cycle_layer_and_missing_edge(self):
        clock = self.add_module("Clock", layer="framework")
        self.orbit["depends"] = ["Clock"]
        registry.validate(self.data)
        self.reject_changes("modules", depends=[["Orbit"], ["Other"], ["Clock", "clock"]])
        clock["depends"] = ["Orbit"]
        with self.assertRaisesRegex(common.Stop, "forbidden"):
            registry.validate(self.data)
        clock["layer"] = "module"
        with self.assertRaisesRegex(common.Stop, "cycle"):
            registry.validate(self.data)

    def test_search_shows_both_sources_and_distinguishes_name(self):
        local = lab.read(lab.LAB / "package.json")["placements"][0]["module"]
        local["capabilities"] = ["OrbitSampling"]
        before = copy.deepcopy((self.data, local))
        result = registry.search(self.data, "Orbit sampling", [local])
        remote, game = result["candidates"]
        self.assertEqual((remote["source"], remote["match"], remote["matched_on"]),
                         ("registry", "exact", "capability"))
        self.assertEqual(remote["repository"], "Example/BHF-Orbit")
        self.assertEqual((game["source"], game["match"]), ("local", "approximate"))
        self.assertEqual(result["authority"], "recommendation only")
        by_id = registry.search(self.data, "Orbit", [])["candidates"][0]
        self.assertEqual((by_id["matched_on"], by_id["match"]), ("id", "exact"))
        self.assertEqual((self.data, local), before)

    def test_approximate_and_no_match(self):
        for query in ("sampling", "oribt sampling"):
            self.assertEqual(registry.search(self.data, query, [])["candidates"][0]["match"], "approximate")
        self.assertEqual(registry.search(self.data, "audio", [])["candidates"], [])
        for query in ("", "x" * 129, "\n", None):
            with self.assertRaises(common.Stop):
                registry.search(self.data, query, [])

    def test_consumer_drift_compares_commit_and_version(self):
        for change in ({}, {"version": "0.1.0"}, {"commit": "b" * 40}):
            data = registry.validate(dict(self.data, pins=[dict(self.pilot, **change)]))
            pin = registry.impact(data, "Orbit")["consumers"][0]
            self.assertEqual(pin["status"], "drift" if change else "current")
            self.assertEqual(pin["current_commit"], "a" * 40)
            self.assertTrue(pin["direct"])
        with self.assertRaises(common.Stop):
            registry.impact(self.data, "Unknown")

    def test_transitive_impact_excludes_unrelated_modules(self):
        self.add_module("Clock", layer="framework")
        self.add_module("Angle", depends=["Clock"])
        self.orbit["depends"] = ["Angle", "Clock"]
        self.add_module("Path", depends=["Orbit"])
        self.add_module("Audio")
        self.data["pins"].extend(dict(self.pilot, module=key) for key in ("Audio", "Path"))
        result = registry.impact(registry.validate(self.data), "Clock")
        self.assertEqual(result["dependents"], ["Angle", "Orbit", "Path"])
        self.assertEqual([(p["module"], p["direct"]) for p in result["consumers"]],
                         [("Orbit", False), ("Path", False)])

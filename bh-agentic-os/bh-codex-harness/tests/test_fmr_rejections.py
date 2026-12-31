"""Exercise the installed FMR entry point against two disposable local Git projects."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import test_harness as lab

EXAMPLE = lab.DIST / "examples/coordination"
QUEUE = Path(".bh/runtime/coordination")


def fingerprint(data):
    raw = json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


class RequestRejections(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name).resolve()
        # Ignore user URL rewrites. No operation in this suite needs transport.
        self.env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
        self.game = self.checkout("Pilot")
        self.owner = self.checkout("BHF-Orbit")
        self.registry = self.work / "registry.json"
        self.request = self.work / "request.json"
        self.packet = self.work / "exchange.json"
        shutil.copyfile(EXAMPLE / "registry.json", self.registry)
        self.q = lab.read(EXAMPLE / "request.json")
        self.key = self.q["id"]

    def git(self, root, *args):
        subprocess.run(["git", *args], cwd=root, env=self.env, check=True, timeout=30, capture_output=True)

    def checkout(self, project):
        root = self.work / (project + " repo")
        shutil.copytree(lab.DIST / "project-template", root)
        path = root / ".bh/project.json"
        lab.write(path, dict(lab.read(path), project=project, synthetic=True))
        self.git(root, "init", "-q")
        self.git(root, "config", "core.longpaths", "true")
        self.git(root, "add", "-A")
        self.git(root, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "commit", "-qm", "synthetic checkout")
        return root

    def contents(self):
        return {p: p.read_bytes() for root in [self.game, self.owner] for p in (root / QUEUE).glob("*")}

    def cli(self, root, *args, reject=None):
        before = self.contents()
        result = subprocess.run([sys.executable, "-B", "Tools/BH/bh.py", "fmr", *args], cwd=root,
                                capture_output=True, text=True, env=self.env, timeout=30)
        self.assertEqual(result.returncode, 2 if reject else 0, (args, result.stdout, result.stderr))
        if reject:
            self.assertIn("STOP", result.stderr)
            self.assertIn(reject, result.stderr)
            self.assertEqual(self.contents(), before, "rejected operation changed request history")
        else:
            return json.loads(result.stdout)

    def issue(self):
        lab.write(self.request, self.q)
        info = self.cli(self.game, "request", self.registry, self.request)
        shutil.copyfile(self.game / info["packet"], self.packet)
        self.assertEqual(fingerprint(lab.read(self.packet)["data"]), info["sha256"])
        return info["sha256"]

    def receive(self, expected, reason=None, root=None):
        self.cli(root or self.owner, "receive", self.registry, self.packet, "--expect", expected, reject=reason)

    def alter(self, **changes):
        data = dict(lab.read(self.packet)["data"], **changes)
        value = fingerprint(data)
        lab.write(self.packet, dict(data=data, sha256=value))
        return value

    def denied(self, reason, **changes):
        lab.write(self.request, dict(self.q, **changes))
        self.cli(self.game, "request", self.registry, self.request, reject=reason)

    def second_game(self):
        registry = lab.read(self.registry)
        registry["repositories"].append(dict(id="Scout", role="game", repository="Example/Scout"))
        lab.write(self.registry, registry)

    def test_repeated_request_or_receive_cannot_overwrite_a_packet(self):
        expected = self.issue()
        self.denied("ID already used", priority="low")
        self.receive(expected)
        self.receive(expected, "duplicate or stale")

    def test_direction_and_wrong_owner(self):
        self.denied("unknown provider", owner="Wrong")
        self.denied("distinct provider", owner="Pilot")
        self.denied("unknown game consumer", consumers=["Pilot", "BHF-Orbit"])
        expected = self.issue()
        self.receive(expected, "only provider receives", root=self.game)
        self.cli(self.game, "decline", self.key, *lab.WHO, "--reason", "Fixture", reject="wrong project")

    def test_extension_identity_and_target_loss(self):
        self.denied("registered owner", path="Other")
        self.denied("registered owner", layer="framework")
        self.denied("review removed", targets=["web"])
        self.denied("request type", module="Missing")
        self.denied("request type", kind="create")

    def test_malformed_or_oversize_input(self):
        self.denied("missing or unknown", command="untrusted")
        self.denied("uppercase request ID", id="FMR-../x")
        self.denied("priority", priority="urgent")
        self.denied("acceptance", acceptance=[])
        self.denied("duplicate requirements", requirements=["Step", "step"])
        self.denied("printable", interface="Line\nBreak")
        self.request.write_text('{"id":"FMR-002","id":"FMR-003"}', encoding="utf8")
        self.cli(self.game, "request", self.registry, self.request, reject="duplicate JSON field")
        self.request.write_bytes(b" " * (128 * 1024 + 1))
        self.cli(self.game, "request", self.registry, self.request, reject="oversized")

    def test_new_module_must_have_free_root_and_valid_graph(self):
        self.q.update(kind="create", module="Camera", path="Camera", capability="view smoothing")
        self.second_game()
        self.denied("framework owner", owner="Scout")
        self.denied("reserved module root", path="Tools/BH/Camera")
        self.denied("unsafe", path="../Camera")
        self.denied("root collision", path="Orbit/Camera")
        self.denied("unresolved", depends=["Missing"])
        self.denied("dependency cycle", depends=["Camera"])
        self.denied("forbidden", depends=["Orbit"], layer="framework")

    def test_create_rejects_existing_capability_or_local_identifier(self):
        local = lab.read(lab.LAB / "package.json")["placements"][0]["module"]
        lab.write(self.game / ".bh/modules.json", dict(version="1.0.0", modules=[local]))
        self.q.update(kind="create", module="Clock", path="Clock")
        self.denied("inspect existing capability", capability="Orbit Sampling")
        self.denied("exact match", capability=local["capabilities"][0])
        self.denied("local module already exists", module=local["id"].upper(), capability="new timing")

    def test_promotion_needs_two_games_exact_capability_and_layer_change(self):
        self.second_game()
        local = lab.read(lab.LAB / "package.json")["placements"][0]["module"]
        lab.write(self.game / ".bh/modules.json", dict(version="1.0.0", modules=[local]))
        self.q.update(kind="promote", module=local["id"], path=local["id"],
                      capability=local["capabilities"][0], layer="framework")
        self.denied("two distinct consumers")
        self.denied("duplicate consumers", consumers=["Pilot", "pilot"])
        self.q["consumers"] = ["Pilot", "Scout"]
        self.denied("matching local source", capability=local["id"])
        self.denied("matching local source", layer=local["layer"])
        self.denied("matching local source", module="Missing")

    def test_tampering_and_recomputed_hash_with_wrong_expected_value(self):
        original = self.issue()
        packet = lab.read(self.packet)
        packet["data"]["request"]["priority"] = "low"
        lab.write(self.packet, packet)
        self.receive(original, "damaged FMR packet")
        self.assertNotEqual(original, self.alter())
        self.receive(original, "unexpected transfer digest")

    def test_mismatched_snapshot_repositories_and_prior_revision(self):
        expected = self.issue()
        saved = self.registry.read_bytes()
        self.second_game()
        self.receive(expected, "registry changed")
        self.registry.write_bytes(saved)
        mapping = lab.read(self.packet)["data"]["repositories"]
        self.receive(self.alter(repositories=dict(mapping, Pilot="Example/Other")), "mapping differs")
        self.receive(self.alter(repositories=mapping, prior=dict(version="0.1.0", commit="a"*40)),
                     "registered owner")

    def test_changed_history_and_replayed_response(self):
        self.receive(self.issue())
        response = self.cli(self.owner, "decline", self.key, *lab.WHO, "--reason", "Fixture")
        shutil.copyfile(self.owner / response["packet"], self.packet)
        changed = self.alter(request=dict(self.q, priority="low"))
        self.receive(changed, "stale or conflicting", self.game)
        self.receive(self.alter(request=self.q), root=self.game)
        self.receive(response["sha256"], "stale or conflicting", self.game)

    def test_wrong_project_fixture_mode_and_remote(self):
        expected = self.issue()
        cfg = self.owner / ".bh/project.json"
        original = lab.read(cfg)
        lab.write(cfg, dict(original, project="Absent"))
        self.receive(expected, "absent from registry")
        lab.write(cfg, dict(original, synthetic=False))
        self.git(self.owner, "remote", "add", "origin", "https://github.com/Example/Other.git")
        self.receive(expected, "remote differs")
        self.git(self.owner, "remote", "set-url", "origin", "https://github.com/Example/BHF-Orbit.git")
        self.receive(expected, "fixture mode")

    def test_no_proposal_or_outcome_before_delivery(self):
        self.issue()
        self.cli(self.game, "propose", self.registry, self.key, reject="no usable delivery")
        premature = self.alter(outcome=dict(status="rejected", reason="Fixture", by="Tester", source="lab"))
        self.receive(premature, "integration requires delivery")

    def test_file_name_does_not_override_embedded_request_id(self):
        self.issue()
        shutil.copyfile(self.packet, self.game / QUEUE / "FMR-SECOND.json")
        self.cli(self.game, "show", "FMR-SECOND", reject="filename mismatch")
        self.cli(self.game, "list", reject="filename mismatch")

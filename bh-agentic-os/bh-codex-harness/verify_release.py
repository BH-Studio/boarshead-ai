"""Check distribution consistency without changing a game or requiring model access."""
import ast
import hashlib
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "project-template"


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(name):
    return json.loads((ROOT / name).read_bytes())


def verify():
    files = [p for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts
             and "__pycache__" not in p.parts]
    names = [p.relative_to(ROOT).as_posix() for p in files]
    check(len(names) == len(set(s.casefold() for s in names)), "ambiguous file names")
    manifest = read("release.json")
    found = {}
    for p in files:
        raw = p.read_bytes()
        check(not p.is_symlink() and p.resolve().is_relative_to(ROOT), "unexpected link " + str(p))
        check(p in (ROOT / "examples/parity/sim.cpp", ROOT / "examples/fleet/fleet.cpp",
                    ROOT / "examples/windows/main.cpp", ROOT / "examples/windows/controls.hpp",
                    ROOT / "examples/windows/controls_test.cpp", ROOT / "workstation/windows-client/probe.cpp") or
              p.suffix.lower() not in {".cpp", ".cc", ".cxx", ".h", ".hpp", ".exe", ".dll", ".so"},
              "unexpected game or native file " + str(p))
        if p.is_relative_to(TEMPLATE):
            found[p.relative_to(TEMPLATE).as_posix()] = hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest()
        if p == ROOT / "BH-Codex-Harness-Manual.pdf":
            check(raw.startswith(b"%PDF-") and raw.rstrip().endswith(b"%%EOF"), "incomplete manual")
            continue
        source = raw.decode("utf-8-sig")
        if p.suffix == ".py":
            ast.parse(source, filename=str(p))
        if p.suffix == ".toml":
            role = tomllib.loads(source)
            check(role["name"] == p.stem and role["developer_instructions"], "bad role " + str(p))
        if p.suffix == ".json":
            json.loads(source)
        if p.suffix == ".md":
            for link in re.findall(r"\]\(([^)\n]+)\)", source):
                if not link.startswith(("http:", "https:", "#", "mailto:")):
                    target = (p.parent / link.split("#")[0]).resolve()
                    check(target.is_relative_to(ROOT) and target.exists(), "broken local link " + str(p) + " " + link)
    check(found == manifest["payload"], "payload differs from release.json")
    check({"Tools/BH/identity.py", "Tools/BH/coordination.py"} <= set(found)
          and {"INSTALLATION.md", "tests/test_repair.py", "tests/test_health.py", "manual/build.py",
               "manual/README.md", "migration/1.6.1.3.json"} <= set(names), "missing repair coverage or source")
    for key, expected in {
        "migration/1.6.1.5.json": "2bcc9821ef833bf8d84d1648981fa9144a7f48995daeac83ff4b92c7fa15b2ec",
        "migration/1.6.1.4.json": "1f08665dd782b13b1bf36bfb76e913677629700fc978c51dd8e903c44e1bf5d3",
        "migration/1.6.1.3.json": "91b4cf9d536432e5d991f85b8e92e98397aba6f7c39f8d9a2a873670878f2c23",
        "chatgpt-project/Knowledge/K13_MILESTONE.schema.json":
            "89186ecc39c7d24691a431362a3a252883cfcf63cae9f6c857127d99bbd94176",
    }.items():
        check(hashlib.sha256((ROOT / key).read_bytes().replace(b"\r\n", b"\n")).hexdigest() == expected,
              "frozen input changed " + key)
    check({"Tools/BH/testplan.py", "Docs/Harness/QUALITY.md", ".agents/skills/bh-review/SKILL.md",
           ".agents/skills/bh-verify/SKILL.md"} <= set(found), "missing quality components")
    patterns = ".agents/skills/bh-game-programming-patterns/"
    check({patterns + "SKILL.md", patterns + "references/CPP.md", patterns + "references/GAMEPLAY.md",
           "Tools/BH/gameplay.py", "Tools/BH/cpp_quality.py", "Docs/Harness/GAMEPLAY.md",
           "Docs/Harness/CPP.md"} <= set(found), "missing engineering or gameplay components")
    check({"examples/gameplay/cooldown.json", "examples/gameplay/run.py", "examples/gameplay/README.md",
           "examples/engineering/run.py", "examples/engineering/README.md", "tests/test_gameplay.py",
           "tests/test_engineering.py", "tests/test_patterns.py", "evaluations/ENGINEERING-1.6.md",
           "research/GAME-PATTERNS.md"} <= set(names), "missing engineering pilot or evaluation")
    check({"Tools/BH/evidence.py", "Tools/BH/process_guard.py", "Tools/BH/security.py",
           "Docs/Harness/EVIDENCE.md", "Docs/Harness/RUNNERS.md", "Docs/Harness/SECURITY.md"}
          <= set(found), "missing local security or evidence components")
    check({"tests/test_security.py", "tests/test_integrity.py", "tests/test_security_flow.py",
           "tests/test_process_guard.py", "evaluations/SECURITY-1.4.md", "examples/security/policy.json",
           "examples/security/authority.py", "examples/security/requirements.txt", "examples/security/Dockerfile",
           "examples/security/package.json", "examples/security/verdict.json", "examples/security/README.md"}
          <= set(names), "missing security exercise or test plan")
    check(len((ROOT / "chatgpt-project/INSTRUCTIONS.md").read_text(encoding="utf8")) <= 8000,
          "project instructions exceed 8000 characters")
    check({"Tools/BH/nakama_lan.py", "Tools/BH/nakama_wire.py", "Tools/BH/Test-NakamaRelay.ps1",
           "Docs/Harness/NAKAMA-LAN.md"} <= set(found)
          and {"tests/test_nakama_lan.py", "tests/test_nakama_wire.py", "validate_nakama.ps1",
               "evaluations/NAKAMA-1.5.1.md"} <= set(names), "missing Nakama validation components")
    check(not any(Path(n).name == "validate_nakama.ps1" for n in found), "launcher must stay outside game")
    required_targets = {"Docs/Harness/TARGETS.md", "Tools/BH/targets.py"}
    labs = {"examples/parity/sim.cpp", "examples/parity/host.cjs", "examples/parity/parity.py",
            "examples/parity/scenario.json", "examples/parity/run.py", "examples/parity/timing.py",
            "examples/flight/client.js", "examples/flight/run.py", "examples/targets/run.py",
            "examples/flight/README.md", "examples/parity/README.md", "examples/targets/README.md",
            "tests/test_flight.py", "tests/test_parity.py", "tests/test_targets.py",
            "evaluations/TARGETS-1.5.md", "evaluations/release_tests.json"}
    check(required_targets <= set(found) and labs <= set(names), "missing target validation components")
    check(not any(Path(n).name in {"sim.cpp", "host.cjs", "client.js", "parity.py", "timing.py"}
                  for n in found), "target fixture in payload")
    controls = {"examples/fleet/" + n for n in ("fleet.cpp", "run.py", "README.md")}
    controls.update("examples/combat/" + n for n in ("client.js", "run.py", "README.md"))
    controls.update({"tests/test_fleet.py", "tests/test_combat.py", "tests/test_browser_check.py",
                     "evaluations/GAMEPLAY-1.6.1.md"})
    check(controls <= set(names) and {"Tools/BH/browser_check.py", "Docs/Harness/BROWSER.md"} <= set(found),
          "missing game automation or pattern controls")
    ui = {"examples/ui/" + f for f in ("index.html", "flight.css", "flight.js", "run.py", "README.md")}
    ui.update({"tests/test_ui_check.py", "tests/test_ui_pilot.py", "tests/test_ui_routes.py",
               "research/GAME-UI.md", "evaluations/UI-1.6.1.1.md", "Install-BH-HarnessTools.ps1",
               "workstation/Setup.ps1", "workstation/Test-Workstation.ps1"})
    check(ui <= set(names) and {"Tools/BH/ui_check.py", "Docs/Harness/UI.md",
          "Docs/Harness/UI-SPEC.md"} <= set(found), "missing UI tools or controls")
    check(not any(n.startswith(("examples/ui/", "workstation/")) or Path(n).name in
                  ("axe.min.js", "Install-BH-HarnessTools.ps1") for n in found), "workstation files in game")
    coordination = {"Tools/BH/registry.py", "Tools/BH/coordination.py",
                    "Docs/Harness/REGISTRY.md", "Docs/Harness/COORDINATION.md",
                    ".agents/skills/bh-coordination/SKILL.md"}
    pilot_files = {"examples/coordination/registry.json", "examples/coordination/request.json",
                   "examples/coordination/README.md", "examples/coordination/run.py",
                   "tests/test_planned.py", "tests/test_registry.py", "tests/test_coordination.py", "tests/test_fmr_rejections.py"}
    check(coordination <= set(found) and pilot_files <= set(names),
          "missing multi-repository coordination components")
    check(not any(n.startswith("examples/coordination/") for n in found), "coordination fixture in payload")
    inventory = read("evaluations/release_tests.json")
    check(inventory == sorted(set(inventory)) and len(inventory) == 398
          and set(read("evaluations/windows_baseline.json")) <= set(inventory), "release inventory")
    checks = {"readiness.py", "validate_windows.py", "tests/test_readiness.py", "tests/test_windows_validation.py",
              "evaluations/windows_controls.py", "evaluations/upgrade_check.py", "evaluations/windows_baseline.json",
              "evaluations/WINDOWS-1.4.1.md"}
    check(checks <= set(names) and not (checks & set(found)), "missing or misplaced Windows validation tools")
    baseline = read("evaluations/windows_baseline.json")
    check(len(set(baseline)) == len(baseline) == 113, "original Windows test inventory mismatch")
    pilot = {"examples/playtest/" + name for name in ("probe.py", "scene.js", "audit.py", "run_pilot.py", "README.md")}
    check(pilot <= set(names) and {"tests/test_quality.py", "tests/test_playtest.py"} <= set(names),
          "missing pilot or regression checks")
    check(not any(Path(name).name in {"three.min.js", "run_pilot.py", "scene.js"} for name in found),
          "browser lab cannot be installed as a game dependency")
    check({"Tools/BH/efficiency.py", "Tools/BH/meter.py", "Docs/Harness/USAGE.md",
           "Docs/Harness/WORKER.md"} <= set(found), "missing efficiency components")
    check({"codex_install.py", "BH-Codex-Harness-Manual.pdf", "QUICKSTART.md", "ROADMAP.md"} <= set(names),
          "operator documentation missing")
    check('DISTRIBUTION = "' + manifest["version"] + '"' in
          (TEMPLATE / "Tools/BH/common.py").read_text(encoding="utf8"), "CLI version mismatch")
    check(not any(Path(k).name == "codex_install.py" for k in found), "installer cannot be a game payload")
    check({"Tools/BH/dispatch.py", "Tools/BH/allowance.py", "Tools/BH/independent.py",
           "Docs/Harness/AUTONOMY.md"} <= set(found),
          "missing autonomous milestone support")
    check({"tests/test_dispatch.py", "tests/test_autonomous.py", "tests/test_allowance.py",
           "tests/test_design_assessment.py"} <= set(names),
          "missing autonomous tests")
    sys.path.insert(0, str(TEMPLATE / "Tools/BH"))
    import efficiency
    enhanced = efficiency.routes("enhanced")
    check(enhanced["worker"] == dict(model="gpt-6.3-astra", effort="high")
          and enhanced["repair"] == enhanced["verdict"] == dict(model="gpt-6.3-astra", effort="xhigh")
          and enhanced["escalation"] == dict(model="gpt-6.3-astra", effort="max"), "Enhanced profile")
    schema = read("contracts/bh.schema.json")
    check(schema == read("project-template/.bh/bh.schema.json"), "schema mismatch")
    for kind in ("verdict", "worker"):
        check(schema["$defs"][kind] == read(f"project-template/.bh/{kind}.schema.json"), kind)
    k13 = read("chatgpt-project/Knowledge/K13_MILESTONE.schema.json")
    for name, row in k13["$defs"].items():
        check(schema["$defs"][name] == row, "knowledge mismatch " + name)
    for doc in (schema, k13):
        for ref in re.findall(r'"\$ref": "#/\$defs/([^"]+)"', json.dumps(doc)):
            check(ref in doc["$defs"], "unknown schema reference " + ref)
    for i in range(1, 15):
        check(len(list((ROOT / "chatgpt-project/Knowledge").glob(f"K{i:02}_*"))) == 1, "knowledge " + str(i))
    skills = {p.parent.name for p in TEMPLATE.glob(".agents/skills/*/SKILL.md")}
    win_skills = {"bh-windows-client", "bh-native-rendering", "bh-native-playtest", "bh-client-parity"}
    check(win_skills <= skills and {"Docs/Harness/WINDOWS.md", "Docs/Harness/PARITY.md",
          "Tools/BH/windows_metrics.py", "Docs/Harness/WINDOWS-METRICS.md",
          "Tools/BH/native_client.py", "Tools/BH/client_parity.py"} <= set(found), "missing client helpers")
    check({"WINDOWS.md", "research/WINDOWS.md", "evaluations/WINDOWS-1.6.1.5.md",
           "examples/windows/CMakePresets.json", "examples/windows/scene.hlsl", "tests/test_windows_metrics.py",
           "examples/windows/controls_test.cpp", "examples/windows/controls.hpp",
           "examples/windows/main.cpp", "examples/windows/CMakeLists.txt", "examples/windows/run.py",
           "examples/windows/README.md", "workstation/windows_client.py", "workstation/windows-client/probe.cpp",
           "workstation/windows-client/probe.hlsl", "workstation/windows-client/vcpkg.json",
           "workstation/windows-client/CMakeLists.txt", "tests/test_windows_client_setup.py",
           "tests/test_client_parity.py", "tests/test_native_client.py"} <= set(names), "missing Windows lab or checks")
    check(len(skills) == 22 and {"bh-coordination", "bh-game-ui", "bh-input-systems", "bh-ui-verify",
          "bh-game-programming-patterns", "bh-nakama-client", "bh-nakama-server", "bh-nakama-verify"} <= skills,
          "skill inventory")
    check(manifest["version"] == "1.6.1.6" and manifest["contract_version"] == "1.0.0", "release versions")
    check((TEMPLATE / "Docs/Harness/NAKAMA.md").is_file(), "missing Nakama operations guide")
    check(len(list(TEMPLATE.glob(".codex/agents/*.toml"))) == 10, "role count")
    check(len([s for s in (ROOT / "research/PSTACK-MAP.md").read_text(encoding="utf8").splitlines()
               if s.startswith("| ")]) == 84, "Pstack mapping count")
    print(f"BH {manifest['version']} / {len(files)} distribution files, {len(found)} install payload files")
    print("Inventory, syntax, role metadata, local Markdown links and contract consistency passed.")


if __name__ == "__main__":
    try:
        verify()
    except (OSError, ValueError, KeyError, SyntaxError) as exc:
        print("STOP", exc, file=sys.stderr)
        sys.exit(2)

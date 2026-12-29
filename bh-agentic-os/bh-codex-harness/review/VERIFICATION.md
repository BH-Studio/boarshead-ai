# Release assurance

## 1.3.0 · Engineering quality and browser playtesting

**December 29, 2026** — Linux x86-64, Python 3.12.16 and Git 2.56.1. The harness suite recorded **72 passed, 5 skipped and 0 failed** out of 77. PowerShell 7 was unavailable for the wrapper and four Nakama relay tests. The release verifier checked 116 distribution files and 50 installable files. The browser pilot and optional dependencies stay outside the installed overlay.

| Check | Result |
| --- | --- |
| [Test planning and review](../tests/test_quality.py) | Six tests passed. The installed command produced a repeatable map, expanded transitive prerequisites, kept blockers and human checks visible, and rejected invalid packages. The explicit tick 10 gap was flagged. The read-only command left the checkout unchanged. The advisory request carried the two review questions. Worker instructions and routing remained unchanged. |
| [Fixture controls](../tests/test_playtest.py) | Five offline tests passed without a browser. Verified synthetic scope, distinct state and pixel failures, altered files, substituted or missing frames, stale IDs and invalid receipt membership. |
| [Browser pilot](../examples/playtest/README.md) | The separate browser run used Chromium 143.0.7499.0 with SwiftShader, Playwright 1.62.0, Pillow 13.0.0 and Three.js r160. Two disposable K13 plans ran through the CLI in 30.513 seconds combined on this host. The plans made zero model calls. Elapsed time includes setup and verification. |
| Upgrade and rollback | Upgraded 1.2.1 to 1.3.0 in an isolated checkout. Ten managed files changed. Custom project policy, catalog and a user binary survived. The original lab package validated and a second preview reported no changes. Rollback restored all 49 original files outside Git and private state byte for byte. |
| [Manual](../BH-Codex-Harness-Manual.pdf) | Rendered 62 pages and checked 294 internal links and 71 repository targets. Pages 60–62 cover the new workflow. |

### Browser results

The negative plan correctly entered `FAILED`. The clean and delayed implementations both produced one shot by tick 9 and two by tick 11. A reset followed by the tick 10 observation exposed the delay.

| Synthetic check | BH result | Decisive observation |
| --- | --- | --- |
| WebClean | PASS | Position advanced from −4 to 0.5, the frame center moved 90 pixels, release stopped motion and the tick 10 shot succeeded. |
| WebLate | FAIL | The second shot was still denied at tick 10. |
| WebFrozen | FAIL | Position changed while the pixel center remained at 119.5. |
| WebStuck | FAIL | Neither the expected state change nor the pixel movement occurred. |
| RequiresLate | BLOCKED | No browser process was launched for the dependent check. |
| CleanRepeat | PASS | The complete trace matched WebClean byte for byte. |

The separate clean plan reran the browser at final closure, exported locally and stopped at `REVIEW`. The **standalone fixture audit** rejected replacement and deletion of the final image on copies. The coordinator does not yet enforce complete capture membership. Stored frames remain diagnostic pending 1.4.

**Scope of proof** — These are synthetic software-rendered controls. No production game, hardware performance, live Unity or Unreal build, multiplayer service, reviewer accuracy or producer acceptance was established. The live Raven token study is deferred. No efficiency or subscription balance is inferred.

---

## 1.2.1 · Installation preflight

The Linux run used Python 3.12.16 and Git 2.56.1. **61 harness tests passed, 5 skipped and 0 failed** out of 66. PowerShell 7 was unavailable for the wrapper and four Nakama relay tests. The release verifier checked 107 distribution files and 48 installable files. The compatibility module remains outside the game. The 1.2.0 game instructions, worker brief and K13 contract are unchanged.

| Check | Observation |
| --- | --- |
| [Installer tests](../tests/test_install_preflight.py) | Covered 0.154.0 rejection, competing installations, manual and synthetic installs, ChatGPT login, catalog and effort mismatches, a changed executable, stale approval, probe failure, telemetry, redaction, repeat setup and offline rollback. A failed probe left the game untouched. |
| Local native CLI | An installation on Linux used CLI 0.172.0-alpha.2 with ChatGPT authentication and the bundled catalog. Metadata checks completed without launching a model. |
| Upgrade and rollback | Upgraded a disposable [1.2.0 checkout](https://github.com/BH-Studio/boarshead-ai/tree/8a96b5b32615679272110b4ed847c3a387c67345/bh-agentic-os/bh-codex-harness). Four managed files changed. Customized seeds and a user binary survived. The previous lab package validated, a second preview was clean and rollback restored all 49 original files outside Git and private state byte for byte. |
| [Raven driver tests](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/test_raven.py) | Seven offline tests passed. A separate rehearsal used a simulated CLI and a real C++17 compiler. All nine plans ran with the same checked executable across 21 simulated worker and reviewer sessions. The single simulated installation probe was counted separately. |
| [Manual](../BH-Codex-Harness-Manual.pdf) | Rendered all 59 pages and checked 276 internal links and 67 repository link targets. See pages 57–59 for installation and measurement. |

**Remaining evidence.** Windows desktop discovery and live model access require verification on Raven. The simulated usage values are excluded from the baseline. Use the [Raven procedure](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) for the live study.

---

## 1.2.0 · Efficiency and instrumentation

The Linux run used Python 3.12.16 and Git 2.56.1. **49 tests passed, 5 skipped and 0 failed** out of 54. PowerShell 7 was unavailable for the wrapper test and four Nakama relay tests. Retest these on the intended Windows host. The release verifier checked 104 files, including 48 installable files, 14 knowledge sources, 13 skills and 10 role definitions.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

| Check | Observation |
| --- | --- |
| [Execution and recovery](../tests/test_efficiency.py) | Exercised the four modes, review escalation, requested model and effort, compact evidence, retries and advisory overhead. A cap survived pause and resume. Manual completion still required verification and review. An unavailable advisory session preserved the final test receipt. |
| [Meter](../tests/test_meter.py) | Used simulated JSON events to check totals, subsets, threshold warnings and missing or malformed data. Missing totals stopped further token-capped launches. Prior unmetered archives remained distinguishable from measured runs. |
| Upgrade and recovery | Installed [1.1.0](https://github.com/BH-Studio/boarshead-ai/tree/d33465c14789dfd4e31a72204d3a35a1613c49ef/bh-agentic-os/bh-codex-harness) in a disposable Git checkout. Customized project settings and catalog formatting and added a binary user file. Applying 1.2.0 changed 21 managed files and preserved all three custom files. The installed CLI validated the original lab package and returned empty usage history. A repeat preview showed zero changes. Rollback restored all 45 original files outside Git, runtime and installer metadata byte for byte. |
| C++ boundary trial | Compiled a disposable cooldown fixture. Probes on ticks 9 and 11 let a one-tick delay reach review. Adding tick 10 exposed the defect. Corrected logic passed the unit and final checks. The [1.3 pilot](../ROADMAP.md) will test whether review reliably identifies that missing case. |
| Operator documentation | Rendered the 56-page manual, checked navigation and inspected the updated guidance. The two routine instruction files total 3,019 bytes, down from 10,720 bytes for the previous pair. These sizes describe the instructions alone. Actual token savings remain unmeasured. |

**Scope of proof.** The [offline rehearsal](../examples/lab/README.md) uses a simulated agent. No live model, account balance, Nakama instance or production game was involved. The local Codex CLI advertised the requested execution flags. A sandbox restriction prevented the offline prompt preview. Run the [adoption checks](../evaluations/ACCEPTANCE.md) on the intended workstation before relying on live usage records. A token cap stops the next launch and can be exceeded by a running session.

---

## 1.1.0 · Nakama extension

The Windows run discovered 36 tests. **35 passed, 1 skipped, 0 failures and 0 errors.** All 15 new Nakama tests passed. The existing bare-remote publication test skipped because this sandbox blocks the Git MSYS local transport. The simulated publication and read-back test passed. The release verifier checked 97 distribution files, 44 managed overlay files, 14 knowledge sources, 13 skills and 10 role definitions.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

| Check | Observation |
| --- | --- |
| [Profile and installation tests](../tests/test_nakama.py) | Validated the dedicated fixture, both alternate topologies and a limited slice. Rejected missing proof, target pins, bad runtimes, incompatible ownership, repeated fields, unknown checks and generic transport evidence for a full integration. Checked the unmarked K13 path. |
| Installed game | Previewed and applied to a fresh disposable Git root. Validated and imported the [example](../examples/nakama/README.md), read the saved profile back, verified the skill files and bound the reviewed PowerShell probe without starting a service. |
| Worker and reviewer | Captured the generated instructions using a mock launcher. Confirmed Nakama-specific routing and separate workspace access modes. Tested that the lab environment key is withheld from the worker and ordinary build runner. |
| [Two-peer transport tests](../tests/test_nakama_relay.py) | Ran the actual PowerShell probe against a Python loopback HTTP and WebSocket test double. Checked fragmented messages, both challenge directions, logout, a corrupt response, error redaction and rejection without disposable confirmation. |
| Upgrade rehearsal | Installed the [published 1.0.0 overlay](https://github.com/BH-Studio/boarshead-ai/tree/0ed1d8e20947b580011457d259a53de630050b30/bh-agentic-os/bh-codex-harness) in a separate temporary game. Changed both seeds and added a user file. Applied 1.1.0, validated the new handoff and checked all three user-owned files. A second preview reported no changes. Rollback restored every original file outside Git and installer metadata byte for byte. |

**Scope of proof.** No live Nakama binary or container runtime was available. No actual game client, deployed runtime, dedicated C++ session, live Codex model, player credentials or performance test was involved. The test double checks the probe's behavior only. It cannot validate server compatibility. No real game's checkout or ChatGPT Project was upgraded. The [source review](../research/NAKAMA.md) and [operator guide](../project-template/Docs/Harness/NAKAMA.md) explain how to select service versions and verify the actual game before making an integration claim. Run the additional [manual evaluation scenarios](../evaluations/ACCEPTANCE.md) in the intended environment.

---

## Historical record for 1.0.0

The release is a harness distribution. It supplies no gameplay code, production server or engine plugin.

### Automated exercise

The local integration suite ran under Windows with Python 3.12.14, Git 2.56 and PowerShell 7.7. All test repositories were disposable. The final recorded run discovered 21 tests, with 20 passing, one environment skip and zero failures or errors. Use the following commands at the distribution root.

~~~powershell
python -B verify_release.py
python -B -m unittest discover -s tests -v
~~~

| Area | Result and interpretation |
| --- | --- |
| Installation | Preview, confirmation token, changed preview, idempotence, collision rejection, preservation of changed files and rollback passed |
| Distribution | Installed inventory, role metadata, skill names, schema consistency and K13 definitions checked |
| Package and placement | Malformed records, duplicate keys, project mismatch, protected roots, policy leakage, invalid dependencies, ownership, read-only reuse, incomplete promotion and check coverage exercised |
| Operator controls | Wrong plan, missing approval, mutable intake, missing binding, scope change and frozen binding drift rejected |
| Verification | Real subprocess exit, timeout, exact line matching, prerequisite blocking, invalid JUnit, zero cases, bad observations, stale candidate and changed artifacts exercised |
| Full manual path | Two marker units, optional fast diagnostic, pause, resume, fresh closure, verdict, return, Git commit reconciliation, committed bundle check, human observation requirement, acceptance and catalog adoption passed |
| Automated protocol | A deterministic Python simulator exercised two worker invocations and a separate read-only review. Independent review policy still required a separate attestation |
| Failure handling | An identical second failure stopped repair. The blocked return was generated |
| PowerShell | The installed launcher propagated successful and failing Python command status. A separate PowerShell walkthrough ran the installer and two-unit lab through simulated acceptance and a final subject check |
| Publication | The mocked transport test checked ancestry, requested ref, stale expected head and failed read-back. The separate live local bare-remote test was skipped because Git's MSYS shell could not create its required Windows object in this sandbox |

### Limitations and deployment checks

No actual Codex model session, ChatGPT client setup, live game-repository push by the installed CLI, production credential, CMake or CTest build, C++ execution, Nakama instance, console SDK, Steam packaging, Unity or Unreal integration was exercised. The GitHub publication of this distribution is separate from testing the installed game's Git transport.

The 33 baseline Director tests and the [additional Project probes](../evaluations/ACCEPTANCE.md) are manual evaluation material. The fixture's producer and review data are simulated. Verify a real handoff, controlled model invocation, platform probe, producer review and rollback in the intended environment before increasing autonomy.

The installer checks payload integrity against its release manifest. Pin the distribution commit independently. A person who can rewrite the code and manifest can also change policy. The coordinator checks visible repository content at boundaries. Sandboxing, branch policy, independent identities, protection of credentials, toolchain reproducibility and trust in test assertions remain operator responsibilities.

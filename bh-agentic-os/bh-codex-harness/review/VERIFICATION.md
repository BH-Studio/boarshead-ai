# Release assurance

## 1.6.1.6 — Autonomous milestone candidate

The [candidate qualification record](../evaluations/AUTONOMY-1.6.1.6.md) distinguishes offline engineering checks from the open live trial. Keep current game runs pinned.

## 1.6.1.5 · Windows client development and verification

**January 1, 2027. Portable checks passed. Windows hardware qualification remains open.** Linux used Python 3.12.16 and Git 2.56.1. The [release verifier](../verify_release.py) checked 275 files, including 92 managed overlay files, 22 skills, 10 roles and the frozen K13 1.0.0 schema. The two prior migration maps are pinned.

| Check | Result | Scope |
| --- | --- | --- |
| [Python discovery](../evaluations/release_tests.json) | 351 passed, 6 skipped, 0 failed, 0 errors | Six checks require PowerShell 7. These cover the PowerShell wrapper, four relay cases and repair. |
| New tests included above | 34 passed | 9 [workstation](../tests/test_windows_client_setup.py), 11 [native](../tests/test_native_client.py), 9 [parity](../tests/test_client_parity.py), 5 [metrics](../tests/test_windows_metrics.py). Fixtures include simulated setup, frame substitution, frozen output, readout errors, replay divergence and incorrect load reports. |
| Portable C++ | Passed | Compiled and ran the control model with release assertions disabled. Both early and late neutral thresholds failed the control. Checked main.cpp syntax with GCC C++17, warnings as errors and upstream SDL headers from 3.2.28 and the pinned 3.4.22. No Windows link or GPU execution. |
| Other C++ checks | Passed | [Engineering](../examples/engineering/README.md) with GCC and UBSan caught the deliberate faults. The [fleet exercise](../examples/fleet/README.md) detected all eight deliberate defects. |
| Upgrade and rollback | 3 passed | Rehearsed in disposable Git repositories. A tracked 1.6.1.3 overlay changed 32 files. Tracked and installer-managed 1.6.1.4 overlays changed 27 each. Project and catalog bytes, native/web selections and unmanaged data were preserved. Preflight passed, a second preview proposed no edits, and rollback restored all 82, 83 and 83 comparison files respectively. |
| [Manual](../manual/README.md) | Rendered | 108 pages, 131 bookmarks and 586 links. Reviewed the revised cover, navigation and Windows walkthrough. |
| Separate browser pilot | Blocked | The available Chromium launcher had no browser executable. No rendered browser result or full client comparison was obtained. |
| Windows qualification | Pending | The lab correctly reported an unavailable Windows host on Linux. PowerShell, the real installer, MSVC, DXC, DLL loading, CTest, GPU readback, virtual and physical input, system telemetry and hardware budgets require a Windows run. |

Follow the [Windows guide](../WINDOWS.md) and [qualification plan](../evaluations/WINDOWS-1.6.1.5.md). Preserve independent evidence for the browser, title-specific game bindings and player observations. No live multiplayer service, game repository or framework installation was changed during this rehearsal.

## 1.6.1.4 - Installation identity and repair

**January 1, 2027. Windows qualification remains on hold.** The release verifier checked 244 distribution files and 82 managed files. The frozen migration manifest matches the previous release. The K13 schema remains byte-identical after normalizing line endings.

| Windows regression | Pass | Assertion failures | Errors | Skips |
| --- | ---: | ---: | ---: | ---: |
| Baseline 1.6.1.3 | 289 | 0 | 3 | 1 |
| Maintenance 1.6.1.4 | 319 | 0 | 3 | 1 |
| New tests only, included above | 30 | 0 | 0 | 0 |

The baseline ran by discovery. The maintenance run partitioned all 323 [test IDs](../evaluations/release_tests.json) across isolated processes. The host used Python 3.13.15, Git 2.56.1 and PowerShell 7.7.0. The three hard-link fixtures in test_integrity, test_nakama_lan and test_security stopped at file creation with Windows access denied. The local bare Git test skipped because MSYS could not initialize. A preliminary parallel run reported that transport problem as a failure when Git omitted the diagnostic. The unchanged skip condition recognized it during the final run.

- [Installer cases](../tests/test_repair.py) cover remote selection, custom IDs, placeholders, platform changes, private state, history review, interrupted writes, rollback, adoption and PowerShell. [Installed diagnostics](../tests/test_health.py) cover version and ownership drift, dependency metadata, target subsets and request routing. The preview lease control changes to a valid alternative platform so it still tests stale approval independently of invalid platform rejection.
- A disposable 1.6.1.1 upgrade changed 20 files, preserved custom data and restored 77 files on rollback. Separate CRLF receipt reconciliations required no tracked writes. The 19 offline workstation checks passed after separating the simulated prior scanner cache from the destination. The supplemental Windows process checks passed for timeout, job closure and handle stability. Junction creation was unavailable.
- Rendered all 104 manual pages and visually checked the revised pages. Verified 126 bookmarks and 577 links. The [build source](../manual/README.md) preserves the prior edition.
- Repeat the [Windows validation](../evaluations/WINDOWS-1.4.1.md) in a normal development shell. On Linux with Python 3.12+, run the release verifier and unittest discovery from [Quick Start](../QUICKSTART.md#1-check-the-release). Linux, browser pilots, real builds and live service checks were not qualified in this run. A project target is a declaration only.

## 1.6.1.3 · Framework registry and planned work

**December 31, 2026** — The release check passed on Linux with Python 3.12.16 and Git 2.56.1. The distribution contains 237 files and 81 managed payload files. The release inventory has 293 tests.

| Check | Observed result |
| --- | --- |
| Regression suite | 288 passed and five PowerShell tests skipped on the first run. All five passed separately with PowerShell 7.4.19, covering all 293 cases across both runs. The relay uses a loopback fixture. |
| [New coverage](../tests/test_planned.py) | Seven tests passed, including rejected phantom pins, ownership collisions, divergent copies and a planned creation through provider delivery and snapshot proposal. |
| Installed CLI | Compared six mirrors against a private master and checked owner summaries, exact capability discovery and impact. The catalog and its pins stay outside this distribution. |
| Upgrade | A disposable rehearsal with the previous 1.6.1.2 distribution changed 12 managed files. Repeat preview returned no changes. Rollback restored 82 files byte for byte. The Windows rehearsal still uses the frozen 1.6.1.1 baseline. |
| Documentation | Checked relative links and inspected the updated contents, cover and two new operator pages. |

**Still open.** Native Windows validation of this revision, live game adoption, service and platform checks remain separate. Earlier release evidence applies only to its recorded revisions. Run the [Windows procedure](../evaluations/WINDOWS-1.4.1.md) before claiming Windows qualification.

## 1.6.1.2 · Multi-repository coordination

**December 31, 2026.** The [Windows qualification](https://github.com/BH-Studio/boarshead-ai/actions/runs/53016118140) used [candidate daed2800](https://github.com/BH-Studio/boarshead-ai/commit/daed28002c1c1b65fe24437a3969f8487b71e098), harness tree `638332d1058373a8585be203ec0d6bc1bb5999ef`. The validation workflow stays on its own branch. Only the roadmap, upgrade notes and this report were finalized afterwards. Follow [MR-0 through MR-6](../evaluations/COORDINATION-1.6.1.2.md) to repeat the checks.

| Scope | Result |
| --- | --- |
| Registry and ownership | 12 registry tests covered schema, identities, paths, dependency direction, cycles, combined search, reverse impact and version drift. Checks ran on supplied snapshots without contacting remote repositories. |
| Transfer | 13 rejection tests challenged wrong destinations, role and origin mismatch, unexpected fixture mode, duplicate and oversized input, collision, missing dependencies, invalid promotion, stale replies and modified histories. Rejected transfers preserved both local queues. |
| Integration | 11 coordination and routing tests covered delivery, decline, rejection, evidence scope, pins and prompts. The [offline rehearsal](../examples/coordination/README.md) installed two Git repositories, verified the exact delivered revision after a later faulty commit and returned an identical receipt digest on both sides. |
| Linux | Python 3.12.16 and Git 2.56.1 ran 286 tests. **281 passed, 5 PowerShell checks skipped**. All 36 new tests passed. |
| Windows | **286 passed, zero skipped** on hosted Windows Server 2025 with Python 3.12.10, PowerShell 7.6.11 and Git 2.56.1. Regression took 354.687 seconds. Process cleanup, junction checks, browser controls and the 19-change upgrade with 77 restored files all passed. The validator checked 301 evidence files and returned GO. |
| Workstation | All 19 setup controls passed on the hosted runner. Two installation passes with Codex and smoke tests disabled reused compatible tools and the local scanner. The UI pilot between passes detected all six deliberate faults. |
| Upgrade | On Linux, moving from 1.6.1.1 changed 19 files. The second application had zero changes. Rollback restored all 77 original files, including the customized configuration, catalog and binary user file. A separate direct upgrade of a managed 1.6.1 fixture with native and web targets changed 28 files and restored its original 70 files on rollback. |
| Distribution | 236 files, 81 install payload files, 18 skills, 10 roles, 14 Project sources and unchanged K13 version 1.0.0. The [manual](../BH-Codex-Harness-Manual.pdf) has 95 pages, 116 bookmarks and 558 links. Pages 91–95 cover the two-repository exchange. |

**Scope.** The exchange is supervised. The CLI checks declared results, committed files and a precise consumer pin. It cannot establish who approved a packet, which dependency a real build resolved or whether an asserted test actually ran. Review underlying evidence and approvals separately. No live agent dispatch, GitHub issue synchronization, customer deployment or game acceptance was exercised.

## 1.6.1.1 · Game UI, interaction and accessibility

**December 31, 2026 · GO for the harness. Game acceptance remains open.** The [Windows run](https://github.com/BH-Studio/boarshead-ai/actions/runs/53010600823) qualified [candidate 1e10e9d5](https://github.com/BH-Studio/boarshead-ai/commit/1e10e9d5a58a1cc1dd477e0f625b9e89df9699a1), harness tree `8eac2fd4c5ffe02c84aeb1ba8a4ec8cc3e1954e7`. Documentation was finalized after that run. The qualification workflow stays on the validation branch. Follow the [UI-0 through UI-6 test plan](../evaluations/UI-1.6.1.1.md) to repeat the checks.

### What the pilot detected

The [Vesper pilot](../examples/ui/README.md) measured the visible hull percentage and simulation state independently. After a hit the clean version reported 90% and a hull of 90. In the stale variant only the label stayed at 100%. All six deliberate defects produced the following exact results on Linux and Windows.

| Fault | Failed observations |
| --- | --- |
| Incorrect hull label | `impact.text` |
| Overlapping buttons | `menu.spacing` |
| Missing accessible name | `menu.restart` and `menu.spacing`. The second control could no longer be resolved. |
| Focus returned to the wrong control | `resume.focus` |
| A keypress in Settings fired a pulse | `preferences.shots` |
| Reload lost both preferences | `reload.contrast` and `reload.scale` |

### Measurements

| Scope | Result |
| --- | --- |
| UI-0 to UI-3 · Design and handoff | Reviewed the [references](../research/GAME-UI.md) and [screen brief](../project-template/Docs/Harness/UI-SPEC.md) against the flight, menu, settings and return states. The instructions fit the 8,000 character limit. All 14 sources remain in the Project and K13 stays at 1.0.0. Tests covered scoped writer hints, reviewer visibility and unchanged plan authority. |
| UI-4 · Automation | 15 driver tests covered malformed plans, targets, field types, geometry, state drift, scanner integrity, changed captures and publication after shutdown. Five pilot tests and five routing and qualification tests complete the 25 additions to the [inventory](../evaluations/release_tests.json). |
| UI-5 · Browser | Playwright 1.62.0 and Pillow 13.0.0 with Chromium 143.0.7499.0 on Linux and 151.0.7922.34 on Windows. Each run passed 31 observations in each of four clean cases at 960 × 540 twice, 390 × 844 and 1260 × 540. All ten cases had nine checkpoints. After shutdown the pilot verified all 90 PNGs and trace digests per run. The Windows flight and Three.js combat pilots also passed their expected matrices, including 63 combat frames. |
| UI-5 · Accessibility and devices | The pinned axe-core 4.14.1 script returned zero violations and zero incomplete rules across 12 scans per full run covering HUD, menu and settings. A separate Linux run without axe passed 28 observations per clean case with `axe_checked=false`. An additional Chromium touch emulation at 390 × 844 passed nine assertions across fire, damage, settings, return and restart. Controller inputs used simulated intents. |
| UI-6 · Regressions | **250 passed, zero skipped** on local Linux with Python 3.12.16 and PowerShell 7.4.19 in 104.275 s. The same **250 passed, zero skipped** on hosted Windows Server 2025 with Python 3.12.10, PowerShell 7.6.11 and Git 2.56.1 in 183.969 s. Release checks covered 223 distribution files and 76 install payload files. |
| UI-6 · Workstation | All 19 Windows setup regression checks passed, including preservation of newer conflicting dependencies. Windows PowerShell ran inventory first. Two `-Install -SkipCodex -SkipSmokeTests` runs provisioned the lab and ran Vesper between installs. The first requested axe-core. The second requested no products and reused all paths with the scanner timestamp unchanged. The runner already had the base development tools. Fresh Visual Studio installation and Codex authentication were outside this run. |
| UI-6 · Upgrade and cleanup | Upgraded a disposable 1.6.1 installation from `022493aa` with 19 changes and restored all 71 originals byte for byte. Symlink, junction and hard-link prerequisites passed. Job closure and timeout left zero owned survivors and preserved the unrelated control. Handles stayed at 143 across 20 cycles. |
| UI-6 · Documentation | Checked the [manual](../BH-Codex-Harness-Manual.pdf) for 90 pages, 110 outline entries, 433 internal links and 99 repository links. Reviewed the illustrated walkthrough on pages 85–90 and verified the local Markdown links. |

**Scope.** This exercise used an offline synthetic interface and hosted Windows. It made zero live model calls and contacted no game service. It leaves the token study deferred. A real game still needs its own build and adapter, player feedback on visibility and comprehension, physical input and assistive technology checks, and network and hardware timing measurements where applicable. No workstation-specific acceptance is implied.

## 1.6.1 · Engine-free C++ patterns, SOLID and Three.js gameplay automation

**December 30, 2026 · GO for the harness. The first game trial remains open.** The [hosted run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52820167667) tested [candidate 39078b3e](https://github.com/BH-Studio/boarshead-ai/commit/39078b3ea87c8a3b835d37d6e1902d7eebc321bc), harness tree `271c0ccc21fc26ce5691b70de8b5d1b68626aa44`. Only this record changed in the harness after qualification. The temporary validation workflow stays outside the release. See [G1–G7](../evaluations/GAMEPLAY-1.6.1.md) for the reproduction plan.

| Scope | Result |
| --- | --- |
| G1 · Regression | [225 test IDs](../evaluations/release_tests.json) retain all 202 from 1.6.0, adding 5 fleet, 12 browser adapter and 6 combat cases. Windows Server 2025 with CRLF, Python 3.12.10, Git 2.56.1 and PowerShell 7.7.1 passed **225 with no skips** in 164.312 s. Local Linux with Python 3.12.16 and Git 2.56.1 passed **220 with 5 PowerShell skips** in 72.538 s. These are two runs of the same inventory. |
| G2 · Design guidance | [Eight patterns](../project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) have selection criteria and checks. Each [SOLID question](../project-template/.agents/skills/bh-game-programming-patterns/references/CPP.md) names a behavior to inspect. Routing tests retained scoped writer guidance and whole-candidate review without changing the approved checks. A live trial of model-generated game code is pending. |
| G3 · C++17 | [Fleet](../examples/fleet/README.md) passed with Windows Clang and LLD 20.1.8, Ubuntu Clang 18.1.3 and GCC 13.3.0, and local GCC 14.2.0. Both targeting strategies produced the expected hulls in all four view states. Each of eight separately compiled faults changed exactly the expected rows. An [earlier Windows attempt](https://github.com/BH-Studio/boarshead-ai/actions/runs/52819112167) stopped because a build helper remained active. Selecting LLD for Windows Clang fixed the fleet build with the original cleanup checks intact. |
| G4 · Three.js | [Combat](../examples/combat/README.md) used Three.js r160, Playwright 1.62.0, Pillow 13.0.0 and Chromium 151.0.7922.34 with SwiftShader. On each hosted OS, the runner rechecked **63 saved frames** after shutdown. Both clean runs passed all 36 checks. The frozen view failed 7 visual checks while the simulation advanced. Camera drift failed 14 camera and pixel checks, a wrongly cancelled hit failed 8 state and pixel checks, stale HUD output failed 2 pixel checks and an incomplete restart failed only the ammunition state check. The original browser and flight pilots passed on Windows, including focus loss, pointer lock recovery and reversed roll detection. |
| G5 · Installed runner | A separate disposable Linux game bound the [browser adapter](../project-template/Docs/Harness/BROWSER.md) through K13. The clean run reached REVIEW with 36 passing observations. Swapping the impact PNG blocked return. Removing it blocked the evidence check. Restoring the original bytes allowed both operations. A fresh frozen run reached FAILED with exactly 29 passing observations and 7 measured failures. The verified interpreter used a copied virtual environment because binding resolves symlinks. |
| G6 · Compiler and replay | Clang and GCC detected the unused parameter. Clang-tidy detected removal of const. GCC sanitizer controls caught signed overflow and a heap overrun. On Windows, [native and Wasm replay](../examples/gameplay/README.md) agreed across clean trials. Both late builds first diverged at tick 10 with 2 rounds instead of 1. The 12 sessions used Clang and wasm-ld 20.1.8 and Node.js 22.24.0. All 15 target controls behaved as expected. The separate 11-tick process timing passed the normal limit and failed the deliberately tiny budget. GitHub removed a Visual Studio helper (`vctip`) at replay job teardown, outside the guarded fleet and process tests. |
| G6 · Installation and cleanup | Windows and Linux upgrade rehearsals from 1.6.0 changed 14 existing files and added 2. A second preview was empty. Local settings, catalog edits and a separate binary survived. Rollback restored all 69 original files byte for byte. Windows symlink, junction and hard-link checks passed. Timeout and Job Object closure each removed three owned processes and spared the unrelated control. Handle counts stayed stable for 20 cycles. |
| Distribution | Verified 198 distribution files and 70 installed files, 14 skills, 10 roles and unchanged K13 version 1.0.0. Rendered all 84 [manual](../BH-Codex-Harness-Manual.pdf) pages and checked 103 bookmarks, 411 internal links and 93 repository links. See [upgrade notes](../QUICKSTART.md#upgrade-notes) for K08, K09 and K12. |
| G7 · First game trial | Pending a real client, approved behavior, trusted bridge, independent review and player feedback. The native fleet and JavaScript combat scenes are separate synthetic exercises. This release did not deploy to a studio workstation, run a live game or multiplayer service, or measure hardware rendering performance. |

## 1.6.0 · Game programming patterns, portable C++ and gameplay replay

**December 30, 2026 · GO for the harness. The first game trial remains open.** See the [qualification plan](../evaluations/ENGINEERING-1.6.md) and [hosted run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52813497507). [Candidate 27c2e5c6](https://github.com/BH-Studio/boarshead-ai/commit/27c2e5c698f19a7148038c1b4a76392c28845cad) tested harness tree `af5aea8db5fa88c8264b977fe208089b3dd516ac`. Only this record and two manual corrections on pages 5 and 48 changed after the candidate. All installed files, test code, exercises and scenario data match that tree.

| Scope | Result |
| --- | --- |
| E1 · Windows | Windows Server 2025 with CRLF, Python 3.12.10, Git 2.56.1 and PowerShell 7.7.1. **202 passed, 0 failed, 0 skipped** in 168.484 seconds. The [inventory](../evaluations/release_tests.json) retains all 182 tests from 1.5.1, adding three routing tests, eight engineering tests and nine replay tests. |
| E1 · Linux | Python 3.12.16 and Git 2.56.1. **197 passed, 0 failed, 5 skipped** in 75.753 seconds. The five PowerShell cases passed on Windows. These are two runs of the same inventory. |
| E2 · Routing | Confirmed an explicit C++ unit gets scoped guidance while an unrelated writer keeps the original brief. Candidate review sees the C++ work. Test planning leaves the approved checks intact. Regression coverage includes both unit identifiers and full unit records. No live model trial was performed. |
| E3 · Compilers | Ubuntu 24.04 with Clang and clang-tidy 18.1.3 and GCC 13.3.0. Clean controls passed. Both compilers detected the ignored parameter. Clang-tidy detected a C-style cast removing const. The original numeric cast did not exercise that rule and was replaced. GCC runtime checks identified signed overflow and a heap overrun. The bound checker handles self-contained C++17 files. The sanitizer exercises use disposable samples. |
| E4 · Cross-target replay | Windows Clang and wasm-ld 20.1.8 and Node.js v22.24.0. Twelve fresh sessions covered native and Wasm clean and delayed builds. With seed 21 the three trials ended with 2, 1 and 1 rounds on both clean targets. Both delayed builds failed only at input tick 10. The first mismatch was ammo, expected 1 and observed 2. Both targets were checked against the same independent expectations and against each other. This measures discrete states in a Node host and native executable. |
| E5 · Installed replay | An additional disposable Linux installation used the K13 observations runner, protected inputs and a compiled native fixture. Three passing cases reached REVIEW. Altering trace.json stopped review with an evidence mismatch. A separate late build reached FAILED with only before and after passing. The recorded boundary counted one accepted shot instead of two. This check is separate from the 202 tests. |
| E6 · Migration | Windows and Linux rehearsals changed 19 existing managed files and added seven. The preview after applying was empty. The customized project, catalog and unrelated binary survived. Rollback restored 62 original files byte for byte. K13 remains at 1.0.0. |
| E7 · Windows controls | Hard links, symlinks and junction checks passed. The timeout and Job Object tests removed all three owned processes and spared the control in each case. Handle counts stayed stable across 20 cycles. Chromium 151.0.7922.34 with SwiftShader passed both clean browser pilots and detected the injected failures, including frozen output, reversed roll and stuck input. The browser checks use synthetic scenes. GitHub removed a Visual Studio helper (vctip) at job teardown, outside the harness process tests. |
| Distribution | Release checks passed for 186 distribution files and 68 installable files, including 14 skills and 10 roles. Rendered all 80 [manual](../BH-Codex-Harness-Manual.pdf) pages and checked 98 bookmarks, 390 internal links and 89 repository links. |
| E8 · First game trial | Pending an approved game milestone and its own adapter. Record the original failure, the correction, review effort and player observations. This release ran no live studio server, workstation deployment, performance qualification or real-game test. |

## 1.5.1 · Supervised Nakama validation

**December 29, 2026 · GO for the harness. Workstation validation is pending.** The [Windows and isolated service jobs](https://github.com/BH-Studio/boarshead-ai/actions/runs/52706368562) passed the [test plan](../evaluations/NAKAMA-1.5.1.md) through N6. [Candidate 66750a31](https://github.com/BH-Studio/boarshead-ai/commit/66750a316930fa689d13f7fd1f7aad2acbea7af4) used harness tree `c8ce215645e365b26b154b8a79f59a7a6b85fbfc`. This report is the only change to that harness tree after qualification.

| Scope | Result |
| --- | --- |
| N1–N4 · Offline controls | All 19 account, endpoint and evidence tests and eight wire tests passed. Rejected invalid destinations, redirected responses, unverified identities, stale sessions and altered evidence. Tests also covered lost responses, interruptions and ambiguous cleanup. |
| N5 · Real service | The [loopback run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52705420614) and private IPv4 run used disposable Nakama 3.37.0 and PostgreSQL 16.8. The latter used an internal Docker network on Ubuntu 24.04, no published ports, the PowerShell launcher and websockets 16.0. Health produced zero user changes. Two accounts authenticated, refreshed sessions and exchanged data. After a departure the same user rejoined the match on a new socket. Three connections, two deliveries of the same command, one application by the test receiver. Both clients left. |
| N5 · Cleanup | The driver confirmed absence for each account. Separate database observations in the disposable lab recorded two inserts and two deletes paired by identity. The user count returned to one. Both manifests verified offline. A separate [interrupt after both clients joined](https://github.com/BH-Studio/boarshead-ai/actions/runs/52706539326) correctly returned HOLD, exit 3. The journal and database confirmed both removals. The temporary services were torn down. |
| N6 · Native Windows | Windows Server 2025 with CRLF, PowerShell 7.7.1, Python 3.12.10 and Git 2.56.1. **182 passed, 0 failed, 0 skipped** in 206.703 seconds. The [inventory](../evaluations/release_tests.json) retains 155 tests and adds 27. All five PowerShell cases ran. The launcher passed health against a local HTTP fixture with spaces in its paths. Without the pinned library the relay returned BLOCKED before authentication. Both records rechecked. |
| N6 · Linux | Python 3.12.16 and Git 2.56.1. **177 passed, 0 failed, 5 skipped** in 236.147 seconds. All skips required PowerShell. The Linux inventory matched Windows. |
| N6 · Upgrade and process controls | Upgrading 1.5.0 to 1.5.1 changed nine managed files and preserved customization. Rollback restored all 59 original files byte for byte. Separate LF and CRLF checks each passed verification, two rollback tests and six browser-input tests. Windows timeout and Job Object closure left zero of three owned processes and spared the control. Handles stayed at 143 over 20 cycles. Link and junction tests passed. GitHub removed a Visual Studio helper (vctip) at job teardown, outside the harness process tests. |
| N6 · Game fixtures | Native and Wasm parity passed with final state `[11,4,1,20]`. All 15 target controls gave the intended results, including five expected failures. Chromium 151.0.7922.34 with SwiftShader passed both clean browser pilots and detected the injected failures. The Windows validator rechecked 127 evidence files. |
| N6 · Distribution | 168 files, 61 installable. The [manual](../BH-Codex-Harness-Manual.pdf) rendered on all 77 pages. Verified 94 bookmarks, 374 internal links and 86 repository links. Pages 75–77 cover the [operator procedure](../project-template/Docs/Harness/NAKAMA-LAN.md). |
| N7 · Pending | The hosted lab supplied a temporary key through the process environment. A private interactive key entry and the actual workstation-to-server route still need operator validation. No studio service, administrator console or production game was used. |

The private network run recorded health manifest SHA-256 `f7832abf4d5fd6c28b505e78a4c02e9dd4fc76422bf6e0435e690f2c539ce24c` and relay manifest SHA-256 `91c3ed492776575c94352776a9b674ad754043bfbcc1dc171379cb1da3aa8599`. The relay result covers client-side duplicate handling. Server-authoritative game logic, capacity and the deferred token benchmark remain outside this assessment.

## 1.5.0 · Cross-target validation

**December 29, 2026 · GO for the harness and its documented test fixtures.** The [Windows and Linux runs](https://github.com/BH-Studio/boarshead-ai/actions/runs/52703555946) passed the [validation plan](../evaluations/TARGETS-1.5.md) for the available targets. Both jobs checked out [candidate 81e312ac](https://github.com/BH-Studio/boarshead-ai/commit/81e312acb3ca06fe8f30eaff79662a8e269cd493) with harness tree `6eee354c01364cd6ed8dd2c960f1a4b5c1409e51`. The published harness differs from that tree only in this report.

| Scope | Result |
| --- | --- |
| V1 · Native Windows | Windows Server 2025, Python 3.12.10, PowerShell 7.7.1, Git 2.56.1, CRLF checkout. **155 passed, 0 failed, 0 skipped** in 183.515 seconds. The [inventory](../evaluations/release_tests.json) retains all 126 cases from 1.4.1 and adds 29. All five PowerShell and loopback relay cases ran. |
| V1 · Linux | Local Python 3.12.16, Git 2.56.1. **150 passed, 0 failed, 5 skipped** in 232.048 seconds. The five skips require PowerShell. The Ubuntu job separately ran all 16 adapter tests and the compiled and browser pilots. |
| V1 · Upgrade | Upgrading 1.4.1 to 1.5.0 changed 7 managed files, retained project customizations, validated the older K13 package and produced a clean second preview. Rollback restored all 57 original files byte for byte. Separate LF and CRLF checkouts passed the verifier, two rollback tests and six browser-input tests each. |
| V1 · Cleanup | Timeout and Job Object closure each left zero of three owned processes alive and spared the unrelated control. Handles 143 before and 143 after 20 cycles. File symlink, hard-link and junction checks passed. GitHub cleaned up one Visual Studio helper (vctip) at job teardown, outside the test process controls. |
| V2 · [Portable replay](../examples/parity/README.md) | Windows (Clang 20.1.8, Node 22.24.0) and Ubuntu (Clang 18.1.3, Node 22.23.5) each ran two native and two Wasm clean sessions plus the Wasm mutant. Seed 21, 11 ticks. Every clean state and consumed input matched the independent reference. The final state was `[11,4,1,20]`. The mutant alone refused the legal shot at tick 10 and ended at `[11,4,2,10]`. |
| V3 · [Flight](../examples/flight/README.md) | Browser-driven focus loss, blur release, lock, release and reacquisition passed. Clean roll and reversal matched the basis vectors, quaternion and visible marker. The pilot detected stuck thrust, reversed roll and frozen rendering. Both hosts rechecked five traces and 15 PNGs apiece after closure. |
| V3 · [Original browser pilot](../examples/playtest/README.md) | On Windows the clean controls passed. The late, frozen and stuck cases failed at the expected assertions and blocked the dependent case. A fresh clean candidate reached REVIEW. Replacing or removing a final capture stopped progression. Both browser pilots used Chromium 151.0.7922.34, Playwright 1.62.0, Pillow 13.0.0 and SwiftShader. |
| V4 · [Engine reports](../examples/targets/README.md) | Synthetic Unity NUnit and Unreal Automation exports matched the exact expected cases. Both failing reports identified Flight.Roll. The six-axis fixture caught a reversed positive roll. In an installed disposable project, changed evidence stopped return and a stale session stopped repair. |
| V5 · Authority | The exercise correlated the shot, one server damage event, remote observation, new connection and duplicate retry. Two, five and twenty simulated peers converged at 90 health. The regression suite also covered four. The faulty session key applied damage twice, leaving 80. The check failed deduplication, single damage and convergence. |
| V6 · Workload | All 15 offline controls had the intended outcomes, including five specific failures. The artificial load p95 of 14,890 µs passed 16,667 µs and failed 11,000 µs. Four delayed snapshots in a separate two-peer fixture caused up to three ticks of divergence and recovery in one tick after the last delay. Clean and repeated records matched byte for byte. |
| V7 · Distribution | 161 files, 58 installable. Both copies of K13 remain at 1.0.0. The [74-page manual](../BH-Codex-Harness-Manual.pdf) rendered throughout. 90 bookmarks, 356 internal links and 83 repository links verified. Pages 69–74 cover this release. |

### Measured native replay time

Each [timing control](../examples/parity/timing.py) used three warm-ups and 20 measurements of the complete native 11-tick process including executable hashing, startup, replay and shutdown. Both measured p95 values passed the one-second control and failed the deliberately unrealistic one-microsecond control. Values below are milliseconds, rounded to three decimals. The nearest-rank p99 is the maximum sample here.

| Hosted runner | Reported CPU | p50 | p95 | p99 |
| --- | --- | ---: | ---: | ---: |
| Windows, GCC | AMD EPYC 9V74 80-Core Processor | 6.951 | 7.269 | 7.334 |
| Ubuntu, Clang | AMD EPYC 9V74 80-Core Processor | 1.154 | 1.183 | 1.204 |

The runners reported the same CPU model but used different operating systems and compilers. These values test the budget logic and include launch overhead. Do not infer platform rankings, game frame rates, GPU performance or real network latency. A supplemental native exercise on Linux used 64 fresh sessions covering idle, held fire, alternating movement and mixed input across four seeds and lengths of 1, 10, 11 and 128 ticks. All 2,400 steps matched the independent reference.

### Scope and retained evidence

The [first combined run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52703096151) held promotion when the Windows C++ standard library required Clang 22 but the hosted compiler was Clang 20. The host needed only the C runtime. It now uses those headers directly. A [focused rerun](https://github.com/BH-Studio/boarshead-ai/actions/runs/52703331139) and the complete qualification then passed.

The final Windows validator rechecked 127 evidence files. Manifest SHA-256 `bc982f10db5b2050a72483c440f3ee6d307c100dd3121cd332bebb45af93122d`. The run logs contain the summaries. Private captures were temporary on the hosted machines. No workflow was installed on the default branch.

These results cover disposable fixtures and the named runners. No workstation certification, unmodified game build, physical input, running Unity editor or player, Unreal editor or packaged game, live Nakama match or hardware GPU measurement was attempted. The next field test needs a reviewed real build, an authorized disposable server for multiplayer and independent evidence per target. No live model probe, token study or AI quality comparison ran.

## 1.4.1 · Windows validation

**December 29, 2026 · GO on hosted Windows.** The [native Windows run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52700684384) passed all seven stages of the [validation plan](../evaluations/WINDOWS-1.4.1.md). All **126 tests passed** in 177.531 seconds, with zero failures, errors or skips. The validator matched all 113 original test IDs and counted the 13 additions separately.

The runner used Windows Server 2025, Python 3.12.10, Git 2.56.1 and PowerShell 7.7.1. Python verified the selected PowerShell version after the workflow checked the portable package digest. Git checked out the modules template with CRLF. The test used [candidate bae87e34](https://github.com/BH-Studio/boarshead-ai/commit/bae87e3436fe9aebe0f6d32b866a277660837f7a) with harness tree `9fe407e5e563d7178e68ea18833fe15e01a2872f`. The checkout stayed clean. Only this report changed in the harness after qualification.

| Check | Observed result |
| --- | --- |
| Rollback | The regression test restored the installed bytes. A separate control proved that a newline-only edit still prevents rollback and preserves the edited file. |
| PowerShell and Nakama | The wrapper and all four relay tests passed against disposable loopback fixtures. They exercised confirmation, rejection of an unexpected message, error handling and two peers. |
| File links | Symlink, hard-link and junction rejection passed. The runner could create all three kinds of link. |
| Process management | All ten suite cases passed. Separate timeout and Job Object close checks each left zero of three owned processes alive. Both unrelated controls survived. The handle count stayed at 143 across 20 cleanup cycles. |
| Upgrade and rollback | The 1.4.0 → 1.4.1 upgrade changed four managed files. Custom project and catalog settings and binary data survived. The earlier K13 package validated, a second preview was clean and rollback restored all 57 original files byte for byte. |
| Three.js pilot | Playwright 1.62.0, Pillow 13.0.0 and Chromium 151.0.7922.34 with SwiftShader completed the pilot in 62.969 seconds including setup. Clean and repeat passed. The pilot detected the late input, frozen frame and stuck input, then blocked the dependent case. Fresh clean evidence reached `REVIEW`. Replacing or deleting the final image blocked progression. |
| Evidence | The validator rechecked 105 evidence files. The manifest SHA-256 was `bf91aaa3314768721634e6066cb7a92b7b181defd3d45a509e891e6ecd42c063`. The run log records the outcome and digest. Raw files were temporary on the hosted runner. |

### What changed since the Windows hold

The earlier workstation report for 1.4.0 recorded 105 passes, one failure and seven skips. The failing test copied a CRLF source template over an LF installation. The installer correctly preserved the edited file. The updated test restores the actual installation bytes. The [first full candidate run](https://github.com/BH-Studio/boarshead-ai/actions/runs/52700364304) passed the suite but held promotion because the new upgrade rehearsal looked up the historical tree from a subdirectory. The rehearsal now archives the pinned distribution from the Git root. The successful run repeated every stage.

**Linux cross-check.** Python 3.12.16 and Git 2.56.1 recorded 121 passes and five PowerShell skips in 158.270 seconds, with no failures or errors. Separate LF and CRLF checkouts passed the distribution verifier, both rollback cases and six browser-input tests. The distribution contains 142 files, including 56 installable files. The 68-page [manual](../BH-Codex-Harness-Manual.pdf) passed navigation checks for 83 bookmarks, 325 internal links and 77 repository links.

**Scope.** Raven's local PowerShell selection and symlink privileges remain unverified after its update. Use the [workstation runbook](../evaluations/WINDOWS-1.4.1.md) for local evidence. No production game, live Nakama service, model probe or token benchmark was used. Game acceptance and the paused token study remain separate.

## 1.4.0 · Security and evidence integrity

**December 29, 2026** — The [validation plan](../evaluations/SECURITY-1.4.md) passed its Linux controls. The [full suite](../tests) recorded **108 passed, 5 skipped, 0 failed** across 113 tests in 134.403 seconds. The five skips were the PowerShell wrapper and four optional Nakama relay tests. This host lacked PowerShell 7. The Windows Job Object path was not exercised. Run the suite on Raven before relying on Windows-specific behavior.

**Environment** — Linux x86-64, Python 3.12.16, Git 2.56.1. Tests used temporary Git checkouts and synthetic inputs. No live model calls, hosted scans, account keys, production games or running game services were used for these tests. The live Raven token study remains paused. No token savings or comparative AI review quality can be inferred.

| Plan | Observed result |
| --- | --- |
| S1 · [Routing](../tests/test_security.py) | The read-only report selected five risks and two required checks in the lab. Approval, protection, tracked inputs, policy pins, expected assertions and routes were enforced. Actual changed paths were checked for additional risks. No policy was needed for the original lab. |
| S2 · [Authority](../examples/security/authority.py) | Alice's attempt to grant Bob's reward was denied with an empty ledger. One grant of 10 to Alice survived three retries through fresh SQLite connections. A deliberately incorrect implementation failed the control. |
| S3 · [Policy and retest](../tests/test_security_flow.py) | Local checks exercised Python syntax and assertions, literal credentials, dependency pins and container declarations. The installed negative run returned `DEP-PIN` and `SECRET-LITERAL` without the sentinel value in the output, receipt or portable return. A fresh plan and candidate passed the repaired control and full closure. Review and human acceptance were simulated in the disposable lab only. |
| E1–E2 · [Evidence](../tests/test_integrity.py) | Fresh declared proof passed. Substitution, missing files, a shortened manifest, an added entry and a late edit prevented the affected review, export, acceptance or reconciliation. The collector rejected ambiguous names, stale identity, wrong builds and targets, links, special files and size violations. A later runner changing a sibling's output invalidated the measurements before progression. The portable receipt retained ordered hashes and omitted private capture names, contents and log text. |
| E3 · [Classification](../tests/test_evidence.py) | Named JUnit failures produced `FAIL`. Skipped, missing or errored cases could not pass. Missing capability produced `BLOCKED`. Malformed proof and timeouts produced `ERROR`. The installed coordinator refused repair after an infrastructure stop. |
| R1 · [Process control](../tests/test_process_guard.py) | All ten controls passed. Temporary profiles excluded fake credentials and proxy settings. A runner name alone could not obtain the test key. Cancellation released a simulated held input and restored the original setting. A stale cleanup acknowledgement prevented success. Interrupt, startup timeout, remaining wall time and unwanted descendants were exercised. A separate timeout control left an unrelated sleeping process alive. |
| U1 · Upgrade | Installed 1.3.0, customized the project, catalog and a binary file, then applied 1.4.0. Sixteen managed files changed. The old package validated, local data survived and the second preview was clean. Rollback restored all 51 original files outside Git and private state byte for byte. |
| D1 · Distribution | Verified 134 files, including 56 installable files. Checked payload hashes, syntax, schema copies, role inventory and local documentation links. The 67-page [manual](../BH-Codex-Harness-Manual.pdf) rendered throughout. All 319 internal links and 76 repository targets resolved. The guide's new workflows are on pages 63–67. |

### B1 · Browser run

The separate [browser pilot](../examples/playtest/README.md) took 36.949 seconds for both plans on this host using Chromium 143.0.7499.0 with software WebGL, Three.js r160, Playwright 1.62.0 and Pillow 13.0.0. The selected executable had SHA-256 `52bfc7e573cc3d0f1647ef4c10e646c47ae7bf5f9a7e8c0f7832abd961fb5c0c`. Timings are observations from one run. They include setup, simulated work and deliberate rejection tests.

| Check | Observed outcome |
| --- | --- |
| Clean and repeat | Both passed and produced identical trace bytes. |
| One-tick delay | Failed `accept-t10` on web. The coarser ticks 9 and 11 missed the defect. |
| Frozen rendering | Failed `frame-motion` despite the simulation changing. |
| Stuck input | Failed `motion-release` and `frame-motion`. |
| Dependent case | Blocked before launch after the failed prerequisite. The negative plan correctly ended in `FAILED`. |
| Fresh clean closure | Reached `REVIEW` with 14 final artifacts, six from the marker checks and eight from the web check. Substituting the final PNG prevented return. Deleting it prevented the coordinator check. Restoring the original bytes allowed both commands. No game approval was issued. |

An earlier development run stopped when a file changed between installer checks. Its partial results were discarded. The timings and outcomes above use the final frozen payload.

### Limits and next validation

The built-in rules check declared local inputs. They do not determine whether a dependency has known vulnerabilities or certify container safety. The ledger does not exercise real authentication, concurrency or Nakama. The runner trusts the local OS and adapter. Network isolation requires an external boundary. The browser exercise demonstrates integrity of the approved evidence set on one synthetic target. It cannot prove honest rendering, human playability or performance on another machine.

Before a production claim, repeat cleanup and relay controls on the actual Windows stack, approve the game's threat model, and independently reproduce one denied action and one corrected build with a fresh target-specific receipt. Keep the version 1.5 pilot and any broad security assessment separately scoped.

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

# Changes

## 1.6.1.6 · January 2, 2027

- Add [one milestone decision](templates/PRODUCER.md#one-milestone-decision), a private handoff and [foreground execution](project-template/Docs/Harness/AUTONOMY.md). Cover only approved handoff publication and the bounded engineering work. Keep preparation-only and publication-only stops.
- Add [autonomous profiles](project-template/Docs/Harness/USAGE.md), account reserve checks, review capacity and shared repair ceilings. Track isolated reviewer evidence, rerun verification and request a fresh assessment after corrections. Close verified engineering automatically at ENGINEERING_COMPLETE. Fix in-design defects, expand regression coverage and collect material changes in one final Designer report.
- Keep `auto`, `auto --review`, supervised review, manual installs and K13 1.0.0. Support upgrades from 1.6.1.5. Refresh Designer instructions and K12 with the [quick start](QUICKSTART.md#upgrade-notes). Check actual [qualification results](review/VERIFICATION.md) before a live pilot.

## 1.6.1.5 · January 1, 2027

- Add the opt-in [Windows workstation profile](workstation/README.md#windows-client-tools), pinned vcpkg manifest, compile probes and [SDL GPU lab](examples/windows/README.md). Keep the executable, fixtures and installation dependencies outside game overlays.
- Route four [studio skills](research/WINDOWS.md) on demand. Extend input, UI, C++ and review guidance. Keep `windows-client` under `native`, retain `web` and preserve K13 at 1.0.0.
- Add native package checks, controlled input, session-bound captures, independent image checks, six-axis replay comparisons and hardware report evaluation. Separate physical devices, player studies and external measurements from synthetic controls.
- Support tracked and managed upgrades from 1.6.1.4 and retain the 1.6.1.3 repair map. Refresh ChatGPT guidance, [prompts](PROMPTS.md#develop-and-verify-a-windows-client) and [manual](BH-Codex-Harness-Manual.pdf) pages 105–108. Add 34 tests to reach 357. See [results and remaining checks](review/VERIFICATION.md).

## 1.6.1.4 · January 1, 2027

- Resolve GitHub HTTPS and SSH identities locally. Check explicit IDs, remote selection, registered roles and context-sensitive example values. Preserve intentional unregistered custom IDs.
- Report selected and recommended targets in preview. Protect valid settings on upgrade. Use [repair](INSTALLATION.md#upgrade-or-correct-an-identity) to correct an identity, replace a target set or reconcile a supported installation. Review history before sensitive changes and retain local backups for rollback.
- Extend installed preflight with approved registry and release comparisons. Distinguish repository declarations, module compatibility and build evidence. Keep K13 at 1.0.0 and preserve both registry formats.
- Replace copyable sample installation identities with detection or explicit input. Add [eight worked examples](INSTALLATION.md), troubleshooting, operator prompts, regression tests and manual source for this update.

## 1.6.1.3 · December 31, 2026

- Add planned ownership to private registry format 1.1.0. Keep legacy 1.0.0 snapshots and the K13, project and FMR formats unchanged.
- Add read-only `registry owner` and `registry compare`. Show planned search results separately and reject premature pins, unresolved dependencies, collisions and misrouted requests.
- Add seven tests, bringing the release inventory to 293. Refresh the installer, ChatGPT guidance, operator manual and [upgrade notes](QUICKSTART.md#upgrade-notes).

## 1.6.1.2 · December 31, 2026

- Add the [registry](project-template/Docs/Harness/REGISTRY.md), discovery across catalogs, reverse impact, drift and reviewable snapshot proposals.
- Add [Framework Module Requests](project-template/Docs/Harness/COORDINATION.md), private per-checkout state, digest checks, evidence templates, delivery and consumer receipts. No automatic sync or outside writer.
- Add the bh-coordination skill, K08, K09 and K12 guidance, [prompts 33–35](PROMPTS.md#coordinate-a-framework-change), operator manual pages 91–95 and [a two-repository rehearsal](examples/coordination/README.md). K13 remains 1.0.0. No additional runtime dependency.
- Expand the release inventory from 250 to 286 checks. See [qualification](evaluations/COORDINATION-1.6.1.2.md) and [results](review/VERIFICATION.md).

## 1.6.1.1 · December 31, 2026

- Add three scoped skills, [screen and component briefs](project-template/Docs/Harness/UI-SPEC.md), input ownership and a UI handoff using existing K13 pages. Refresh the Project instructions and K01, K08, K09 and K12.
- Add [UI evidence](project-template/Docs/Harness/UI.md), the [Vesper exercise](examples/ui/README.md), a verified local axe-core 4.14.1 scanner for browser setups and expanded Windows qualification.
- Run [the UI checks](evaluations/UI-1.6.1.1.md) on demand. No new model route, server, production dependency or game runtime. Review changes to bound files before rebinding.

## 1.6.1 · Engine-free patterns and browser gameplay

- Expanded the [pattern guide](project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) with Factory, Type Object, Flyweight, Strategy, Decorator, Adapter, MVP and Double Buffer. Added SOLID review questions and tests for lifetime, substitution and display independence. Updated K08, K09 and K12.
- Added a [C++17 fleet lab](examples/fleet/README.md) and a [Three.js combat lab](examples/combat/README.md) covering input, ship and camera motion, impact, HUD recovery and restart. The Windows browser stage now runs all three labs.
- Added the [installed browser helper](project-template/Docs/Harness/BROWSER.md) with pinned observations and image evidence. It runs only in a trusted adapter on request. Existing K13 contracts, approval boundaries and role counts are unchanged.
- Added 23 tests, bringing the inventory to 225. See [qualification](evaluations/GAMEPLAY-1.6.1.md), [upgrade steps](QUICKSTART.md#upgrade-notes), [prompts](PROMPTS.md#verify-gameplay-and-design) and [manual](BH-Codex-Harness-Manual.pdf) pages 81–84.

## 1.6.0 · Game programming patterns and replay

- Added the [game programming skill](project-template/.agents/skills/bh-game-programming-patterns/SKILL.md), C++ and gameplay references, scoped implementation guidance and candidate review prompts. Updated Project instructions, K08, K09 and K12. K13 remains 1.0.0.
- Added a [C++17 source checker](project-template/Docs/Harness/CPP.md) with optional clang-tidy and separate [warning and sanitizer controls](examples/engineering/README.md).
- Added [versioned gameplay scenarios](project-template/Docs/Harness/GAMEPLAY.md), measured transition counts, fresh sessions, first differences and evidence traces. The [native and WebAssembly lab](examples/gameplay/README.md) checks both correct and delayed builds.
- Retained the previous 182 tests and added 20. Updated [verification](review/VERIFICATION.md), [upgrade guidance](QUICKSTART.md#upgrade-notes), [prompts](PROMPTS.md#choose-and-test-a-pattern) and [manual](BH-Codex-Harness-Manual.pdf) pages 78–80. No new background work or model calls.

## 1.5.1 · Supervised Nakama LAN validation

- Added an explicit local profile, health-only mode and separately confirmed two-peer exercise. Restricted access to the approved game API on one literal private address or loopback. The general runner policy is unchanged.
- Added account ownership checks, session refresh, bidirectional relay, disconnect and rejoin, receiver duplicate suppression, self-deletion and absence checks. Uncertain cleanup holds the result.
- Added private evidence and offline verification, a [PowerShell launcher](validate_nakama.ps1), 27 offline tests and a [test plan](evaluations/NAKAMA-1.5.1.md). The 182-test inventory retains all 155 cases from 1.5.0.
- Updated the [quick start](QUICKSTART.md), [manual](BH-Codex-Harness-Manual.pdf), K14 and operator guides. No changes to model routing, background behavior, K13 or the deferred token study.

## 1.5.0 · Cross-target validation

- Added native C++17 and WebAssembly exact replay, an independent reference, mutation testing, optional installed bindings and a separate native CPU time check.
- Added Three.js focus, thrust release, pointer lock and orientation checks with 15 verified frames. Included these in on-demand Windows validation.
- Added the [target API](project-template/Docs/Harness/TARGETS.md), exact engine case conversion, multiplayer and performance controls and a [fixture lab](examples/targets/README.md). Evidence uses the existing declarations and K13 1.0.0.
- Added 29 regression cases and a fixed inventory for all 155 tests. Upgrades rehearse 1.4.1 to 1.5.0. Updated Project sources, [quick start](QUICKSTART.md), [manual](BH-Codex-Harness-Manual.pdf), [roadmap](ROADMAP.md) and [test plan](evaluations/TARGETS-1.5.md).
- No change to per-chat execution, model routing or the deferred live token study. Production game builds and live services need independent qualification.

## 1.4.1 · Windows compatibility and release checks

- Repaired a regression test that copied CRLF bytes over a normalized LF installation. Added a control proving even a newline-only edit still blocks rollback until the original bytes are restored.
- Separated hard-link and symlink security checks. Added independent Windows Job Object timeout and close tests, an unrelated-process control, twenty cleanup cycles and junction rejection.
- Made the Three.js pilot tolerate Git CRLF expansion while requiring the exact pinned SHA-256 for every executed copy. The source fixture stays untouched.
- Added an [offline readiness check](readiness.py) and an [on-demand Windows validator](evaluations/WINDOWS-1.4.1.md) with the original 113 cases counted separately, a 1.4.0 upgrade rehearsal and private per-run evidence. The browser setup is explicit and isolated.
- Updated the [quick start](QUICKSTART.md), [manual](BH-Codex-Harness-Manual.pdf) and [release record](review/VERIFICATION.md). No policy, model, metering, startup or contract changes.

## 1.4.0 · Security and evidence integrity

- Added an opt-in per-game threat model, read-only security routing, local policy checks and a disposable SQLite denial and retry exercise. No hosted scan or credential is needed.
- Added protected evidence declarations, identity-bound manifests, exact membership and digest checks, and portable references without private filenames. The Three.js pilot now tests the coordinator after capture substitution and deletion.
- Limited local runner environments and added owned process cleanup with optional startup, simulation and cleanup controls. Invalid proof and unavailable prerequisites cannot trigger automatic implementation repairs.
- Preserved K13 and game records at 1.0.0, installation-only CLI checks and existing model choices. The live token study remains deferred.
- **Upgrade** — Finish or archive active work first. Revisit runner dependencies, exit codes and output locations. Declare required additional files and rerun visual evidence. See the [quick start](QUICKSTART.md), [manual](BH-Codex-Harness-Manual.pdf), [validation plan](evaluations/SECURITY-1.4.md) and [results](review/VERIFICATION.md).

## 1.3.0 · Engineering quality and browser playtesting

- Added the read-only [test planning command](project-template/Docs/Harness/QUALITY.md) with human-readable and JSON views. It traces the existing K13 contract to units, checks and prerequisites and highlights risk and exact-tick questions.
- Extended the existing review and verification skills. One advisory request can cover specification and quality. No extra reviewer, change to model routing or new session preflight.
- Added a separate [Three.js and WebAssembly pilot](examples/playtest/README.md) with negative controls, repeat playback, independent pixel observations and a standalone frame audit. Core visual evidence enforcement remains planned for 1.4.
- Revised the [quick start](QUICKSTART.md), [manual](BH-Codex-Harness-Manual.pdf), Project instructions, K12 and test guidance. Preserved the 1.0.0 record formats and installation-only CLI checks.
- Deferred the live Raven token study. The frozen benchmark and earlier failure record remain separate from these tests.

## 1.2.1 · Installation preflight

- Added installer-only CLI discovery and explicit selection, a 0.171.0 version floor, ChatGPT login check and bundled model and reasoning checks. Preview binds the selected binary and the decision to request a live probe.
- Added an optional single medium-effort probe on confirmed apply, with separate token accounting and no automatic fallback. Local installation evidence is kept under `.bh/install`.
- Updated the quick start, operator manual and [Raven procedure](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md). The driver uses the checked CLI for the frozen 1.2.0 baseline. No compatibility checks were added to routine Codex sessions.
- Preserved the approved plan, game and K13 record formats, model routing, verification gates and offline lab.

## 1.2.0 · Efficiency and instrumentation

- Added four execution modes, risk-based review requirements and per-plan worker and reviewer model and effort selection. The approved plan binds these settings.
- Added optional raw token and invocation limits, threshold warnings, local reporting for active and archived work, and conservative handling of missing telemetry. Limits apply between Codex launches.
- Shortened worker context and separated operator reference material from the routine execution path. Automated review remains an explicit choice.
- Updated the [quick start](QUICKSTART.md) and [manual](BH-Codex-Harness-Manual.pdf). Added a [usage reference](project-template/Docs/Harness/USAGE.md) and [roadmap for 1.3–1.5](ROADMAP.md).
- Preserved the 1.0.0 project, catalog and K13 record format and the opt-in nakama/1 design profile. Complete or archive active work on the previous version before upgrading.

## 1.1.0

- Added K14 and routing for designing Nakama multiplayer in the game's ChatGPT Project.
- Added three installed Codex skills with client, server and verification references, including external C++ authority, runtime matches and relayed play.
- Added an opt-in nakama/1 profile carried in K13, intake checks, a two-peer loopback relay probe, a synthetic dedicated-server example and offline tests.
- Kept project, catalog and package format 1.0.0. Update the installed overlay and Project sources together. The manual at that release covered the 1.0.0 baseline.

## 1.0.0

- Initial game-neutral BH Codex harness distribution under bh-agentic-os.
- Added ChatGPT Project design instructions, 13 knowledge sources and a versioned handoff contract.
- Added a project-local Codex overlay with ten roles, ten skills, Python coordinator and PowerShell launchers.
- Added capability classification, placement checks, dependency checks, ordered unit verification, bounded optional CLI execution, explicit approvals, review, acceptance, return publication and read-back.
- Added previewed installation, manifest verification, rollback, disposable exercises, automated tests and a manual evaluation plan.
- Preserved existing studio assets and kept game and server implementation outside this release.

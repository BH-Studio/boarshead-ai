# Changes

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

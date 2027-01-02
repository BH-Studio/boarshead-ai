---
name: bh-verify
description: Map a game criterion to real measured evidence and run verification.
---

# Verify

Follow AGENTS.md. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md.

Coordinator only, use `test-plan FILE` when designing checks. Map each criterion to its units, prerequisites, target and decisive observation. Exercise a known failure and clean control. Sample before, at and after a boundary. For gameplay, distinguish input consumption, state change and visible output. See Docs/Harness/QUALITY.md for targeted investigations.

Inspect pinned runner identities, fixture, case counts, observations, exits and artifact hashes. For new regression coverage confirm the runner exercised the new case and checked its outcome. Report missing evidence if a case exists only in source. Autonomous runs repeat complete verification after changes and require a qualifying review for that same candidate. For supervised runs the coordinator can use `verify --profile fast` for a diagnostic, then `verify` for each unit and again for final closure. A missing or stale result requires a new run. Report unavailable targets. Exit status alone cannot establish behavior. Unlisted frames are diagnostic only. Never claim release or human acceptance from a check.

For Nakama use bh-nakama-verify. Match topology, services and targets to real results. Separate a transport probe and simulated peer traffic from game integration.

For a security or capture claim, inspect the applicable policy, expected assertions, named build and target in the local receipt. See Docs/Harness/SECURITY.md and EVIDENCE.md as needed. Stop on unavailable, skipped or altered proof. Keep raw data private.

For cross-target work consult Docs/Harness/TARGETS.md. Keep clocks, build evidence, cleanup, peer counts and performance budgets specific to the measured target.

For gameplay use the [scenario checks](../bh-game-programming-patterns/references/GAMEPLAY.md) that fit the criterion. Require a measured count of eligible cases for each required assertion. A zero count cannot establish the claim. Compare each target to an independent expectation before comparing targets to each other.

For Three.js inspect [browser evidence](../../../Docs/Harness/BROWSER.md). Correlate input, consumed action, camera and scene changes with the actual frames. A simulation trace alone cannot verify the displayed result.

For interactive screens check [bh-ui-verify](../bh-ui-verify/SKILL.md) and the [UI runner](../../../Docs/Harness/UI.md).

For graphics on Windows use bh-native-playtest. For native and web comparisons use bh-client-parity. Check a broken display with correct simulation and common incorrect results across both hosts.

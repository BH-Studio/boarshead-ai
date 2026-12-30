---
name: bh-nakama-verify
description: Verify a Nakama integration or review a multiplayer return. Use for live two-peer probes, native and web builds, authority tests, queue races, reconnection, persistence, scale and fault coverage.
---

# Prove the integration

Read AGENTS.md, relevant sections of Docs/Harness/NAKAMA.md, the approved profile, target list, protocol, criteria and checks. Map each proof topic to an executable test using [the evidence matrix](references/EVIDENCE.md). Use bh-verify, bh-review and bh-return. A reviewer remains read-only. Implement tests only inside an approved writable unit. A nested worker never runs the coordinator or a service.

1. Inventory the pinned server, runtime, SDK, actual target binaries, migrations, endpoint class, isolated identities, tools and environment. If the required environment is inaccessible, record BLOCKED or NOT_RUN with the precise missing evidence. Never quietly substitute a fixture.
2. Build or inspect the real game-facing tests. Require at least two independently authenticated game processes for a full integration. They must join the same approved authority, exchange meaningful state, disconnect and rejoin or be explicitly denied, and tear down cleanly.
3. Exercise cancellation and reordered events, duplicate actions, stale connections, incompatible builds, authorization failures, partial persistence and recovery. For each topic prove that a failing control is detected. Exercise enabled social features and every claimed platform independently.
4. Emit a fresh named observation only after evaluating the measured invariant. Never echo the expected strings from the profile. Match the approved check kind and exact names. Keep test inputs and local bindings under producer control. Run the scoped checks and final full-candidate verification through the coordinator when authorized.
5. Inspect actual receipts, candidate hashes, runner exit codes, logs, load budgets and raw artifact integrity. Compare the player's experience to human criteria separately. Flag hidden retries, zero cases, stale proof, reused results, leaked credentials and untested builds.

Return a criterion-by-criterion assessment with the environment, target, actual evidence level, limits and next action. The bundled PowerShell relay probe establishes only a transport baseline against a producer-started disposable service. It is never evidence of C++ SDK integration, runtime authority, matchmaking, private allocation, production readiness or completed gameplay.

For a producer-requested LAN validation, see Docs/Harness/NAKAMA-LAN.md. Leave it to the supervising operator. Never probe a LAN from a nested worker. Report API health, relay behavior, client-only deduplication and cleanup separately from game authority.

For real-time gameplay use the [connection transitions](references/EVIDENCE.md#connection-transitions) with the approved topology. For replay or timing claims consult the [gameplay checks](../bh-game-programming-patterns/references/GAMEPLAY.md).

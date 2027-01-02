---
name: bh-implement
description: Implement a single approved game unit with regression checks and strict ownership.
---

# Implement

Follow AGENTS.md. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md.

Inspect the exact unit paths and knowledge. Trace existing usage and establish a minimal red test or documented baseline. Split reusable logic from rules and adapters according to the approved placements. Keep C++ ownership, error behavior, data boundaries, deterministic seeds and failure cases explicit. Change only owned files. Run scoped tests when the role permits. Fix defects that violate approved behavior even when the fix is substantial. Add regression cases inside writable test paths and identify the runner and observation that exercise them. Preserve existing expectations and checks. Finish safe independent work and identify material design choices separately from operational obstacles. For an exec worker use the worker schema only. Never touch the runner definitions or alter acceptance criteria.

For Nakama inspect relevant sections of Docs/Harness/NAKAMA.md, then use bh-nakama-client or bh-nakama-server. Connect actual game entry points and service-facing tests. Only implement the approved authority model. Keep the C++ game server separate from embedded runtime code.

For gameplay decisions use [bh-game-programming-patterns](../bh-game-programming-patterns/SKILL.md). Apply the relevant [SOLID questions and engineering checks](../bh-game-programming-patterns/references/CPP.md) to changed C++. Keep Three.js presentation outside simulation decisions. Record rationale and actual results in the existing worker summary.

For screens use [bh-game-ui](../bh-game-ui/SKILL.md). For controls, focus and rebinding consult [bh-input-systems](../bh-input-systems/SKILL.md).

If a missing dependency belongs to another repository, follow [bh-coordination](../bh-coordination/SKILL.md). Identify the contract and failing consumer case. Leave cross-repository requests and decisions to the coordinator.

For approved Windows work use bh-windows-client and bh-native-rendering. Respect separate desktop, web, shared UI and simulation ownership. Use bh-client-parity when changing shared rules.

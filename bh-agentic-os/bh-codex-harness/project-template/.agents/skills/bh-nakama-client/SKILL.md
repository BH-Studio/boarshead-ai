---
name: bh-nakama-client
description: Implement or debug Nakama client and host integration in an approved game unit, including C++ SDK setup, login, session refresh, parties, matchmaking, join, presence, replication, reconnect and platform adapters.
---

# Implement the Nakama client

Read AGENTS.md, relevant sections of Docs/Harness/NAKAMA.md, the approved milestone, its Architecture/NakamaIntegration record and the detailed protocol pages. Follow bh-placement and bh-implement. Use [the client guide](references/CLIENT.md) for API choices and integration seams. Use bh-nakama-server for the other side and bh-nakama-verify for proof. Work only in the assigned unit. No coordinator calls from nested workers.

## Establish the actual target

1. Compare the game build manifests, SDK headers and configured transports to the approved pins. Identify an existing online owner, framework interfaces and adapter. Inspect the actual composition root and account UI. Work from the pinned SDK's public API. If required provider choices, versions or scope conflict, return DESIGN_CONFLICT before changing behavior.
2. Trace a single user from cold launch through first synchronized state, disconnection and logout. List expected success, failure and cancellation callbacks. Locate tests that distinguish the regression. Keep access and refresh tokens, SDK handles, device identifiers and account-link state out of portable gameplay, logs and saved match data.
3. Wire the real SDK into the target's build and startup, using approved dependency sources. Keep per-host initialization, persistence, event marshalling, networking and teardown outside the portable modules. Nothing should depend on an installed editor in an engine-free target.

## Deliver executable work

- Implement the approved neutral contracts and concrete adapters, dependency wiring, error mapping, callback lifetime, versioned codecs and player-visible transitions. Hook the actual game entry points. A library wrapper without a caller is unfinished.
- Use one serialized connection state machine. Register callbacks before connecting. Tag callbacks with a connection generation. Discard old work after account changes or shutdown. Drive both C++ client pumps. Prevent blocked waits on the thread that advances callbacks.
- Implement only the selected discovery paths. A queue ticket, a match token, a match ID and a dedicated assignment have different uses. Treat matched, admitted and synchronized as distinct states. Validate version, direction, message bounds and sequence before mutating derived state.
- Rebuild per-session presence and subscriptions after reconnect. Request authoritative state before replaying eligible inputs. Cancel active work and clear protected account material at sign-out. Verify multiple clients, failed refresh, timeout and cancellation. Keep disabled services disabled.
- If the approved host uses WebAssembly, Unity or Unreal, prove that target's actual SDK or host bridge independently. Do not infer native C++ SDK support from a successful desktop build.

## Completion

Return changed files, affected callers, dependency pins, state transitions, negative cases, evidence, outstanding blockers and untested targets. Respect the worker output schema when invoked by auto. No fabricated connectivity, approvals, credentials, publishing or deployment.

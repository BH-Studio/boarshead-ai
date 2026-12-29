---
name: bh-nakama-server
description: Implement approved Nakama server integration, including headless C++ session allocation, runtime RPCs and hooks, authoritative matches, relayed host policy, matchmaking, storage, results and local deployment configuration.
---

# Implement Nakama server responsibilities

Read AGENTS.md, relevant sections of Docs/Harness/NAKAMA.md, the approved Architecture/NakamaIntegration and its sibling design, topology, data and protocol records. Use [the server guide](references/SERVER.md) for the chosen branch. Use bh-placement and bh-implement. Carry out real code changes and regression tests inside the assigned game paths. Respect the worker schema and the producer's authority.

## Route by the approved topology

- **dedicated** keeps simulation in the headless C++ server. Implement the approved allocator and trusted provider bridge, roster admission, direct game transport, finalization and cleanup. A pre-existing dedicated process can serve a local pilot. Do not assume dynamic allocation exists.
- **nakama** requires an approved runtime match handler. Implement its initialization, admission, join, loop, leave, terminate and signal behavior. The service supports Go plugins, compatible JavaScript compiled from TypeScript and Lua. Never attempt to load the C++ game server as a Nakama runtime plugin.
- **relayed** needs an explicit host and host-loss policy. Nakama transports opaque data. Enforce any trusted progression or score change on a separately verified service or disable that operation.

If topology, runtime language, authority split, target pins or credential ownership are unresolved, return DESIGN_CONFLICT. A bridge must not become an unapproved second simulation. Keep new design in ChatGPT.

## Implementation obligations

1. Verify current SDK, server, runtime and deployment pins. Trace the actual startup, runtime registration, build and test paths. Check the existing game environment and supported provider capabilities before adding dependencies.
2. Implement the agreed workflow from ticket or invitation to synchronized play. Check authoritative identity, build, roster, capacity, timeout, late join, reconnect and replay at admission. Treat properties, match labels, join metadata and payloads as untrusted.
3. Implement validated inputs, protocol bounds, state changes, persistence, ownership and idempotent finalization. Include failures, restart behavior, draining, observability and rollback. Reuse the package's approved network and storage abstractions.
4. Prove the service-facing code actually runs. Add negative tests and multi-client integration probes using bh-nakama-verify. Hand off any task that needs an unapproved language, deployment, secret, service, path or network privilege to the producer. Never deploy or start public listeners.

Return a precise list of contracts, migrations, generated artifacts, environment prerequisites, affected callers, validated claims, risks and missing evidence. A host-only echo cannot satisfy a server-authority requirement.

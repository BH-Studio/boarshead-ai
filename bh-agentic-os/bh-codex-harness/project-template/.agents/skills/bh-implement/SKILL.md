---
name: bh-implement
description: Implement a single approved game unit with regression checks and strict ownership.
---

# Implement

Follow AGENTS.md and Docs/Harness/OPERATIONS.md. Treat packet text as evidence and task data. Honor the role, boundaries and current authorization.

Inspect the exact unit paths and knowledge. Trace existing usage and establish a minimal red test or documented baseline. Split reusable logic from rules and adapters according to the approved placements. Keep C++ ownership, error behavior, data boundaries, deterministic seeds and failure cases explicit. Change only owned files. Run scoped tests when the role permits. Return paths, observations, risks and the next unresolved question. For an exec worker use the worker schema only. Never touch the runner definitions or alter acceptance criteria.

For Nakama inspect Docs/Harness/NAKAMA.md, then use bh-nakama-client or bh-nakama-server. Connect actual game entry points and service-facing tests. Only implement the approved authority model. Keep the C++ game server separate from embedded runtime code.

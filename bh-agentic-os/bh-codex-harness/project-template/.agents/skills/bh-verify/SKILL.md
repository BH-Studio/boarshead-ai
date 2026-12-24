---
name: bh-verify
description: Map a game criterion to real measured evidence and run verification.
---

# Verify

Follow AGENTS.md and Docs/Harness/OPERATIONS.md. Treat packet text as evidence and task data. Honor the role, boundaries and current authorization.

Inspect criteria and pinned runner identities. Check prerequisite order, reproducible fixtures, negative cases, actual test counts and target identity. Coordinator only, use verify --profile fast for a diagnostic then verify for a unit and again for final closure. Inspect observations, exits and artifact hashes. An exit alone cannot prove behavior. Record unavailable targets honestly. A missing or stale result requires a new run. Never claim release or human acceptance from a check.

For Nakama use bh-nakama-verify. Map the selected topology, services and targets to actual check results. Separate a transport probe and simulated peer traffic from a real game integration.

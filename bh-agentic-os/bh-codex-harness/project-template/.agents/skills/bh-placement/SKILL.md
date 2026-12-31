---
name: bh-placement
description: Classify a proposed capability, validate placement or evaluate a promotion.
---

# Placement

Follow AGENTS.md. Nested sessions use Docs/Harness/WORKER.md. Coordinators use Docs/Harness/OPERATIONS.md.

Run inventory as coordinator or read .bh/modules.json as worker. Find both exact capabilities and analogous callers. Write down what remains unchanged if title policy, UI, SDK and platform are replaced. Match foundation, capability, rules, authority, provider or host. Inspect caller impact, public data shape, dependency direction and existing consumers. Favor reuse, configure and extend before create. Promotion needs two materially different consumers and a regression check. Return any conflict as a proposed change to ChatGPT.

For Nakama use a neutral framework port, online provider, game-specific policy, separate headless authority when selected and a host adapter for composition. Keep vendor types private. Check Docs/Harness/NAKAMA.md before proposing new owners.

If a gameplay abstraction changes ownership or reuse, use [bh-game-programming-patterns](../bh-game-programming-patterns/SKILL.md). Name the simpler option and the failure or measured cost it leaves unresolved. A useful pattern alone cannot justify promotion.

For shared modules use [bh-coordination](../bh-coordination/SKILL.md). The coordinator can pass an approved snapshot to classify with --registry. Check affected consumers and drift before changing an interface. A worker reports a missing dependency in its existing response.

# Gameplay checks by risk

Use only the sections relevant to the approved criterion. The examples are synthetic. Put actual values, scenarios and expected results in the game. Keep binding and acceptance fixtures under producer control.

## Boundaries and generated inputs

Suppose a weapon becomes ready at tick 20 and an accepted hit costs 10 health. Start each trial at 100 health from the same reset state. Send one valid trigger to a guaranteed target.

| Trigger tick | Inputs consumed | Shots accepted | Damage events | Health |
| --- | --- | --- | --- | --- |
| 19 | 1 | 0 | 0 | 100 |
| 20 | 1 | 1 | 1 | 90 |
| 21 | 1 | 1 | 1 | 90 |

For the [installed integer replay adapter](../../../../Docs/Harness/GAMEPLAY.md), a denied trigger still counts as one measured transition with a health delta of zero. An accepted trigger counts as one transition with a delta of −10. Preserve the independent expectation for each field, including damage events.

These are independent trials. Running all three shots in one session might restart the cooldown and change the final expectation. A one-tick delay must fail the middle trial. A broken trigger that never fires must fail both eligible trials.

For generated scenarios, count how often the precondition for **each** assertion occurs. A thousand idle ticks exercise zero shots. Use independently known valid attempts to test firing, so the implementation cannot define its own success population. Require the approved minimum for each case. Save the failing seed, smallest reproducible ordered input sequence and first divergent tick. Check a deliberate defect on an authorized disposable copy and compare with a clean control.

## Ownership and presentation

- **Match lifetime.** Assemble the clock, random streams and subscriptions per match. Avoid mutable process-wide singletons and global event buses. Start two worlds, reset and destroy one, then verify the other's state and callback counts.
- **Authority.** Follow a request through acceptance to its committed effect. A rejected request must leave the protected value unchanged. Retry a committed command with the same identity and check exactly one effect. Release subscriptions on teardown.
- **Presenter.** Use a read-only snapshot for persistent values. On late attachment, display the latest permitted state without replaying transient effects. Compare with headless execution. Hiding or recycling a tracer must leave its simulation projectile active until the rules resolve it.
- **Adapter.** Keep Three.js, browser events and transport objects in the host. Translate controls to game actions. Match input order and tick to the simulation trace, camera pose, visible landmark and HUD in [browser evidence](../../../../Docs/Harness/BROWSER.md). Check movement independently of camera motion. Freeze rendering on a disposable build and require the visual check to fail while the simulation advances.

## Clock, replay and host

- Map devices to actions. Sample held controls per tick, preserve ordered press and release edges, and consume one-shot actions once even when several simulation steps occur within a frame.
- For fixed-step play, advance the simulation on its own clock. Interpolate committed poses in the host. Define how catch-up is bounded and what happens to excess time. A render stall must never silently change an authoritative rule.
- Pin starting state, build, configuration, replay version, seeded random streams and tick-indexed commands. Keep visual randomness independent. Replay with different render schedules. Compare native and WebAssembly results independently against approved expectations. Compare discrete decisions exactly. For continuous values use declared units and tolerances, reject nonfinite values and preserve any stricter approved equivalence.
- In the browser, wait for assets and a rendered frame. Record input, simulation, visible target feedback and HUD separately. A frozen frame should fail a visual check while the simulation advances. Clear held actions on blur. Check pointer reacquisition and restart. A live client resumes from authoritative state after interruption.
- For online play use [the multiplayer matrix](../../bh-nakama-verify/references/EVIDENCE.md) when Nakama is selected. An input replay exercises the rules. Playing recorded snapshots tests presentation and leaves rule execution unverified.

## Performance decisions

Start with the current workload and a measured bottleneck. Preserve a simple comparison implementation where practical.

| Candidate | Smallest discriminating test |
| --- | --- |
| Pool for allocation churn | With capacity one, acquire A, release twice, acquire B, then try C. Reject repeated release, deny C under a fixed limit, reset reused fields and prevent a stale A from releasing B. |
| Spatial partition for expensive queries | Compare with a full scan across cell boundaries, moves and despawns. Check missing, duplicate and equally distant results. |
| Cached derived data with a dirty flag | Compare against recomputation after each mutation, reload and reset. Track revisions per independent reader so one cannot clear another's pending change. |
| Double Buffer for snapshot publication | Start with a copied snapshot. If profiling justifies reuse, specify synchronization, reader release and the policy when both slots are busy. Stall a reader and attempt two publications. Check the busy policy, retained bytes and next complete tick after release. |
| Contiguous storage or an entity component system (ECS) | Compare equal entity populations, updates and removals against the simpler container. Preserve event order and valid handles. |

Record hardware, build, renderer, workload, warm-up, sample count, units and before/after distributions. Separate cold startup from steady frames, simulation ticks from rendering and simulated from rendered players. Report peak memory and growth after repeated restarts. Use project-approved budgets. A faster result with different behavior fails the comparison.

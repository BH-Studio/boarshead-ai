---
name: bh-client-parity
description: Compare native and web game clients using deterministic tick-indexed intent, independently expected motion, exact state and presentation checks.
---

# Compare clients

Read [analog replay](../../../Docs/Harness/PARITY.md). Use [discrete replay](../../../Docs/Harness/GAMEPLAY.md) for integer rules. Keep game semantics, examples, tolerance selection and signed axes under the producer's control.

1. Identify both immutable builds, protocol, content, rules, coordinate convention, seed and reset state. Preserve the same scenario bytes. Give each host a new execution session. Keep expected values in the protected runner.
2. Record the six axes in an agreed order with edges, holds, actor and control epoch. Inspect the actual consumed commands. Compare each run to an independent prediction and to the other runs. Require exact status, bounded vector errors and shortest-arc orientation error. Check adjacent ticks across interruptions.
3. Run deterministic 30, 60 and 144 fps presentation schedules against one 60 Hz clock for version 2. Record the first differing tick, field, pair and residual. Exercise a common incorrect answer and a pair that individually fits the reference but exceeds the pair tolerance. Reject stale resets or absent measurements.
4. Measure physical input, camera projection, HUD and actual frame times separately on the applicable hosts. Preserve both target checks even when adding a paired comparison. Avoid image equality across renderers. Verify meaningful features against independent expected screen positions in the correct units.

---
name: bh-native-playtest
description: Design, run when authorized, or review packaged Windows game checks for visual output, device input, offline launch, focus, recovery and performance.
---

# Verify a native player

Use the [Windows adapter guide](../../../Docs/Harness/WINDOWS.md) and existing [runner rules](../../../Docs/Harness/RUNNERS.md). Only the authorized coordinator runs a binding. Workers never change proofs and reviewers stay read-only.

1. Pin a reviewed test-only bridge and inventory outside implementation paths. Verify the executable, runtime files and content actually used. Require a fresh session and successful teardown. Missing Windows, a GPU or a required device blocks that claim. Prevent external network access and measure attempted connections independently for an offline assertion.
2. Drive only the owned player. Mark each input as normalized, SDL virtual or physical. Correlate the event, normalized intent, consumed tick, authoritative state, camera and first corresponding frame. Save raw observations privately. Verify state, focus, text, visible marker and bar geometry independently.
3. Check startup, menu exclusivity, remap persistence, held-input blur, disconnect, deliberate handover, neutral boundary, release and a new action. Exercise DPI, minimize, restore, display timeout and a failed GPU rebuild. Reject a stale HUD, frozen image or changed inventory in separate controls.
4. Pin load, warm-up, build, driver, resolution and budgets before measuring. Distinguish render time, simulation cost and physical latency. Use [load evidence](../../../Docs/Harness/WINDOWS-METRICS.md). Keep device tests and player judgments separate. Publish all required captures with the existing K13 declaration and list anything unmeasured.

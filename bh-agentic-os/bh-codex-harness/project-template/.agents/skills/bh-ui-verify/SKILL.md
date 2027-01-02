---
name: bh-ui-verify
description: Inspect game UI evidence, accessibility, displayed values, layout, focus, input leakage and settings persistence.
---

# Verify an interface

Follow AGENTS.md. Read-only reviewers inspect existing evidence. Only authorized coordinators use the approved verification workflow. Follow the [UI guide](../../../Docs/Harness/UI.md) for local runner details.

1. Build a criterion-to-observation map. Specify the target, viewport, build, device path, language, scale, initial values, transitions and independent expected results. Require the tested event to occur.
2. Compare the authoritative sample, displayed text, rendered graphics and interaction result independently at the same transition. A bar at 90 and text at 100 is a defect. Recheck on reopening a view and reconnecting.
3. Exercise keyboard traversal, reverse navigation, first focus, pointer activation, back, restored focus and held-input cancellation. Test active menus during gameplay. Verify persistence after a real reload. Distinguish emulated actions from a physical controller.
4. Check bounds and disjoint controls at each approved size. Examine actual captures for occlusion, contrast, focus indicators, readable warnings against bright backgrounds and reliance on color alone. Require visual evidence for canvas content. Flag incomplete accessibility rules for human review.
5. Challenge green results with a known broken state. Confirm the expected label fails and the corrected build passes. Reject invalid or incomplete reports, stale builds and unconfirmed cleanup. Cite case IDs, gaps and pending human judgments in the existing review schema.

For Windows use [native playtesting](../bh-native-playtest/SKILL.md). Compare actual glyphs and pixel locations against independently calculated values. Keep device, virtual pad and normalized action evidence distinct.

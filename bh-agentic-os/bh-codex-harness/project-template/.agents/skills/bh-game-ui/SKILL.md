---
name: bh-game-ui
description: Implement an approved game screen, menu, interactive overlay, HUD or reusable widget from its screen specification.
---

# Game interfaces

Read AGENTS.md and the current unit. Use [the screen brief](../../../Docs/Harness/UI-SPEC.md) to find the approved decisions in Design and Architecture. Stay inside the assigned paths. Missing behavior or a conflict goes back to the producer. Never grant approval.

1. Trace one decision the player makes. Protect the reticle and threat area. Prioritize critical warnings, immediate action feedback and persistent status before decoration. Show a failed, loading, empty and recovered state where they can occur.
2. Separate the committed snapshot from presentation. Bind a new view to the current value before subscribing to updates. Unsubscribe on detach. Do not replay one-shot damage feedback on reattachment. Only simulation or the authorized server decides damage. Handle delayed responses and stale revisions.
3. Use existing theme tokens and components. Keep meaning consistent across text, shape and color. Measure text expansion, smallest target, safe insets and zoom against the approved matrix. Support reduced motion and retain a readable static cue. Provide meaningful names and values for controls.
4. On the web, prefer native HTML controls for interaction, anchored graphics for spatial cues and an equivalent accessible status where appropriate. Keep render APIs, screen coordinates, storage and browser events outside portable game logic. Avoid DOM reconstruction on every frame. Update changed fields and batch geometry reads.
5. For focus, capture or remapping consult [bh-input-systems](../bh-input-systems/SKILL.md). For every changed component identify the [proof](../bh-ui-verify/SKILL.md) for its visible value and behavior separately. Report checks and limitations within the existing worker schema. Leave protected checks unchanged.

For Windows follow [native rendering](../bh-native-rendering/SKILL.md). Use drawable pixels and the approved text scale. Check the actual glyphs and separate setpoint, cleared, stopped and rearward cues. Keep accessible state and focus observable outside the draw list.

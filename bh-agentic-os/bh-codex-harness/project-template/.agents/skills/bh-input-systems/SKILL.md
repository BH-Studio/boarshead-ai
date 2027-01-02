---
name: bh-input-systems
description: Implement or inspect game input ownership, action mapping, remapping, focus, device switching and modal navigation.
---

# Input ownership

Use the approved action table and [screen contract](../../../Docs/Harness/UI-SPEC.md). Check the active role and permitted paths first. Stay read-only during review.

- Map hardware events to named actions at the host boundary. Declare context, binding, repeat policy, dead zone, edge versus hold, device prompt and conflict behavior. Keep device codes out of C++ gameplay decisions.
- Give the top modal exclusive handling of its actions. Clear held movement, fire and pending repeats on ownership change, disconnect, focus loss or pointer-lock loss. Require a fresh press before resuming. Never let the closing key activate a control beneath the dialog. Suppress gameplay input while editing text.
- Record the opener. Focus a safe first control, show its focus ring and provide deterministic neighbors including disabled, hidden and removed widgets. Keep Tab and reverse Tab in the active modal. Back closes one layer and restores focus to the opener or a specified fallback. Avoid trapping the player. Respect browser restrictions on pointer capture.
- In multiplayer, keep receiving snapshots while the menu is open. Use the approved local action policy. Opening a menu grants no authority over the match clock.
- Test keyboard, mouse, supported controller paths and touch separately. Offer an alternative to drag, chords, timed presses and long holds when required. Validate persisted mappings, conflicts, reset, unavailable devices and corrupted preference recovery. Do not silently replace a binding.
- Report the exact physical or simulated device path and any untested hardware. See [verification](../bh-ui-verify/SKILL.md).

For SDL3 use mapped gamepads by connection ID, close removed handles, deduplicate mapped events and require deliberate handover. Process relative motion once per fixed input interval. Test radial dead zones, trigger subtraction, rapid taps, mixed devices and neutral plus fresh Resume. Use [native checks](../../../Docs/Harness/WINDOWS.md).

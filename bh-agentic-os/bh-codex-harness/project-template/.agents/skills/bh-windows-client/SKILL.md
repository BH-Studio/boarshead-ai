---
name: bh-windows-client
description: Plan, implement or review a scoped native Windows game client with SDL3, a local session, desktop controls, CMake and packaged runtime content.
---

# Windows client

Use AGENTS.md and the assigned unit. Keep a review read-only. Inspect the platform decision, dependency pins, session API and protected checks before editing. A native console target alone has no graphical requirement.

1. Keep simulation, action semantics, sessions and approved scene data portable. Build the approved desktop host as a separate CMake target. Give that target private SDL, compiler, platform definitions, shaders and runtime packaging. Reconfigure web and headless consumers independently after a shared build edit. Reject a web dependency on Windows headers or an offline requirement for a service.
2. In an x64 developer environment identify the actual compiler, linker, SDK, Ninja, generator, imported library paths and active configuration. Use reviewed presets and an empty staging path. Test CTest with no-tests-as-error. Verify DLLs, fonts and redistribution rights. Start the installed player away from the source tree. Hand off a content inventory and a known-good rollback set. Avoid machine-global environment edits.
3. On the main thread own window, device and event lifetimes. Drive a fixed input clock alongside the simulation clock. Flush queued relative motion on blur. Freeze only the offline world, discard paused wall time, preserve committed motion and rearm controls deliberately. See [input ownership](../bh-input-systems/SKILL.md).
4. Scope preferences to the test profile. Validate version and bindings before atomic replacement. Preview a mode with a bounded revert timer. Recover to last-good windowed mode after interruption. Release capture, cancel rumble, unsubscribe, close handles, drain valid GPU work and destroy resources in dependency order.
5. Use [native rendering](../bh-native-rendering/SKILL.md) and [playtesting](../bh-native-playtest/SKILL.md). Record the real adapter, failure path and missing evidence. A shared capability needs a separate approved delivery through [coordination](../bh-coordination/SKILL.md).

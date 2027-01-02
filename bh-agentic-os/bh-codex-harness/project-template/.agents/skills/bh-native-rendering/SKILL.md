---
name: bh-native-rendering
description: Implement or review an SDL3 GPU renderer on Direct3D 12, HLSL and DXIL builds, coordinate transforms, HUD composition and device recovery.
---

# Native graphics

Follow the approved renderer and asset subset. Preserve the host boundary. A reviewer only inspects code and proof.

- Request the approved backend explicitly. Check the driver returned by SDL, shader format, actual adapter, feature support and validation messages. Diagnose a failed creation with adapter and driver details. A different backend requires its own shaders, checks and decision.
- Compile each HLSL entry point at build time with a reviewed DXC, target profile and include set. Rebuild on source, include or compiler changes. Match vertex formats, uniform layout, sampler/resource counts and SDL binding spaces. For DXIL use vertex textures and samplers in space0, uniforms in space1, fragment textures and samplers in space2, uniforms in space3. Verify actual shader creation and pipeline use. Preserve diagnostics with the matching build.
- Verify the inventory, limits, indices and geometry subset before upload. Test an asymmetric point through local, world, view, clip and drawable coordinates independently. Apply asset transforms once. Compare handedness, winding, depth, occlusion, color space and UI scale separately. Never infer contact permissions or collision from a draw list.
- Draw world, eligible objects and HUD using one matching camera sample. Check drawable dimensions on resize and DPI changes. Handle a successful acquisition with no texture by ending the command buffer correctly, avoiding a draw, and continuing event processing. Track transfer ownership through submission and fence completion.
- Suspend flight on device loss, retain CPU-side state, invalidate stale handles and use the approved bounded rebuild or diagnostic exit. Test failed recovery. Separate render-target readback, a presented frame and a measured physical display. See [native evidence](../../../Docs/Harness/WINDOWS.md).

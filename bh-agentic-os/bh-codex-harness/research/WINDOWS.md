# Windows client skill review

January 1, 2027 · BH Codex Harness 1.6.1.5

The search covered skills.sh listings for SDL3, SDL GPU, Direct3D 12, MSVC, CMake, shader stages, analog input, deterministic replay, cameras and performance. No listing reviewed covered the complete SDL3 GPU path with build identity, controlled input, independent frame checks and the studio's approval process. The distribution uses original studio instructions and code. No marketplace installer runs and no third-party skill files or dependencies were imported from these pages.

| Listing reviewed | Decision |
| --- | --- |
| [VsDevShell](https://www.skills.sh/awakecoding/vsdevshell/vsdevshell) | Apply its developer environment lesson to [Windows setup](../workstation/README.md). Use the selected Visual Studio instance and check the compiler with a real build. Avoid an extra shell wrapper. |
| [Modern C++](https://www.skills.sh/ericrisco/rsc-harness/cpp) | Keep the existing C++ review guidance. Use target-specific dependencies and scoped resource lifetimes. Each project decides which C++ standard it can support. |
| [DirectXTK12 usage](https://www.skills.sh/microsoft/directxtk12/directxtk12-usage) | Reference for a direct D3D12 design. Installing the kit would add a second graphics abstraction to an SDL GPU client. Leave it out. |
| [Shader programming](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/shader-programming) | Apply coordinate and interpolation checks to [native rendering](../project-template/.agents/skills/bh-native-rendering/SKILL.md). Derive DXIL layout from SDL documentation. |
| [Input systems](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/input-systems) | Retain named actions, separate edges and held state. Extend [the existing skill](../project-template/.agents/skills/bh-input-systems/SKILL.md) with connection and control ownership. Leave engine APIs outside the game rules. |
| [Gameplay recording and replay](https://www.skills.sh/testland/qa/gameplay-recording-replay) | Preserve short reproducible input traces and seeds. Add first divergence, independent oracles and explicit session binding in [client parity](../project-template/.agents/skills/bh-client-parity/SKILL.md). |
| [Camera systems](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/camera-systems) and [Game feel](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/game-feel) | Keep camera cues and reduced motion separate from the physical pose. Use a known world point to challenge camera errors. |
| [Performance optimization](https://www.skills.sh/gamedev-skills/awesome-gamedev-agent-skills/performance-optimization) | Pin workload, repeat the route and compare measured limits. Preserve load and stress as separate results. |

## Primary implementation references

- [CMake presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html), [vcpkg manifest](https://learn.microsoft.com/en-us/vcpkg/concepts/manifest-mode) and [the selected registry baseline](https://github.com/microsoft/vcpkg/tree/b16320d6606c9262dfa04b051be7fa16ebefd4ec). The lab versions exercise workstation setup. Game dependency versions and redistribution rights need their own review.
- [SDL GPU overview](https://wiki.libsdl.org/SDL3/CategoryGPU), [shader layout](https://wiki.libsdl.org/SDL3/SDL_CreateGPUShader), [actual backend](https://wiki.libsdl.org/SDL3/SDL_GetGPUDeviceDriver), [acquiring a drawable](https://wiki.libsdl.org/SDL3/SDL_WaitAndAcquireGPUSwapchainTexture) and [SDL text rendering](https://wiki.libsdl.org/SDL3_ttf/TTF_CreateGPUTextEngine). The example uses a geometric HUD, with SDL_ttf exercised separately during setup.
- [DXC](https://github.com/microsoft/DirectXShaderCompiler), [virtual input](https://wiki.libsdl.org/SDL3/SDL_AttachVirtualJoystick) and [mapped gamepads](https://wiki.libsdl.org/SDL3/CategoryGamepad). Check the actual versions and backend at runtime. The virtual device exercise leaves physical qualification open.

## Placement

The new [host](../project-template/.agents/skills/bh-windows-client/SKILL.md) and [playtest](../project-template/.agents/skills/bh-native-playtest/SKILL.md) skills join rendering and parity. All four load on demand. Keep scenarios, asset loaders, shipping renderers and their test bridges in the consuming project. Share verified reusable code through existing coordination rules. The standalone [Windows lab](../examples/windows/README.md) stays out of every installed overlay.

# Start a new chat · BH Scene Pipeline

Copy the following block into a new chat with GitHub access to the studio repository.

```text
Implement BH Scene Pipeline v0.1.0 in the BH-Studio/boarshead-ai repository.
Use the existing top-level bh-scene-pipeline/ folder. Read its README.md,
ROADMAP.md and PILOT.md on the current main branch before editing. Check
the working tree for newer work and preserve it. Treat these files as the
project brief. Proceed with working code, tests and documentation in this chat.

The studio builds engine-free C++ games with a Three.js browser client and
a headless authoritative simulation. We have a substantial Unreal library and
want to keep using its editor tools for detailed world building. Blender
prepares individual models. Preserve a direct Unreal export route and a
Blender-only route. The tools must also work without Codex or MCP.

Build the docking bay in PILOT.md. Implement a versioned portable scene
format, an offline exporter/validator CLI, an original synthetic fixture,
a real Blender background Python adapter and an Unreal Editor adapter using
supported editor APIs. Implement the Three.js preview and a headless C++17
reader. Verify both against independent expectations, including the single
marker edit, collision hit and miss, repeated geometry and visible orientation.
Detect the deliberate defects and report unsupported features explicitly.

Keep changes inside bh-scene-pipeline/. Give this project its own tests,
dependency versions and build instructions. Preserve the BH Codex Harness,
its installer, K13 and the multiplayer roadmap. Describe how a game could
verify a pinned scene with the existing harness. Keep studio assets, private
game code, credentials, local paths and private captures out of the public repo.

Use available tools to run the pilot. If Unreal or Blender is unavailable,
still implement the adapters and their smoke tests. Run all independent checks,
identify which paths remain unverified and supply the exact Windows commands
or editor steps to complete them. Synthetic data cannot verify an editor.
Check current official API documentation for the target tool versions.

Update the project README and roadmap with actual results and open items.
Save the implementation to the repository, verify the saved changes, and
return the commit or pull request link, concise test results and the next
decision. Do not declare a production release or advance beyond the pilot.
```

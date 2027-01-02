# Windows client qualification · 1.6.1.5

Use this alongside the [Windows harness regression](WINDOWS-1.4.1.md). A green distribution test does not establish runtime rendering, hardware performance or gameplay acceptance. On a new host record commit, OS, CPU, GPU, driver, refresh, active display, compiler, input path and power profile. Keep evidence private.

| Stage | Repeatable procedure | Evidence required |
| --- | --- | --- |
| WIN-0 | Run [workstation preview and provisioning](../workstation/README.md#windows-client-tools). Repeat to check reuse. Exercise a missing tool, wrong prefix and incompatible SDL. | Report selected paths, actual DLL versions, shader digest and unresolved items. Run the offline workstation checks separately. |
| WIN-1 | Install to a disposable checkout. Compare Client/Native, shader-only, portable C++ and server-only unit hints with the installed skills. | Unit-specific routing, review of the whole candidate, unchanged permissions and native/web targets. |
| WIN-2 | Build the [Windows lab](../examples/windows/README.md) from the x64 shell. Run the CTest control, stage the package and review the four members. Rebuild with a deliberate shader syntax error in a scratch copy. | Release build, DXIL, inventory, failed bad build and fresh clean build. |
| WIN-3 | Run the scripted lab. Inspect the backend, session, three frames and marker trajectory. Replace frame 2 with frame 1 in an isolated copy and rerun the evaluator. | The clean control passes. The changed copy fails landmark-2 despite correct state. |
| WIN-4 | Use the SDL virtual pad trial and the input clock control. Physically test keyboard/mouse, Xbox-style pad and DualSense over available USB/Bluetooth paths. Repeat blur, held disconnect, neutral, Resume and release. | Record physical paths individually. Verify a fresh press with no inherited thrust or Brake. A held action blocks acceptance. |
| WIN-5 | Bind [protocol 2](../project-template/Docs/Harness/PARITY.md) to both approved builds. Use identical six-axis commands and schedules. Change a sign in both disposable builds. | Both must fail the independent expectation. Identify the earliest mismatched tick. Verify the clean pair and preserve individual checks. |
| WIN-6 | In the actual game compare label, focus, bar, clear versus zero, drift marker and current state. Freeze an image and separately change only the label. | Both defects must be detected. Run the approved resolution and text-scale matrix, including remap, muted audio and reduced motion. |
| WIN-7 | Run [hardware profiles](../project-template/Docs/Harness/WINDOWS-METRICS.md). Repeat with a deliberately low budget. Exercise display timeout, missing drawable and controlled rebuild failure. | Separate per-load percentiles, stalls and misses. Distinguish external video from submit timing. Require an actionable bounded failure and clean process exit. |
| WIN-8 | Verify the package before and after launch. Deny external networking and observe attempts across startup, restart and shutdown. Swap a shader, remove a runtime and restore the prior package. | No connection attempts in the clean run. Both altered packages rejected. Known-good set launches offline again. |
| WIN-9 | Run release verification, discovery, Windows checks, upgrade and rollback. Review the [manual source](../manual/README.md) and [current results](../review/VERIFICATION.md). | Preserve exact installed settings and catalog. Record missing capabilities explicitly and do not accept the client from lab evidence. |

## Evidence boundary

The portable suite includes mock provisioning, intentional image and input failures, measured report checks, synthetic timing data and parity callbacks. The example player is an independent proof of the bridge design. It contains neither a game's scene parser nor its full UI. Use the title's own W01–W10 cases for application checks. Require separate H01/H02 player observations, including device order and recovery mistakes, when specified in the game design. Never convert missing hardware checks into fixture passes.

## Applying the harness to ER-LoM W1

Use the [approved S20 design](https://github.com/BH-Studio/ER-LoM-Docs/blob/main/Design/Systems/Windows-Client/README.md) and [title validation plan](https://github.com/BH-Studio/ER-LoM-Docs/blob/main/Design/Systems/Windows-Client/Validation.md) for scope, exact tolerances and prerequisites. The following crosswalk connects each design case to supporting harness work. The title supplies the builds, bindings, controls and protected expectations. No row records a game result.

| W1 case | Harness support | What the game still needs to demonstrate |
| --- | --- | --- |
| W01 | WIN-0, 2, 8 | Verify the loaded backend, installed content and runtime, launch twice without credentials and observe network attempts independently through exit. |
| W02 | WIN-2, 3, 8 | Use the asymmetric bay, module D and a separately predicted panel projection. The example lab has different geometry and coordinates. Reject a stale or mirrored asset. |
| W03 | WIN-3, 7 | Exercise real drawable and DPI changes, a 15-second revert, no surface and one failed device rebuild. Preserve a diagnostic and bounded exit or recovery. |
| W04 | WIN-4, 5 | Bind the actual flight build. Drive all signs, inverted pose, mixed input and cancellations. Compare consumed commands and motion at all three rates. |
| W05 | WIN-3, 5, 6 | Check the independent coast and yaw solution at ticks 60 and 120, the gate crossing at 2.5 s and the rendered AFT cue. |
| W06 | WIN-5, 6 | Distinguish retained, zero and cleared speed on screen. Verify the 90 m full stop and remaining 30 m/s after the specified cutoff. Check boost independently. |
| W07 | WIN-4, 5 | Check actual pointer capture, focus and disconnect events through pause and recovery. Watch both clocks, held input, accumulated momentum and the first fresh command. |
| W08 | WIN-4, 6, 8 | Complete the settings flow with each device family. Test invalid preferences, required bindings, restart, reset, focus and duplicate events. |
| W09 | WIN-3, 6 | Check all six resolution and text-scale combinations, motion settings, contrast and deliberate stale output using the game’s HUD. |
| W10 | WIN-7 | Supply calibrated timing, approved budgets and the pinned candidate, machine and repeated workloads. Preserve a separate stress result. |
| H01, H02 | WIN-9 evidence review | Record counterbalanced pilot observations, comfort, recovery errors and unassisted use. Keep the producer decision separate from the automated results. |

Keep the browser delivery order and offline scope in the approved records. The design approval alone grants no authorization to implement a game milestone or change a framework repository.

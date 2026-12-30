# BH Codex Harness 1.5.0 validation plan

Exercise each track independently. Use fresh output paths outside the repository, a clean Git checkout and temporary projects. No credentials, paid model calls, personal game repositories, live services or publication of private captures are required. Preserve both clean and deliberately failing controls. Count a seeded failure only when the specific wrong outcome is observed.

## Run order

From the distribution directory run the [quick start](../QUICKSTART.md) verification commands. Use the pinned vendor copy in the full studio clone. On Windows run the [workstation validator](WINDOWS-1.4.1.md) with both browser exercises. The compiler and CPU timing exercises are separate. For the pilot commands below, assign a fresh private path to each variable as shown in the linked guides.

| ID | Procedure | Required result |
| --- | --- | --- |
| V1 | Run the release verifier, all tests and [upgrade rehearsal](upgrade_check.py). Repeat selected rollback and input checks with Git CRLF conversion. | Preserve every prior test. Reject unsafe reports. Validate the previous package after upgrade. Restore all files outside private state and Git byte for byte. |
| V2 | Run [native and Wasm parity](../examples/parity/README.md) twice per clean target and once for the mutant. | Independent oracle agrees with initial state, input masks, actual ticks and intermediate and final states. Repeats agree. The changed cooldown misses only the final boundary. Reject reused sessions, incomplete cleanup and a clock without exact stepping. |
| V3 | Run [browser evidence](../examples/playtest/README.md) and [flight controls](../examples/flight/README.md) in pinned Chromium. | Clean and repeat pass. Release thrust on blur. Lock, release, reacquire and release the pointer. Catch stuck thrust, reversed roll and frozen marker separately. Confirm session, frame and trace hashes after closure. |
| V4 | Run the [target lab](../examples/targets/README.md) and test_targets.py. | Exact Unity and Unreal case inventories, named failures and six-axis controls. Incomplete, skipped, duplicated or inconsistent reports cannot pass. A stale session stops repair and edited final reports prevent return. |
| V5 | Use the same lab to exercise server state with two, five and twenty simulated peers. Check four peers separately in the regression suite. | Correlate one shot, authoritative damage and remote observation. Reconnect and retry the same command. A session-keyed deduplication bug causes double damage and fails the check. |
| V6 | Run isolated load, delayed delivery and clean repeats. Run [native timing](../examples/parity/timing.py) on a named CPU. | Recompute nearest-rank percentiles after warm-up. Measure divergence and recovery, detect an exceeded limit, verify a clean repeat and reject unsupported GPU claims. The measured native p95 must pass the normal limit and fail the tighter one. |
| V7 | Review the [manual](../BH-Codex-Harness-Manual.pdf), [installed API](../project-template/Docs/Harness/TARGETS.md), Project instructions, references and version pins. | Verify links, distribution inventory and stable K13. Confirm no changes to normal chat startup or the frozen study. |

## Promotion boundary

Validate the software when its declared fixtures and mandatory platform checks pass. Report missing dependencies by host. Keep production targets open until an authorized adapter independently verifies a known-bad and corrected build on the named platform. Require separate editor, packaged player, physical input, renderer and provider evidence. Use isolated test accounts and a disposable server for any future live multiplayer test. Never promote a relay, generated report or headless client to a rendered gameplay pass.

See the [release record](../review/VERIFICATION.md) for executions and limits.

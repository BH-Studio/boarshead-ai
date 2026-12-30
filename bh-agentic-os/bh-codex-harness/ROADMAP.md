# BH Codex Harness roadmap

**Current release · [1.5.1](CHANGELOG.md) · Updated December 29, 2026**

**Current status** — 1.5.1 adds [supervised development server checks](evaluations/NAKAMA-1.5.1.md) to the [cross-target checks](evaluations/TARGETS-1.5.md). See the [release record](review/VERIFICATION.md) for tested builds and limitations. The [live token study](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) remains paused independently.

**Next work** — Select a disposable game build with one approved scenario. Measure a known-bad and corrected version on each available target, then verify one authoritative match on an isolated server. Preserve producer control of any live test. Prioritize a portable client and server before broader engine coverage.

| Stage | Scope | Evidence needed to advance |
| --- | --- | --- |
| 1.2.1 · Released | Installation preflight and usage metering | Live token study deferred. Frozen kit retained. |
| 1.3.0 · Released | Engineering quality and a Three.js playtest pilot | Synthetic controls passed. Real-game validation and comparative costs remain open. |
| 1.4.0 · Released | Security assurance and evidence integrity | Local policy, evidence and cancellation controls exercised. Windows follow-up in 1.4.1. |
| 1.4.1 · Released | CRLF-safe rollback rehearsal, local readiness and repeatable Windows validation | Recheck host capabilities after toolchain or permission changes. Keep game and live-service claims separate. |
| 1.5.0 · Released | Portable simulation, engine builds, multiplayer and performance | Demonstrate each claimed behavior on the named build and target |
| 1.5.1 · Released | Optional Nakama LAN validation and account cleanup | Qualify the intended LAN and verify game authority separately |

The producer decides which pilots to promote. The confirmed relay is the only new step that creates test accounts. No hosted scan or purchase is assumed. See the [quick start](QUICKSTART.md) for what ships today.

## What the Genex review changed

The first browser experiment moved from 1.5 to 1.3. Keep BH responsible for planning, verification, independent review and human acceptance. Borrow Genex's approach to driving a running game and recording the results. Keep its desktop UI, agent loop, providers and room service outside the harness.

The December 29 review, *Automated playtesting for BH*, compared [Genex Desktop 0.2.18](https://github.com/genex-games/genex-desktop/tree/6ea8aef128eb229c178b625b153f3914f67e0484) with [BH 1.2.1](https://github.com/BH-Studio/boarshead-ai/tree/cbbf0cad3995c5a06b00db05c300f58072670293/bh-agentic-os/bh-codex-harness). The browser experiment and evidence checks on pages 6–7 inform the delivery plan on page 15.

| Observed in the disposable lab | Roadmap decision |
| --- | --- |
| Playwright drove a real Three.js scene in Chromium with software WebGL. Two clean runs passed, all three seeded defects failed and one dependent check was blocked. A separate two-unit run reached REVIEW with zero model calls. | Start with the existing K13 check and a pinned local runner. Keep the browser fixture as a separate regression suite. |
| The frozen-render case changed simulation state while the pixels stayed still. | Observe input, simulation and visible output independently. A loaded page or advancing clock alone cannot prove gameplay. |
| Replacing a final PNG still allowed re-export. Changing listed stdout stopped it. The separate fixture auditor caught the PNG swap. | In 1.3, use saved frames for diagnosis only. Require 1.4 evidence checks before stored images can support acceptance. |

The lab used a synthetic scene. Native protocol tests used a fake game. Unity and Unreal checks used simulations. No production build, live editor, Nakama service or hardware performance result was established.

## Deferred measurement · Studio workstation

The last reported live attempt yielded 0 of 9 comparable trials and unknown usage. Simulated trials exercised the driver. No budget carries forward. If the producer resumes the study, obtain a fresh budget and use 1.2.1 setup with the **frozen 1.2.0 workload**. Preserve the kit, model, effort, order, verification rules and original failure record. Complete three cooldown, three two-module pricing and three multiplayer scoring trials. Keep any authorized installation probe separate. Do not add playtesting to these nine trials.

Report per-workload medians and ranges, worker and advisory usage, failed attempts, repairs, elapsed time and review outcomes. Count input plus output once. Retain unknowns. The benchmark ends before human acceptance. Report tokens per accepted unit only for separately accepted work. Keep local execution time and provider charges separate from raw tokens.

For a future cost comparison, run a separate series on isolated checkouts. Hold task, model, effort, checks and scoring fixed except for the change being evaluated. Blind the reviewer to seeded defects. Include a clean control, repeat close calls and record inconclusive results. Compare confirmed defects, escapes, false alarms, interventions, time and [token usage](project-template/Docs/Harness/USAGE.md). Agree on a budget and minimum useful improvement before each trial.

## 1.3.0 · Engineering quality and Three.js pilot

**Delivered**

1. [Read-only test planning](project-template/Docs/Harness/QUALITY.md) maps K13 criteria to units, prerequisites and required measurements. It raises risk and boundary questions locally. No new role or model session is required.
2. [Verification](project-template/.agents/skills/bh-verify/SKILL.md) and [review](project-template/.agents/skills/bh-review/SKILL.md) now separate specification compliance and implementation quality. The existing reviewer seeks the smallest wrong outcome that could survive the tests.
3. The [optional Three.js and WebAssembly pilot](examples/playtest/README.md) reproduces the cooldown error missed by ticks 9 and 11, catches a frozen frame and stuck movement, repeats clean controls and completes a separate synthetic run through REVIEW. A standalone auditor rejects replaced and deleted frames. It has no production approval authority.

**Field validation still open** — Reproduce one approved game-specific scenario on a known-bad and corrected build. Pin the scenario, expected results, browser, dependencies and executable. Measure false alarms and elapsed time. Have a reviewer independently reproduce the outcome. Evidence for real builds and comparative model quality cannot be inferred from this lab.

## 1.4.0 · Security assurance and evidence integrity

**Delivered** — See the [validation plan](evaluations/SECURITY-1.4.md) and [results](review/VERIFICATION.md).

| Area | Available now | Remaining work |
| --- | --- | --- |
| [Game security](project-template/Docs/Harness/SECURITY.md) | Protected threat model and policy, risk routing and approved assertions. The SQLite exercise denies a cross-account write and preserves one grant after retries. | Independently verify the actual client, server and concurrent transactions in a disposable game environment. |
| Local analysis | Narrow checks for Python, secret patterns, exact dependency pins and simple container declarations. Redacted rule IDs and fresh retest evidence. | Use a separately authorized specialist or scanner for broader coverage, dependency advisories or review of a release. |
| [Collection](project-template/Docs/Harness/EVIDENCE.md) | A preapproved file list, target and build are tied to the plan, candidate and fresh run. The coordinator detects substituted or missing frames. | Verify the build loader, assertions and scenario controls independently per target. A hash cannot authenticate the host. |
| Review and return | Recheck original files at review, export and acceptance. Keep raw captures private and export numbered references and digests. | Older receipts remain historical. Human observations and independent reproduction are still required where applicable. |
| [Process control](project-template/Docs/Harness/RUNNERS.md) | Temporary profiles, restricted environment, process ownership, startup and run deadlines, cancellation and cleanup markers. | Repeat for each real adapter. Enforce actual network restrictions outside the process. |

## 1.4.1 · Windows release validation

Use the [operator procedure](evaluations/WINDOWS-1.4.1.md) when qualifying a Windows host. Keep the previous 113 cases identifiable. Exercise PowerShell forwarding, the four loopback Nakama cases, signed-off input bytes, symlinks, hard links, junctions, controlled process-tree termination, twenty cleanup cycles and an upgrade from 1.4.0. Capture a fresh report for the exact host and revision. The validation utility is outside the game overlay. It has no per-chat cost.

## 1.5.0 · Cross-target validation

| Delivered | Qualification still required |
| --- | --- |
| [C++ and Wasm](examples/parity/README.md) exact replay, mutation detection and CPU timing | Integrate a game-owned host and scenario with the real build chain. |
| [Three.js flight](examples/flight/README.md) focus, pointer lock, thrust and full roll checks | Check an unmodified client, operating-system input and named hardware. |
| [Engine converters](project-template/Docs/Harness/TARGETS.md) and six-axis assertions | Verify actual Unity Play Mode, player, Unreal Automation, PIE and packaged runs independently. |
| [Peer and recovery controls](examples/targets/README.md) for a simulated exchange and virtual snapshot delay | Repeat against a disposable Nakama integration. Capture server-side outcomes and separately count rendered clients. Set game-specific budgets before measuring real load. |

## 1.5.1 · Development server validation

The [LAN workflow](project-template/Docs/Harness/NAKAMA-LAN.md) verifies health and a real two-client relay when the operator explicitly enables it. Keep addresses and credentials local. Require reconnect, identification of duplicate deliveries, cleanup and original evidence hashes. The next game-specific milestone still needs a controlled authoritative host, independent clients, retry-safe state changes and observable gameplay.

### Field qualification criteria

**Goal** — Reuse the scenario where behavior is common. Require separate evidence for every target. Advance each track only when its prerequisites are available.

Each adapter must identify the build, claim a fresh session and declare which inputs, clock controls, state and captures it supports. Record which path actually ran. A simulated action cannot prove a physical key binding, and an editor pass cannot certify a packaged build. End every run with verified cleanup.

| Order | Target | Minimum demonstration |
| --- | --- | --- |
| 1 | Native C++ and WebAssembly | Adapt the [Genex play protocol](https://github.com/genex-games/genex-desktop/blob/6ea8aef128eb229c178b625b153f3914f67e0484/src/shared/play-protocol.ts) behind a test-only host. Negotiate build and capabilities. Replay identical seeds and tick-indexed inputs. Compare initial state, consumed inputs, actual ticks and canonical final state. Refuse wall-clock fallback for exact replay. |
| 2 | Three.js client | Test real focus loss, pointer lock, release and reacquisition in an unmodified client. For roll, check full orientation, direction and a visible asymmetric reference. Separate instrumented runs from real input and hardware performance claims. |
| 3 | Unity | Start with isolated Play Mode tests. Validate exact NUnit cases and convert to BH observations or JUnit. Reject skipped or inconclusive cases. Test a built player independently. Add a narrow Pipeline bridge only for live editor needs. Preserve existing projects and package versions. |
| 4 | Unreal Engine | Run Automation tests and validate exported results. In Play In Editor, verify all six flight axes, actual HUD clicks and active quality settings. Account for elapsed simulation time, warp and respawn. Use Gauntlet for separate packaged or multi-process evidence. |
| 5 | [Nakama and game authority](project-template/Docs/Harness/NAKAMA.md) | Start with two isolated identities in one match. Correlate one shot, remote observation and one authoritative damage event. Test reconnect and duplicate commands. Progress to 4–5 squad peers, then 20-player PvP. Report real, simulated and rendered clients separately. A relay check alone cannot establish game authority. |

**Performance and recovery** — Run load and network impairment separately. Record build, hardware, actual renderer, quality, seed, workload, warm-up, latency, frame and tick percentiles, memory, divergence and recovery. Inject controlled delay, jitter or loss and repeat clean. A deliberately exceeded limit must fail on named hardware. Software rendering cannot establish GPU performance.

**Promotion test** — A known behavior change and performance violation stop their respective checks. Corrected controls pass. Keep unavailable targets visible. Expand mutation tests beyond the cooldown pilot and evaluate agents separately with versioned tasks, fixed outcomes and a tool such as Promptfoo where useful. Compare quality with 1.2. Add a token comparison only after the separate study resumes.

## What runs when

| Trigger | Work and cost policy |
| --- | --- |
| Installation or upgrade | CLI, login, catalog and effort checks stay here. Only an explicitly authorized probe uses a model. No new chat startup checks or background service. |
| Affected unit and final verification | Run selected local checks on the named build. Verify target capabilities only when used. Rerun every approved check at final closure. Deterministic playtests require no model calls. |
| Integration or release milestone | Schedule engine builds, multi-client loads, soak tests, broad scans and mutation suites separately. Set machine-time and workload limits in advance. |
| Explicit investigation | Give an optional AI reviewer a specific question, a short timeline and selected frames. Charge usage to the approved budget. Treat the result as advisory. Convert reproducible findings into reviewed regression cases. |

## Ownership and release discipline

- Keep the coordinator, evidence rules and portable fixtures in BH. Protect game-specific scenarios, converters and adapters under the game's `Tools/Tests/Play/` or equivalent. Keep test controls out of public builds. Follow [ownership and promotion rules](architecture/BOUNDARIES.md) before sharing an adapter across games.
- Version the scenario format. Accept known data-only actions. Keep K13 and `BH_RESULT` compatible unless a mandatory change needs an explicit migration. Check source licenses and notices before copying upstream material.
- Preserve one writer, frozen inputs, independent review where required, human judgment of feel and readability, producer acceptance and separate publication. A pilot that misses its quality or cost target stays optional or is removed.
- For each release, update tests, affected contract copies, installer inventory, Project sources, quick start and manual together. Rehearse installation, preservation of local work, upgrade and rollback.

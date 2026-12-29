# BH Codex Harness roadmap

**Current release · [1.2.1](CHANGELOG.md) · Updated December 29, 2026**

**Next decision** — Complete the [Raven baseline](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) before starting 1.3. The last reported live attempt produced **0 of 9 comparable trials**. Usage was unknown. The nine simulated trials tested the driver only.

| Stage | Scope | Evidence needed to advance |
| --- | --- | --- |
| 1.2.1 · Released | Installation preflight and usage metering | Three comparable live runs per workload before 1.3 development |
| 1.3 · Proposed | Engineering quality and a Three.js playtest pilot | Catch missed defects, pass clean controls and measure the added cost |
| 1.4 · Proposed | Security assurance and trustworthy playtest evidence | Reject missing or altered evidence and demonstrate safe cleanup before visual sign-off |
| 1.5 · Proposed | Portable simulation, engine builds, multiplayer and performance | Demonstrate each claimed behavior on the named build and target |

These are proposed scopes. The producer decides which pilots to promote. No release dates, new accounts, hosted scans or purchases are assumed. See the [quick start](QUICKSTART.md) for what ships today.

## What the Genex review changed

Move the first browser experiment forward from 1.5 to 1.3. Keep BH responsible for planning, verification, independent review and human acceptance. Borrow Genex's approach to driving a running game and recording the results. Keep its desktop UI, agent loop, providers and room service outside the harness.

The December 29 review, *Automated playtesting for BH*, compared [Genex Desktop 0.2.18](https://github.com/genex-games/genex-desktop/tree/6ea8aef128eb229c178b625b153f3914f67e0484) with [BH 1.2.1](https://github.com/BH-Studio/boarshead-ai/tree/cbbf0cad3995c5a06b00db05c300f58072670293/bh-agentic-os/bh-codex-harness). The browser experiment and evidence checks on pages 6–7 inform the delivery plan on page 15.

| Observed in the disposable lab | Roadmap decision |
| --- | --- |
| Playwright drove a real Three.js scene in Chromium with software WebGL. Two clean runs passed, all three seeded defects failed and one dependent check was blocked. A separate two-unit run reached REVIEW with zero model calls. | Start with the existing K13 check and a pinned local runner. Keep the browser fixture as a separate regression suite. |
| The frozen-render case changed simulation state while the pixels stayed still. | Observe input, simulation and visible output independently. A loaded page or advancing clock alone cannot prove gameplay. |
| Replacing a final PNG still allowed re-export. Changing listed stdout stopped it. The separate fixture auditor caught the PNG swap. | In 1.3, use saved frames for diagnosis only. Require 1.4 evidence checks before stored images can support acceptance. |

The lab used a synthetic scene. Native protocol tests used a fake game. Unity and Unreal checks used simulations. No production build, live editor, Nakama service or hardware performance result was established.

## Baseline before expanding the harness

Use 1.2.1 setup with the **frozen 1.2.0 workload**. Preserve the kit, model, effort, order, verification rules and original failure record. Complete three cooldown, three two-module pricing and three multiplayer scoring trials. Keep any authorized installation probe separate. Do not add playtesting to these nine trials.

Report per-workload medians and ranges, worker and advisory usage, failed attempts, repairs, elapsed time and review outcomes. Count input plus output once. Retain unknowns. The benchmark ends before human acceptance. Report tokens per accepted unit only for separately accepted work. Keep local execution time and provider charges separate from raw tokens.

For each later pilot, run a separate comparison on isolated checkouts. Hold task, model, effort, checks and scoring fixed except for the change being evaluated. Blind the reviewer to seeded defects. Include a clean control, repeat close calls and record inconclusive results. Compare confirmed defects, escapes, false alarms, interventions, time and [token usage](project-template/Docs/Harness/USAGE.md). Agree on a budget and minimum useful improvement before each trial.

## 1.3 · Engineering quality and Three.js pilot

**Goal** — Catch defects that survive a green test run. Keep the existing review and extend [bh-verify](project-template/.agents/skills/bh-verify/SKILL.md) before adding a role.

1. Use selected Pstack Interrogate questions. Separate specification compliance from implementation quality as in Superpowers. Apply BMAD risk-based test planning and requirement tracing. Load the detailed rubric only for affected units. Drop questions that cost tokens without changing decisions.
2. Keep an optional disposable fixture in the distribution examples. Reproduce the cooldown boundary where ticks 9 and 11 miss a one-tick delay. Verify rejection at tick 9 and acceptance at tick 10. Check movement, input release and an independent frame change. Repeat the clean run and retain the delayed, frozen and stuck-input controls.
3. With producer approval, try **one actual Three.js/WebAssembly scenario** on known-bad and corrected builds. Pin the Playwright runner, browser, dependencies, scenario, expected results and build identity before implementation. Use an ordinary K13 observations check after the build prerequisite. Keep the result small in `BH_RESULT` and the ordered trace and selected frames under `BH_RUN`. Reject contradictory results.
4. Add a regression for replacing or deleting a saved frame after final verification. Record today's behavior and the expected refusal. A separate audit can diagnose this gap while the coordinator still lacks full coverage.

**Promotion test** — A reviewer can reproduce the failure, explain which check the old suite missed and verify the fix without a blocking false alarm on clean controls. Report time and incremental tokens. Keep the pilot diagnostic until a reviewer can detect substituted evidence through the normal BH workflow.

## 1.4 · Security assurance and evidence integrity

**Goal** — Make each security and visual claim traceable to the approved candidate.

| Area | Planned work and proof |
| --- | --- |
| Game security | Approve a concise policy and threat model. Route identity, authorization, persistent rewards, server authority and dependency changes to relevant checks. Demonstrate denied cross-account access, one durable reward under retries, and a failing policy check followed by a verified fix. |
| Local analysis | Run applicable static analysis, dependency, secret and container checks locally. Retain detailed reports privately. Return redacted findings and retest evidence. Evaluate Codex Security, Trail of Bits practices or an optional local reviewer for specific risks. Keep broad scans separately authorized. |
| [Collection](project-template/Tools/BH/runners.py) | Derive the expected files from the approved scenario and binding. Hash the manifest, trace, required images and engine reports in the fresh check directory. Bind them to the run, candidate and target using the receipt's artifact list. Reject missing, unexpected, duplicate, oversize, linked, escaping or stale files before advancing. |
| [Review](project-template/Tools/BH/workflow.py) and [return](project-template/Tools/BH/handoff.py) | Recheck the exact required set and bytes at review, export and acceptance. Refuse a substituted image or shortened manifest. Keep raw captures local and export redacted references. Older receipts cannot establish visual integrity. Hashes detect changes but do not authenticate the host. |
| Process control | Limit environment variables and endpoints. Use isolated copies, explicit session ownership, separate startup, simulation and wall-clock limits, and bounded cleanup. Cancel during a held input. Verify release, restoration of owned settings and shutdown of owned processes. |

**Promotion test** — Valid controls pass. Wrong builds, skipped required cases, missing proof and unsafe cleanup prevent a pass. Distinguish unavailable capabilities (`BLOCKED`), infrastructure faults (`ERROR`) and measured assertion failures (`FAIL`). Identify the target and assertion in failure records. Never send infrastructure faults into automatic gameplay repair. No routine hosted scan or credential exposure.

## 1.5 · Advanced validation across targets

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

**Promotion test** — A known behavior change and performance violation stop their respective checks. Corrected controls pass. Keep unavailable targets visible. Pilot mutation testing on critical logic and evaluate agents separately with versioned tasks, fixed outcomes and a tool such as Promptfoo where useful. Compare quality and cost with 1.2.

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

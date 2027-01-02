# BH Codex Harness roadmap

**Current release · [1.6.1.6](CHANGELOG.md) · Updated January 2, 2027**

## 1.6.1.6 autonomous milestones

One [producer decision](templates/PRODUCER.md#one-milestone-decision) can authorize publishing the handoff and running the matching milestone through independent review and verified completion. See [the coordinator guide](project-template/Docs/Harness/AUTONOMY.md), [usage policy](project-template/Docs/Harness/USAGE.md) and [qualification results](review/VERIFICATION.md). The 1.6.2 multiplayer work stays next.

| Qualification | Evidence to collect |
| --- | --- |
| Disposable remote | One approval, at most one transfer, one verified handoff commit, no implementation push and no duplicate work after interruption. Reject drift and preserve narrower approvals. |
| Input System replay | In a disposable copy, reproduce 75 passing checks followed by review findings. Require an in-scope correction, fresh full receipt and different isolated reviewer. Keep active plans and any publication-only revision unchanged. |
| Flight replay | Exercise the owning framework checkout with its approved request and pins. Verify no consumer change, registry promotion or later milestone. |
| Live qualification | After scripted controls, qualify the actual CLI, account access, sandbox and reviewer isolation on an authorized host. Test a known defect in an approved disposable pilot. Report any outstanding gate separately. |

Track first-pass checks, defects caught, repeated findings, interruption count, elapsed time and raw tokens across five comparable Enhanced runs including failures and pauses. Separate service denials from quality failures. Adjust one setting at a time. A future optimization may restart only the affected units when dependencies justify it. Keep final full verification mandatory.

## Delivered · 1.6.1.5 Windows client development and verification

| Stage | Harness capability |
| --- | --- |
| WIN-0 | Optional workstation discovery, provisioning and compile checks |
| WIN-1 | Route native host, graphics, input, playtest and cross-client work to relevant skills |
| WIN-2 | Ship and gate example with CMake, CTest, SDL GPU, D3D12 and packaged DXIL |
| WIN-3 | Bounded player launch, fresh GPU readbacks and independent marker checks |
| WIN-4 | Input ownership, virtual pad coverage and neutral recovery controls |
| WIN-5 | Six-axis replay, independent expectations and first divergence across clients |
| WIN-6 | Separate HUD pixels, focus, text and simulation observations |
| WIN-7 | Load, latency and stress measurements with a display recovery checklist |
| WIN-8 | Verify staged content and assess independent offline telemetry |
| WIN-9 | Migration, regression checks, manual, prompts and qualification instructions |

The [qualification plan](evaluations/WINDOWS-1.6.1.5.md) identifies what still needs the Windows host or a game build. See [current results](review/VERIFICATION.md). A title retains control of client order, architecture, content, dependencies and approval. No new framework repository, game milestone or provider is implied. Continue with 1.6.2 multiplayer as planned.

## Delivered · 1.6.1.4 project identity and platform checks

- Derive the installation identity from Git and compare with the approved registry. Review recommended and existing targets separately from tool availability and build evidence.
- Check [both sides of a handoff](INSTALLATION.md#check-both-sides-of-a-request) against the release manifest, project settings and module metadata. Use a previewed repair for existing installations and keep the last local rollback available.
- Retain K13 at 1.0.0. Qualify real native and browser builds separately in the owning repositories. The 1.6.2 multiplayer milestone remains in place.

## Delivered · 1.6.1.3 framework ownership and plans

- Discover planned capabilities without creating dependencies, versions or pins. Read existing 1.0.0 and extended 1.1.0 snapshots.
- Check mirror consistency, inspect owner scope and route a planned creation through the existing handoff. Preserve the original snapshot until both sides finish.
- See [operator procedures](project-template/Docs/Harness/REGISTRY.md) and [verification](review/VERIFICATION.md). Next, exercise a real game adoption and measure manual registry reconciliation. The 1.6.2 multiplayer milestone stays in place.

## Delivered · 1.6.1.2 multi-repository coordination

A game can request a portable capability, continue unrelated approved work and verify the returned version without granting either writer access to the other's checkout. Use [one rehearsal](examples/coordination/README.md) before the first private trial. This work leaves the 1.6.2 multiplayer milestone in place.

| Stage | Scope | Acceptance |
| --- | --- | --- |
| MR-0 | [Ownership and session boundaries](architecture/BOUNDARIES.md) | One writer per checkout. Separate design, scope, delivery and integration decisions. A request never authorizes edits. |
| MR-1 | [Framework module registry](project-template/Docs/Harness/REGISTRY.md) | Validate repository roles, module owners, APIs, versions, commits, targets, dependency directions and consumer pins. Surface drift and indirect impact. |
| MR-2 | Discovery and placement | Compare the local catalog and shared snapshot before creation. Route an existing capability to its owner. Keep the two-consumer promotion rule. |
| MR-3 | [Framework Module Request](project-template/Docs/Harness/COORDINATION.md) | Bind the contract, scope and checks to the requester and registry snapshot. Transfer a digest-checked record across isolated worktrees. |
| MR-4 | Delivery and integration | Tie delivery to committed API and evidence. Match a committed consumer pin and integration evidence. Return a receipt or a reason for stopping. Detect stale and conflicting transfers. |
| MR-5 | [Operator workflow](QUICKSTART.md#coordinate-framework-work) | Update Project guidance, on-demand skill, prompts, manual and private GitHub handoff instructions. Keep K13 at 1.0.0. |
| MR-6 | [Qualification](evaluations/COORDINATION-1.6.1.2.md) | Exercise two Git repositories, negative controls, install, upgrade, preservation and rollback. Record [actual results](review/VERIFICATION.md) separately from the live trial. |

**Next private trial.** Register an existing module and compare an actual consumer pin. Request one compatible addition, review the provider's evidence, run a consumer regression and demonstrate rollback to the previous pin. Measure manual transfer effort before adding optional issue synchronization or automated dispatch. Keep registry snapshots and production requests outside this public distribution.

## Delivered · 1.6.1.1 game UI and interaction

| Stage | Delivered | Proof |
| --- | --- | --- |
| UI-0 | [Reference review](research/GAME-UI.md) and the missed stale label case | Independent state, text and visual expectations |
| UI-1 | Uma UI, ownership, accessibility and acceptance guidance in K01, K08, K09 and K12 | Existing K13 Design and Architecture pages |
| UI-2 | Three on-demand skills for UI, input and verification | Unit-scoped prompts and whole-candidate review |
| UI-3 | [Screen and component contract](project-template/Docs/Harness/UI-SPEC.md) | Define theme roles, focus, return path and supported layouts |
| UI-4 | [Playwright UI checks](project-template/Docs/Harness/UI.md) and optional local axe-core | Verify named controls, input, layout, state and captured evidence |
| UI-5 | [Vesper flight exercise](examples/ui/README.md) | Desktop, portrait and ultrawide layouts with synthetic controller navigation |
| UI-6 | [Release checks](evaluations/UI-1.6.1.1.md), [results](review/VERIFICATION.md) and [workstation setup](workstation/README.md) | Six deliberate failures, regression suite, provisioning, upgrade and rollback |

**Next game trial.** Use a real client for one HUD and a settings overlay. Compare the authoritative value, visible number and graphical fill after a hit. With the overlay open, confirm the server keeps updating and local controls stop issuing flight commands. Inspect the first frame after reconnect and the player's ability to recognize critical damage in a bright scene. Include keyboard, physical controller, touch and assistive technology evidence only for tested targets. Keep style and widgets game-owned. Consider a shared BHF-UI module after two independent uses demonstrate common requirements.


## Now · First game trial and 1.6.2 authoritative multiplayer

Pair the [1.6.1.1 UI checks](evaluations/UI-1.6.1.1.md) with the [1.6.1 controls](evaluations/GAMEPLAY-1.6.1.md) on an approved game build. Keep live services, the headless server and client builds independently identified. Follow the 1.6.2 sequence below for the first two-client trial.

## In parallel · Scene authoring and export

Scene feasibility work lives in [BH Scene Pipeline v0.1.0](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-scene-pipeline/ROADMAP.md). It has its own release schedule. Unreal Editor owns world layout and Blender prepares individual assets. The pipeline will export visual files, placement data, gameplay markers and collision for the game to consume. This work can proceed alongside 1.6.2.

The game chooses an approved scene revision. Its adapter verifies the exact build and scene inventory it opens, then supplies measured observations through the existing [evidence contract](project-template/Docs/Harness/EVIDENCE.md). Keep editor dependencies and asset conversion outside harness installation, startup and game verification. Follow the [ownership rules](architecture/BOUNDARIES.md) before sharing an adapter.

## Delivered · 1.6.1 engineering and Three.js gameplay automation

| 1.6.1 work | Acceptance |
| --- | --- |
| Pattern selection and SOLID | Extend the existing skill. Distinguish definitions, construction, algorithms, legal transitions and presentation. Address Factory, Type Object, Flyweight, Strategy, Adapter, MVP, Double Buffer and Decorator. Give each SOLID principle an observable review question. |
| Engine-free C++ | Run two targeting strategies in four presentation cases. Verify instance isolation, target eligibility, stable ordering, offscreen hits and late HUD attachment. Require precise failures on deliberate defects. |
| Three.js game loop | Drive movement and fire through Playwright. Correlate trusted input, world and camera coordinates, target state, visible impact and HUD, then restart. Continue testing focus loss and pointer lock. Compare a clean repeat with deliberate simulation and display faults. |
| Evidence and adoption | Recheck saved traces and PNGs after shutdown. Document how to attach a game-owned check to K13 observations. Rehearse upgrade from 1.6.0, preservation and rollback. Keep browser tooling optional and outside game startup. |

## Delivered · 1.6.0 portable C++ and gameplay replay

Pair the [1.6.0 replay checks](evaluations/ENGINEERING-1.6.md) with the [1.6.1 browser checks](evaluations/GAMEPLAY-1.6.1.md) on the first playable prototype. Focus on the code Codex produces, the evidence for each behavior and the cost of reviewing a real change. Keep title policy, art and production game code in the game repository.

| Delivered in 1.6.0 | Acceptance criteria |
| --- | --- |
| Pattern selection | Add one on-demand skill. Identify the state owner, the reason to use a pattern and a smaller alternative. Verify lifecycle edges. Avoid global match state. Require measurements before adding a pool or ECS for speed. |
| Portable C++ | Translate the C++ Core Guidelines into focused ownership, lifetime, dependency and interface checks. Exercise clean and faulty examples with compiler diagnostics and optional static analysis. Record unsupported tools distinctly. |
| Gameplay verification | Run versioned, data-only cases on native and Wasm builds. Compare each result with independent expectations. Count the cases that exercise a rule. Preserve a reproducible failure and a clean control. |
| Integration | Update K08 and K09, implementation, review and verification guidance. Keep K13 at 1.0.0. Verify the installed inventory, upgrade from 1.5.1, user data preservation and rollback. Update prompts, quick start and manual. |

**First game trial.** Move one ship, fire at a target, observe damage and restart. Take the approved cooldown and test the last forbidden tick, the first allowed tick and the next tick from independent initial states. On a disposable build, delay readiness by one tick. Keep the failed assertion, corrected result, review effort and first divergent tick. Check the visible result separately. Do not infer production readiness from a fixture.

## 1.6 · Delivery sequence

Use original BH guidance with selected ideas from the skills.sh review. Keep optional references local to their task. Preserve the existing Nakama split, keep simulation outside Three.js and distinguish a working harness from a qualified game.

| Release | Capability | How to prove it works |
| --- | --- | --- |
| 1.6.0 · Released | Game programming patterns, C++ checks, data-only scenarios and a local adapter contract | Replay the same seed and tick-indexed inputs on native C++ and WebAssembly builds. Compare both to an independent expected result. Detect a known defect, pass the corrected build and retain the scenario as a regression test. |
| 1.6.1 · Released | Engine-free patterns, SOLID and Three.js gameplay automation | Drive a browser with Playwright. Check movement, camera, pointer lock and focus changes. Correlate inputs, simulation state and screenshots so a frozen display fails even if the simulation advances. |
| 1.6.1.1 · Released | Game interface design, input ownership and UI evidence | Catch a stale numeric HUD even when simulation is correct. Verify focus, labels, overlap, persistence and gameplay isolation. |
| 1.6.1.5 · Released | Windows client | [Build and measure a native player](WINDOWS.md) and compare behavior with the browser. |
| 1.6.1.4 · Released | Installation and repair | Check checkout identity, target selection, registry consistency and recoverable changes. |
| 1.6.1.3 · Released | Framework ownership | Compare snapshots, find planned work and route the first implementation. |
| 1.6.1.2 · Released | Multi-repository coordination | Find a registered capability, deliver a pinned change and return the consumer verification record across two repositories. |
| 1.6.1.6 | Autonomous milestones | Exercise one decision through handoff publication, review, corrections, verification and local return. |
| 1.6.2 | Server-authoritative multiplayer | Coordinate two independent clients in an approved isolated match. Use Nakama for online services and a dedicated C++ server for game decisions. Correlate a shot with one server damage event and the remote health display. Reconnect and retry the command. Damage must apply exactly once. |
| 1.6.3 | Network resilience | Introduce controlled delay, jitter and packet loss. Measure how far client and server state diverge, how long recovery takes and whether they agree again. Repeat with a clean connection. |
| 1.6.4 | Performance and scale | Set frame time, server tick and memory budgets on named hardware. Exercise 4–5 player squads, then 20-player simulations. Report rendered and simulated clients separately. Prove the check detects a deliberate budget violation. |
| 1.6.5 | Release qualification | Reproduce the chosen defect and correction end to end. Verify evidence, cleanup, installation, upgrade and rollback. Update the quick start and manual with measured results and outstanding limitations. |

**Example of a useful failure.** A ship starts at 100 health. One accepted hit costs 10. After the attacker reconnects and resends the same command, the server and both clients must still show 90. A faulty build that drops to 80 should produce a short replay with the original command, both server events and the visible outcome. Keep the replay as a regression case.

## 1.7 and later · Candidates driven by game needs

| Candidate | When to prioritize it |
| --- | --- |
| Optional scene verification | After a game trial, compare named placements, markers and collision with the approved scene in the shipping client and headless server. Require a known mismatch to fail. Consider shared support only after two distinct consumers demonstrate reuse. |
| Profiling and data layout | A representative trace identifies an expensive loop or resource leak. Compare controls on the same hardware before adopting a new layout or reusable module. |
| Unity Editor and Unreal Engine automation | A game targets the engine. Extend the adapter contract to Unity Play Mode and Unreal Automation, Play In Editor and Gauntlet. Qualify packaged builds separately. |
| AI-directed exploration and gameplay discovery | Scripted scenarios repeatedly miss unexpected paths. Give the agent a bounded objective and convert reproducible discoveries into deterministic tests. |
| Visual AI review | State checks and image comparisons leave a specific question about what the player can see. Review selected frames on demand and keep human judgment for feel and readability. |
| Long unattended soak tests | Short sessions miss memory growth, disconnects or state drift. Set time limits, resource budgets and cleanup checks before launch. |
| Hardware-specific GPU regression testing | A target device and performance budget are known. Compare equivalent scenes on the same GPU, renderer, resolution and quality settings. |

Keep routine checks local and deterministic. Run costly suites at selected milestones. AI-assisted diagnosis and visual review require an explicit question and budget. The [live token study](https://github.com/BH-Studio/boarshead-ai/blob/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0/README.md) stays paused independently.

## Released capabilities

See the [release record](review/VERIFICATION.md) for tested builds and limitations.

| Stage | Scope | Evidence needed to advance |
| --- | --- | --- |
| 1.2.1 · Released | Installation preflight and usage metering | Live token study deferred. Frozen kit retained. |
| 1.3.0 · Released | Engineering quality and a Three.js playtest pilot | Synthetic controls passed. Real-game validation and comparative costs remain open. |
| 1.4.0 · Released | Security assurance and evidence integrity | Local policy, evidence and cancellation controls exercised. Windows follow-up in 1.4.1. |
| 1.4.1 · Released | CRLF-safe rollback rehearsal, local readiness and repeatable Windows validation | Recheck host capabilities after toolchain or permission changes. Keep game and live-service claims separate. |
| 1.5.0 · Released | Portable simulation, engine builds, multiplayer and performance | Demonstrate each claimed behavior on the named build and target |
| 1.5.1 · Released | Optional Nakama LAN validation and account cleanup | The studio reported a successful LAN relay and verified cleanup. Server-authoritative gameplay remains open. |
| 1.6.0 · Released | Pattern selection, C++ diagnostics and native/Wasm gameplay scenarios | Confirm a real game rule with an approved adapter. Measure review effort and playtest the result. |
| 1.6.1 · Released | Engine-free SOLID guidance, C++ fleet and Three.js combat automation | Reproduce a gameplay fault and correction on an actual client. Confirm visibility and feel with a player. |

The producer decides which pilots to promote. Reuse the completed relay evidence. Any new live test requires separate approval.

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

## Field qualification criteria

**Goal** — Reuse the scenario where behavior is common. Require separate evidence for every target. Advance each track only when its prerequisites are available.

Each adapter must identify the build, claim a fresh session and declare which inputs, clock controls, state and captures it supports. Record which path actually ran. A simulated action cannot prove a physical key binding, and an editor pass cannot certify a packaged build. End every run with verified cleanup.

| Target | Minimum demonstration |
| --- | --- |
| Native C++ and WebAssembly | Adapt the [Genex play protocol](https://github.com/genex-games/genex-desktop/blob/6ea8aef128eb229c178b625b153f3914f67e0484/src/shared/play-protocol.ts) behind a test-only host. Negotiate build and capabilities. Replay identical seeds and tick-indexed inputs. Compare initial state, consumed inputs, actual ticks and canonical final state. Refuse wall-clock fallback for exact replay. |
| Three.js client | Test real focus loss, pointer lock, release and reacquisition in an unmodified client. For roll, check full orientation, direction and a visible asymmetric reference. Separate instrumented runs from real input and hardware performance claims. |
| [Nakama and game authority](project-template/Docs/Harness/NAKAMA.md) | Start with two isolated identities in one match. Correlate one shot, remote observation and one authoritative damage event. Test reconnect and duplicate commands. Progress to 4–5 squad peers, then 20-player PvP. Report real, simulated and rendered clients separately. A relay check alone cannot establish game authority. |
| Unity | Start with isolated Play Mode tests. Validate exact NUnit cases and convert to BH observations or JUnit. Reject skipped or inconclusive cases. Test a built player independently. Add a narrow Pipeline bridge only for live editor needs. Preserve existing projects and package versions. |
| Unreal Engine | Run Automation tests and validate exported results. In Play In Editor, verify all six flight axes, actual HUD clicks and active quality settings. Account for elapsed simulation time, warp and respawn. Use Gauntlet for separate packaged or multi-process evidence. |

**Performance and recovery** — Run load and network impairment separately. Record build, hardware, actual renderer, quality, seed, workload, warm-up, latency, frame and tick percentiles, memory, divergence and recovery. Inject controlled delay, jitter or loss and repeat clean. A deliberately exceeded limit must fail on named hardware. Software rendering cannot establish GPU performance.

**Promotion test** — A known behavior change and performance violation stop their respective checks. Corrected controls pass. Keep unavailable targets visible. Expand mutation tests beyond the cooldown pilot and evaluate agents separately with versioned tasks, fixed outcomes and a tool such as Promptfoo where useful. Compare quality with 1.2. Add a token comparison only after the separate study resumes.

## What runs when

| Trigger | Work and cost policy |
| --- | --- |
| Installation or upgrade | Check CLI, login, catalog and efforts. Only explicitly authorized installation probes use models. Ordinary chats need no startup checks or background service. |
| Autonomous kickoff | Check approved routes and account reserve. Meter writers, corrections and fresh reviewers. Warn at 25% weekly allowance remaining, pause new calls at 5% and preserve mandatory external review. |
| Affected unit and final verification | Run selected local checks on the named build. Verify target capabilities only when used. Rerun every approved check at final closure. Deterministic playtests require no model calls. |
| Integration or release milestone | Schedule engine builds, multi-client loads, soak tests, broad scans and mutation suites separately. Set machine-time and workload limits in advance. |
| Explicit investigation | Give an optional AI reviewer a specific question, a short timeline and selected frames. Charge usage to the approved budget. Treat the result as advisory. Convert reproducible findings into reviewed regression cases. |

## Ownership and release discipline

- Keep the coordinator, evidence rules and portable fixtures in BH. Protect game-specific scenarios, converters and adapters under the game's `Tools/Tests/Play/` or equivalent. Keep test controls out of public builds. Follow [ownership and promotion rules](architecture/BOUNDARIES.md) before sharing an adapter across games.
- Version the scenario format. Accept known data-only actions. Keep K13 and `BH_RESULT` compatible unless a mandatory change needs an explicit migration. Check source licenses and notices before copying upstream material.
- Preserve one writer, frozen inputs, independent review where required, human judgment of feel and readability, producer acceptance and separate publication. A pilot that misses its quality or cost target stays optional or is removed.
- For each release, update tests, affected contract copies, installer inventory, Project sources, quick start and manual together. Rehearse installation, preservation of local work, upgrade and rollback.

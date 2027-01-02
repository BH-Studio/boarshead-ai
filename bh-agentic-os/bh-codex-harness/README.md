# BH Codex Game Development Harness

**Version 1.6.1.6 candidate · One approval for a verified milestone**

Python 3.12+ · Git · optional PowerShell 7 and Codex CLI · K13 contract 1.0.0

See the [qualification record](evaluations/AUTONOMY-1.6.1.6.md) before rollout. Keep existing plans on their original version.

Approve one milestone in Designer. A trusted coordinator publishes the approved handoff, implements the units, verifies the candidate and requests an independent assessment. Codex fixes deviations from the design, expands regression coverage and repeats full verification and review. The local return closes engineering automatically at ENGINEERING_COMPLETE. If a change would alter the design, Codex finishes independent work and reports the decisions together. Technical blockers remain explicit. Implementation publication and producer acceptance remain separate.

[Quick start](QUICKSTART.md) · [Prompt library](PROMPTS.md) · [Operator's manual](BH-Codex-Harness-Manual.pdf) · [Offline rehearsal](examples/lab/README.md) · [Verification record](review/VERIFICATION.md) · [Roadmap](ROADMAP.md)

## Start here

| What you have | Next action | Manual pages |
| --- | --- | --- |
| An idea | [Set up one ChatGPT Project](QUICKSTART.md#2-prepare-the-design-project) and paste [prompt 01](PROMPTS.md#design-the-game). Decide what the player should experience. | 10–11, 15–21 |
| A Windows development PC | [Check and install workstation tools](QUICKSTART.md#0-prepare-a-windows-workstation) once before setting up a game. | [Workstation guide](workstation/README.md) |
| A design you want to try | [Install into the game](QUICKSTART.md#3-install-or-upgrade-one-game), [identify a real test](QUICKSTART.md#establish-a-real-check) and [draft the first milestone](PROMPTS.md#prepare-a-milestone). | 7–9, 23–24, 57 |
| A milestone ready for approval | [Review one decision](PROMPTS.md#hand-off-to-codex) and [run in the owning checkout](QUICKSTART.md#one-approval-through-verification). | [Coordinator guide](project-template/Docs/Harness/AUTONOMY.md) |
| A supervised plan | [Implement and verify](PROMPTS.md#implement-and-verify) in the game checkout. Preserve progress if a check stops. | 27–31, 37–40 |
| Optional product review | [Review the changes](PROMPTS.md#review-the-candidate), [return to ChatGPT](PROMPTS.md#return-to-chatgpt), play the build and decide what happens next. | 32–36 |

For a rehearsal without a game, use the [two-unit lab](examples/lab/README.md) on pages 12–14. For normal work, keep the prompt library in this distribution and copy only the block you need. The sections below describe optional capabilities by release.

## What's new in 1.6.1.6

- [Prepare one decision](templates/PRODUCER.md#one-milestone-decision) for a specific revision, handoff commit and push, and execution. Preserve narrower instructions. If clients are disconnected, transfer a single [kickoff](PROMPTS.md#hand-off-to-codex). There is no background daemon.
- [Configure the profile](QUICKSTART.md#3-install-or-upgrade-one-game) and [check the limits](project-template/Docs/Harness/USAGE.md). Enhanced uses Astra High for implementation and Extra High for corrections and review. The weekly reserve warns at 25% remaining and pauses new launches at 5%.
- Use [the foreground coordinator](project-template/Docs/Harness/AUTONOMY.md) for a new autonomous run. Only a permitted, isolated and verified machine review can count toward independent engineering review. Preserve external requirements. Keep `auto --review` for the existing advisory workflow.
- Refresh [Designer instructions](chatgpt-project/INSTRUCTIONS.md), [K12](chatgpt-project/Knowledge/K12_HANDOFF_AND_RETURN.md) and [saved starters](chatgpt-project/STARTERS.md). Keep K13 at 1.0.0. Finish existing plans under their original installation, budget and authority. See [qualification and limits](review/VERIFICATION.md).

## Released in 1.6.1.5

- [Prepare the workstation](WINDOWS.md) with the optional `-WindowsClient` profile. Run the [ship and gate lab](examples/windows/README.md) on a Windows x64 development PC. The lab stages a standalone SDL3 GPU player with Direct3D 12 and offline DXIL shaders.
- Use [prompts 39–41](PROMPTS.md#develop-and-verify-a-windows-client) and the four [new skills](research/WINDOWS.md) to plan a native host, review rendering, verify a packaged player and check native and browser behavior against the same predictions.
- [Capture input, state and rendered output](project-template/Docs/Harness/WINDOWS.md), [compare six-axis traces](project-template/Docs/Harness/PARITY.md) and [evaluate measured performance](project-template/Docs/Harness/WINDOWS-METRICS.md). Use the [qualification checklist](evaluations/WINDOWS-1.6.1.5.md) to track outstanding physical tests.
- [Upgrade one checkout](QUICKSTART.md#upgrade-notes) and refresh the ChatGPT instructions, K01, K08, K09 and K12. Keep K13 at 1.0.0. Windows player support uses the existing native target. The browser and multiplayer milestones retain their own scope.

## Released in 1.6.1.4

[Install or repair a checkout](INSTALLATION.md) with the Git remote and approved registry. Review the repository, exact ID and complete platform list before applying. The installer preserves existing settings on upgrade. A separate repair preview covers changes and stale private receipts. [Check both sides](INSTALLATION.md#check-both-sides-of-a-request) before sending a Framework Module Request. See [prompts 37-38](PROMPTS.md#inspect-an-installation) or manual pages 98-104. The [manual source and build instructions](manual/README.md) explain how to rebuild this edition.

## Released in 1.6.1.3

[Find the owner of a capability](QUICKSTART.md#coordinate-framework-work) before proposing a module. Search results distinguish planned work from code with a pinned revision. Inspect one owner's catalog or compare two private copies before exchanging a request. See [registry formats](project-template/Docs/Harness/REGISTRY.md), [prompt 36](PROMPTS.md#route-planned-work) and manual pages 96–97. Existing 1.0.0 registries remain readable.

## Released in 1.6.1.2

[Coordinate a framework change](QUICKSTART.md#coordinate-framework-work) in two checkouts. Search the [shared registry](project-template/Docs/Harness/REGISTRY.md), route a [Framework Module Request](project-template/Docs/Harness/COORDINATION.md) to its owner and verify the exact dependency in the game. The [offline rehearsal](examples/coordination/README.md) introduces a faulty later revision to test the consumer pin. Start with [prompts 33–35](PROMPTS.md#coordinate-a-framework-change) or manual pages 91–95. See [release checks](evaluations/COORDINATION-1.6.1.2.md).

## Released in 1.6.1.1

Use [prompts 30–32](PROMPTS.md#design-and-test-ui) to design a [screen](project-template/Docs/Harness/UI-SPEC.md), assign input ownership and challenge UI evidence. [Run the flight HUD](QUICKSTART.md#try-the-ui-exercise) to see how the new checks distinguish stale text from a correct simulation. The Windows installer reuses compatible tools and can provision the pinned scanner. Read [manual pages 85–90](BH-Codex-Harness-Manual.pdf), [UI-0 through UI-6](evaluations/UI-1.6.1.1.md) and [verification results](review/VERIFICATION.md).

## Released in 1.6.1

- **Choose an engine-free design.** The [pattern skill](project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) and [five SOLID review questions](project-template/.agents/skills/bh-game-programming-patterns/references/CPP.md) now cover creation, shared definitions, interchangeable algorithms, modifiers, adapters, snapshots and HUD ownership. Try [prompts 28 and 29](PROMPTS.md#verify-gameplay-and-design).
- **Exercise two C++ targeting strategies.** The [fleet lab](examples/fleet/README.md) tests independent ship state and hit resolution with no HUD, a visible tracer, a hidden tracer and a late display. Eight separate faulty builds must give the predicted results.
- **Follow a shot through Three.js.** The [combat lab](examples/combat/README.md) checks input, simulation, camera and actual pixels through restart. The [installed browser helper](project-template/Docs/Harness/BROWSER.md) lets a protected game adapter reuse the driver and publish evidence using K13 observations.

Read [manual pages 81–84](BH-Codex-Harness-Manual.pdf), the [test plan](evaluations/GAMEPLAY-1.6.1.md) and [results](review/VERIFICATION.md). Browser packages stay optional. No new model route or automatic launch.

## Engineering and replay from 1.6.0

- **Choose a pattern for a specific problem.** The [game programming guide](project-template/.agents/skills/bh-game-programming-patterns/SKILL.md) asks who owns the state, what resets it, whether a simpler design would work and which failure a test should expose. Try [prompts 26 and 27](PROMPTS.md#choose-and-test-a-pattern).
- **Check C++ on the selected toolchain.** Run the [diagnostic exercises](examples/engineering/README.md) with clean and faulty controls. For a self-contained C++17 file, bind [compiler warnings and optional clang-tidy checks](project-template/Docs/Harness/CPP.md) to an approved plan.
- **Prove a gameplay rule.** Run the [cooldown exercise](examples/gameplay/README.md) across native C++ and WebAssembly. The [game adapter guide](project-template/Docs/Harness/GAMEPLAY.md) covers independent expectations, counts, reset, first differences and recorded traces.

Start with manual pages 78–80. See the [qualification plan](evaluations/ENGINEERING-1.6.md), [results](review/VERIFICATION.md) and [source review](research/GAME-PATTERNS.md). All exercises are optional. A game supplies its own approved rules and adapters.

## Supervised Nakama validation from 1.5.1

Use the [quick start](QUICKSTART.md) and [operator procedure](project-template/Docs/Harness/NAKAMA-LAN.md) to check a single approved private game endpoint. Health is read-only. A separately confirmed exercise creates two temporary accounts, verifies identity and refresh, performs a relayed exchange, reconnects a peer and checks client deduplication. Cleanup requires proof that the test accounts were removed. The [test plan](evaluations/NAKAMA-1.5.1.md) and [results](review/VERIFICATION.md) separate lab success from actual workstation and game behavior.

No private server settings are bundled. The optional launcher and client run on demand. K13, normal chats, automatic runners and existing loopback bindings remain unchanged. For an existing game, refresh the K14 multiplayer supplement when applicable.

## Cross-target validation from 1.5.0

- Run the [portable replay](examples/parity/README.md). Compile one original C++17 fixture to native and WebAssembly. Compare exact state and consumed actions against an independent reference. Require the seeded cooldown defect to fail. Use the optional CPU timing control separately.
- Test [Three.js flight controls](examples/flight/README.md) with browser focus, pointer lock, orientation and visible roll. Both browser pilots run in the on-demand Windows validator.
- Use [installed target helpers](project-template/Docs/Harness/TARGETS.md) to check engine reports, correlate damage across reconnects and evaluate sample budgets. The [offline lab](examples/targets/README.md) runs 15 controls without game services.
- Check the [validation plan](evaluations/TARGETS-1.5.md) and [results](review/VERIFICATION.md) before interpreting a pass. The compiler fixtures and browser dependencies stay outside the game overlay. No new startup work, model route or contract revision.

## Windows validation from 1.4.1

- Inspect Windows capabilities locally with `python -B readiness.py`. The [readiness checker](readiness.py) runs only when requested.
- Rehearse a release with `python -B validate_windows.py --with-browser`. This command downloads temporary browser dependencies. Read the [Windows runbook](evaluations/WINDOWS-1.4.1.md) for offline options and the [test report](review/VERIFICATION.md) for the scope verified.
- The rollback test restores the original installed bytes, so it works under LF and CRLF. The installer still refuses to overwrite an edited file. A denied symlink permission no longer suppresses the separate hard-link test. Browser input must match the approved Three.js bytes after line-ending conversion.
- No changes to game contract 1.0.0, model routing, ordinary chat startup or the deferred token study.

## Security and evidence integrity in 1.4

- Use `python -B Tools/BH/bh.py security FILE` to inspect [security coverage](project-template/Docs/Harness/SECURITY.md) without a scan or model call. An approved game policy makes the selected checks mandatory. Try the [local security rehearsal](examples/security/README.md).
- Declare required files with [bind --evidence](project-template/Docs/Harness/EVIDENCE.md). Each receipt now covers a defined set of captures on one pinned build and target. Review, export and acceptance check the original files again. Portable receipts omit private filenames.
- [Local verification runners](project-template/Docs/Harness/RUNNERS.md) receive a temporary profile and limited environment. Interactive adapters can opt into session ownership, time limits and cleanup acknowledgement. Unavailable capabilities and infrastructure failures stop automatic repair.
- Read the [test plan](evaluations/SECURITY-1.4.md) and [results](review/VERIFICATION.md). Existing K13 packages remain at 1.0.0. Before reusing a binding, declare extra files and check its environment. No new automatic reviewer, hosted scan or chat startup step.

## Engineering quality and playtesting from 1.3

- [Plan tests](project-template/Docs/Harness/QUALITY.md) with `python -B Tools/BH/bh.py test-plan FILE`. Inspect requirements, dependencies and missing boundary labels locally. Use `--json` for a reusable map. The command never executes a check or starts Codex.
- The existing reviewer examines specification compliance and implementation quality separately. It looks for a concrete failure that could survive the current tests. The worker brief, model routing and approval rules are unchanged.
- [Try the Three.js and WebAssembly pilot](examples/playtest/README.md) on a disposable fixture. It tests keyboard input, simulation, pixels and an exact cooldown boundary. The separate image audit is diagnostic. No browser dependency is installed with a game.
- Live token measurements are deferred. Keep the [original benchmark](https://github.com/BH-Studio/boarshead-ai/tree/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0) unchanged. This release makes no comparative token claim.

## Installation checks retained from 1.2.1

The [installer](install.py) checks native CLI selection, version, ChatGPT sign-in and the requested model routes. Select a reviewed full path when multiple executables are detected. The optional `--probe` flag authorizes metered compatibility checks at confirmed apply. Manual installs and the offline lab remain available.

The [compatibility code](codex_install.py) stays in the studio distribution. Normal chats skip installation checks. Autonomous runs check their approved routes and reserve separately. The [deferred token benchmark](https://github.com/BH-Studio/boarshead-ai/tree/main/bh-agentic-os/benchmarks/bh-codex-harness/v1.2.0) uses a one-time 1.2.1 installation check with the original 1.2.0 workload. Start on pages 57–59 of the manual for an existing workstation.

## Execution controls in 1.2

- Choose Economy, Standard, Enhanced or Release when planning. Review the effective mode, model choices and limits before approving the plan. Higher-risk work can raise the review floor.
- Set optional token and invocation limits. Check `usage` for a current plan or `usage --history` for local history. These reports cover harness-launched Codex sessions. Check your account separately for remaining subscription capacity.
- Keep routine work small with a [short worker brief](project-template/Docs/Harness/WORKER.md). The [operator guide](project-template/Docs/Harness/OPERATIONS.md) covers the full cycle. The [usage guide](project-template/Docs/Harness/USAGE.md) explains metering, review costs and how to finish work after a limit is reached.

The installer preserves existing project and module seeds and local bindings on upgrade. Finish or archive active work before installing. Bind the selected CLI after upgrading and reopen Codex. From 1.6.1.1 refresh the ChatGPT Project instructions, K08, K09 and K12. Include K01 when upgrading from an earlier version. Include K14 for multiplayer. The K13 format stays at 1.0.0.

## Nakama multiplayer

Start with the [integration guide](project-template/Docs/Harness/NAKAMA.md), [K14 design protocol](chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md) and [synthetic milestone](examples/nakama/README.md). See the [Heroic Labs source review](research/NAKAMA.md) for API provenance. The client, server and verification skills apply only to selected Nakama work. They support building actual integrations in the approved game repository. This release includes no game-specific runtime, private infrastructure or running Nakama instance.

## Daily workflow

| Owner | Record | Outcome |
| --- | --- | --- |
| Producer in Designer | Approved system, one milestone decision and K13 package | Exact handoff and permitted actions |
| Producer or authorized publisher | Exact game repo, branch, commit and package path | Verifiable transfer between clients |
| Codex coordinator | Inventory, capability classification, bounded plan and approval | One writer with scoped, ordered units |
| Pinned local runners | Measured outputs, JUnit or observations and artifact digests | Fresh verification for the entire candidate |
| Reviewer | Approved isolated machine review or separate external review, with advisory assessment available for legacy plans | Local engineering return, correction loop or blocker |
| ChatGPT and producer | Returned knowledge, diff, open decisions and actual human observations | Accept, revise, defer or reject |

A game starts with engine-free C++ as its implementation direction. The platform model keeps portable code independent of Unity, Unreal, browsers and providers. Title policy stays with the game. A separate project can consume the same approved capabilities. No engine install is required to use the harness.

## Distribution map

| Location | Purpose |
| --- | --- |
| [PROMPTS.md](PROMPTS.md) | Copyable ChatGPT and Codex prompts with examples, decision points and recovery steps |
| [chatgpt-project](chatgpt-project/INSTRUCTIONS.md) | Project instructions, 14 knowledge sources, routing and return review |
| [project-template](project-template/AGENTS.md) | Game overlay, 22 local skills, 10 role definitions, CLI and operating guide |
| [install.py](install.py) and [release.json](release.json) | Inventory-checked preview, confirm, upgrade, repair and last-change rollback |
| [architecture](architecture/BOUNDARIES.md) | Ownership, portability, dependency and trust model |
| [contracts](contracts/README.md) | Strict record definitions, versioning and evidence semantics |
| [playbooks](playbooks/ENGINEERING.md) | Pstack-derived practices, escalation and recovery |
| [profiles](profiles/VERIFICATION.md) | Test levels, runner setup and platform evidence |
| [github](github/EXCHANGE.md) | Bidirectional transfer, publication and read-back |
| [templates](templates/PRODUCER.md) | Approval, locator, proposal and retrospective forms |
| [examples](examples/CLASSIFICATION.md) | Classification exercise and synthetic two-unit round trip |
| [evaluations](evaluations/ACCEPTANCE.md) | Behavioral evaluation and rollout criteria |
| [tests](tests/test_harness.py) | Offline integration and negative tests |
| [research](research/SOURCES.md) | Source ledger, decisions and Pstack disposition |
| [review](review/VERIFICATION.md) | Release assurance and known limitations |
| [licenses](licenses/BH-LICENSE.txt) | Studio license, upstream MIT license and notice |

Install only the project overlay through the installer. Keep distribution research, examples, simulation helpers and ChatGPT authoring material outside game repositories. Do not mix the Unity-specific .bh runtime with this overlay. A previous harness, AGENTS.md or conflicting role file requires an explicit reviewed migration.

## Limits of automation

The local controller enforces schema, inventory, scope, dependency, progression and evidence rules on its normal path. Authorization references are recorded attestations. A process with unrestricted write access can change its environment. Use OS and GitHub controls, trusted tool paths, isolated checkouts and independent human review for actual authority. Git-visible files form the candidate. Ignored files, external dependencies, network state and writable toolchains need separate controls. No always-on orchestration, global plugin install, silent cloud calls, standing GitHub write access or automatic release.

See [CHANGELOG.md](CHANGELOG.md) and [upstream attribution](licenses/PSTACK-LICENSE.txt).

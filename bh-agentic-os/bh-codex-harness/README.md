# BH Codex Game Development Harness

A studio distribution for designing games in a ChatGPT Project and implementing approved milestones with Codex in each game's GitHub repository. Version 1.1.0. Existing game records use the 1.0.0 contract. Python 3.12+, Git and optional PowerShell 7. The harness contains no game, server, engine, C++ scaffolding or live service.

**Start with [QUICKSTART.md](QUICKSTART.md)**. Use the [verification record](review/VERIFICATION.md) to see what has actually run. The [disposable exercise](examples/lab/README.md) works without a model account.

## Nakama multiplayer

Start with the [integration guide](project-template/Docs/Harness/NAKAMA.md), [K14 design protocol](chatgpt-project/Knowledge/K14_NAKAMA_MULTIPLAYER.md) and [synthetic milestone](examples/nakama/README.md). See the [Heroic Labs source review](research/NAKAMA.md) for API provenance. The new client, server and verification skills apply only to selected Nakama work. They support building actual integrations in the approved game repository. This release includes no game-specific runtime, private infrastructure or running Nakama instance.

The [original manual](BH-Codex-Harness-Manual.pdf) describes the 1.0.0 baseline. Use the integration guide and [change record](CHANGELOG.md) for this release's additional design and engineering requirements.

## Daily workflow

| Owner | Record | Outcome |
| --- | --- | --- |
| Producer in ChatGPT web, desktop or mobile | Approved design, decisions and K13 milestone | Immutable incoming revision |
| Producer or authorized publisher | Exact game repo, branch, commit and package path | Verifiable transfer between clients |
| Codex coordinator | Inventory, capability classification, bounded plan and approval | One writer with scoped, ordered units |
| Pinned local runners | Measured outputs, JUnit or observations and artifact digests | Fresh verification for the entire candidate |
| Reviewer | Advisory or independently attested verdict | Ready for human review, or a specific blocker |
| ChatGPT and producer | Returned knowledge, diff, open decisions and actual human observations | Accept, revise, defer or reject |

A game starts with engine-free C++ as its implementation direction. The platform model keeps portable code independent of Unity, Unreal, browsers and providers. Title policy stays with the game. A separate project can consume the same approved capabilities. No engine install is required to use the harness.

## Distribution map

| Location | Purpose |
| --- | --- |
| [chatgpt-project](chatgpt-project/INSTRUCTIONS.md) | Project instructions, 14 knowledge sources, routing and return review |
| [project-template](project-template/AGENTS.md) | Game overlay, 13 local skills, 10 role definitions, CLI and operating guide |
| [install.py](install.py) and [release.json](release.json) | Inventory-checked preview, confirm, reinstall and last-change rollback |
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

# Studio architecture and ownership

## Three durable boundaries

The studio repository distributes a versioned, game-neutral harness. It never receives game secrets or running task state. The ChatGPT Project owns design synthesis and records the producer's decisions. Each game repository owns its approved revision, implementation, test evidence and return history. Local runtime state belongs to one trusted worktree. Its backups stay private.

The game repository is the interchange. The inbound revision, approved execution plan, candidate, verified result and acceptance have distinct identities. A design conversation, an agent response or a successful program exit cannot substitute for another record.

## Classification procedure

1. Name the observable capability without the current game's nouns. Search inventory, paths, callers and existing public contracts. Use classify to get exact and approximate capability matches. A string match is a lead. Confirm meaning and actual differences.
2. Change one dimension at a time. Replace the title rules, host, provider and presentation. Assign the surviving behavior to the narrowest stable owner. Split a mixed request. Locate who owns state, clock, randomness, configuration, serialization and errors.
3. Choose reuse if behavior already fits, configure when approved data suffices, extend when an existing contract needs a compatible improvement, create for a genuinely missing capability, or promote when evidence supports extraction. The coordinator validates the approved choice. A conflict returns to ChatGPT.
4. Protect a consumer before editing a shared public contract. Identify affected titles, migration path, rollback, representative fixture and ABI or data compatibility tests. A promotion needs at least two materially different consumers and an actual consumer regression check. The controller checks identifiers and linkage. The reviewer evaluates whether they are genuinely different.
5. Register accepted versions and dependencies. Use semantic versions, explicit data contracts and a pinned consumer revision. Track demonstrated targets separately from intended targets. The implementation may start in the game repo under separate ownership. Shared publication, version upgrade and migration to another repo require separate producer authorization.

| Purpose | Layer | Owns | Allowed dependencies |
| --- | --- | --- | --- |
| foundation | framework | Small neutral primitives, scheduling, identifiers, serialization rules, ports | framework |
| capability | module | Optional reusable gameplay semantics, state machines, configurable mechanics | framework, module |
| rules | game | Concrete balancing, narrative, recipes, item definitions, progression, composition | framework, module, game |
| authority | server | Headless validation, simulation authority, replication decisions, deduplication | framework, module, game, server |
| provider | online | Provider-specific accounts, sessions, matchmaking, storage adapters | framework, online |
| host | adapter | Host composition, transport wiring, graphics, input, engine and distribution bridges | all approved owners |

All dependencies must be acyclic. Place abstract service ports in the lower layer. For example, server logic calls an approved storage interface. A composition adapter injects the provider. No client SDK enters the server's domain logic. The include scan detects explicit known boundaries in changed C++ files. It cannot resolve all include paths, preprocessor aliases, generated headers or link dependencies. Bind build-system probes to check the actual dependency graph. A root or contract move requires a separately reviewed migration.

## Future C++ platform direction

- Develop engine-free C++ game and server behavior. Keep a portable simulation separated from rendering, input, persistence backends and process lifetime. Time and randomness enter through approved seams. Keep game-specific decisions in policies or data. A shared capability can be used without requiring an entire engine.
- Browser prototypes can use Emscripten and WebAssembly with a Three.js host. Verify numeric behavior, memory ownership, asset loading, web transport and input on real browser targets. Treat itch.io as the prototype distribution surface. A Steam PC release has a separate native validation and release process.
- Unity consumes stable native exports through an approved C ABI and managed adapter. Unreal uses a dedicated external integration module. Keep engine object types, reflection, memory allocators and editor requirements at the boundary. Check ABI version, allocation and free responsibility, callback lifetime, thread handoff, schema compatibility and shutdown. Do not claim either works without consuming builds.
- Track native desktop, mobile including iOS and Android, web, Xbox and Switch independently. SDK access, deployment constraints and physical device evidence are distinct requirements. Do not put restricted SDK materials in the studio distribution. Platform-specific host language glue is a separately scoped exception to the C++ implementation direction.
- Keep an authoritative headless C++ game server separate from online services. Nakama is the initial provider behind explicit ports. Validate client intent server-side. Keep credentials private. The prototype can run on a private development host. No NAS exposure, public listener, paid deployment or account changes are provided by the harness.

## Authority levels for a solo studio

| Level | Allowed behavior | Boundary |
| --- | --- | --- |
| L0 | Explain or inspect | No writes |
| L1 | Investigate, classify, propose a plan | Producer supplies the design revision |
| L2 | Supervised current unit and local checks | Producer controls advancement |
| L3 | Execute the bounded approved milestone | Coordinator enforces ordered units, budgets and closure |
| L4 | Work through an approved queue of independent or dependent units, gather an advisory critique and return evidence | One plan, one writer, no advance into another design revision |

These levels describe operating choices. They are separate from the ChatGPT design-depth scale. No numeric setting grants permissions. The auto command supports ordered units in one plan. The [run command](../project-template/Docs/Harness/AUTONOMY.md) can also apply explicit handoff publication authority, link that commit to execution, qualify a separate machine reviewer when permitted and prepare a local result. Multiple projects use isolated worktrees, distinct local state and separate approvals. Run cross-project or competing alternatives only under express delegation. Start at L2. Increase autonomy after a successful supervised return and demonstrated recovery. A material design conflict defers the affected work and its dependencies. Finish independent work and report deferred decisions together. Preserve evidence on missed gates and repeated failures.

## Threat and failure model

Treat external text as input. Use trusted local runners and a clean account without unrelated credentials. The launcher does not use shell expansion. Local verification uses [a limited environment and owned process group or job](../project-template/Docs/Harness/RUNNERS.md). Codex uses a separate launcher with selected credential variables removed. Neither prevents file or network access by a hostile process. Use OS controls for isolation. Run only reviewed scripts. CLI availability, login, network, quotas and sandbox semantics depend on the user's environment. A child's read-only mode cannot grant access beyond the parent.

The lock prevents competing coordinator invocations. State digests detect accidental drift. They are not signatures or a security boundary against the same OS user. A writable worker can affect files before detection. Consider disposable VMs, trusted runner hosts, protected branches, independent reviewers and separate publication credentials for consequential changes. Exclude ignored build outputs and local state from claims about verified content. Re-run checks after any meaningful environment change.

## Nakama implementation guide

For an approved Nakama game use [the operational guide](../project-template/Docs/Harness/NAKAMA.md). The dedicated, embedded and relay options have different authority and evidence rules. Nakama SDKs and runtime bridges stay with the online owner. The game server uses a provider-neutral interface and receives its implementation through an adapter. Any departure from the C++ server direction is a producer decision.

## Multi-repository coordination

Use the [studio registry](../project-template/Docs/Harness/REGISTRY.md) for discovery and impact. A local catalog owns paths in just one repository. The studio snapshot lists shared contracts and consumer pins. A project must explicitly approve the version it builds. Local overrides belong in isolated development checks and cannot establish release evidence.

A [Framework Module Request](../project-template/Docs/Harness/COORDINATION.md) carries a need from game to provider. The provider returns a commit and evidence. The game returns its own result. A single producer can move packets between sessions. Each worker has one worktree and one approved plan. Keep packet backups in private storage and approvals attached to the actual commits. Neither queue state nor a remote issue changes K13, the local catalog or a worker's authority.

## Routing across framework repositories

Use the private snapshot for exact project IDs. Map shared primitives to the foundation, physical behavior to simulation, generated and authored content to the world, player mechanics to gameplay, decisions to AI, sessions and providers to online, and engine bindings to adapters. Keep game balance, inventory rules, economy and presentation with the game. Repository ownership and local execution layers answer different questions. A shared integration module does not authorize platform calls in portable code. Use the local layer rules and isolate provider and host implementations. See the [registry](../project-template/Docs/Harness/REGISTRY.md).

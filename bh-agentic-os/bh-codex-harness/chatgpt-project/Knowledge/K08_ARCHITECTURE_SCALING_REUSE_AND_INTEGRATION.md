# Architecture, Scaling, Reuse, Persistence, and Integration Reference

## 1. System boundary
For substantial systems identify:
- canonical owner;
- inputs/outputs;
- dependencies and dependency direction;
- public contracts/events/queries/commands;
- lifecycle/initialization/shutdown;
- failure behavior;
- neighboring systems that consume or mutate state.

Prefer stable contracts around volatile implementation details.

## 2. Separate meanings of state
When applicable distinguish:
- **definitions/configuration** — what can exist;
- **runtime state** — what is happening now;
- **player/discovery knowledge** — what a specific actor knows;
- **campaign/session state** — what this playthrough changed;
- **presentation/cache state** — derived/rebuildable data.

Do not merge these only because a single class or save file could technically hold them.

## 3. Data-driven design
Use data-driven policy where it improves tuning, content creation, variation, testing, or modding. Avoid moving behavior into data merely to claim flexibility.

Define:
- stable IDs/references;
- schema/validation;
- defaults/overrides;
- invalid-data behavior;
- authoring source vs runtime representation;
- canonicalization/determinism where required.

## 4. Persistence/versioning/migration
For save-dependent systems decide early:
- what persists;
- schema/version identifiers;
- backward-compatibility window;
- migration strategy;
- unknown/missing definition behavior;
- corruption/integrity handling;
- load failure/recovery;
- semantic vs byte-equivalence requirements;
- export/import/modding policy if relevant.

## 5. Scale is a vector, not a single number
Define scale axes relevant to the system, e.g.:
- entities/objects/systems/players;
- active vs dormant items;
- update/event rate;
- simultaneous queries;
- save size;
- content definitions;
- network replication volume;
- pathfinding/simulation jobs;
- lifetime accumulated records.

For each important axis define:
- **Nominal** — ordinary expected workload;
- **Target** — product requirement;
- **Stress** — deliberate margin/overload test;
- **Failure/guardrail** — where behavior degrades/rejects safely.

## 6. Resource envelope
Measure only resources that matter, such as:
- main-thread/frame time;
- worker CPU utilization;
- memory/allocations/GC;
- GPU if relevant;
- I/O and save/load duration;
- storage/artifact size;
- network bandwidth/packet rate;
- background processing budget.

Budgets must be project-specific. Do not copy a percentage or threshold from another system without re-deriving it.

## 7. Reuse test
Before calling a system reusable, name at least one realistic second consumer or extension case.
Then identify:
- reusable core;
- game-specific policy/adapters;
- public surface;
- extension points intentionally supported;
- unsupported internal surface;
- version compatibility;
- clean-consumer test.

Avoid speculative abstraction that increases indirection before a consumer exists.

## 8. Clean-consumer / conformance testing
For a declared reusable package/module, validate it from outside its home environment using only supported public contracts. This exposes hidden dependency/coupling.

## 9. Determinism and concurrency
Do not add determinism/threading/ECS automatically. Ask what claim requires them.
When required define:
- deterministic inputs/state/order;
- RNG seed/stream ownership;
- floating-point/platform tolerance;
- job/thread ownership;
- synchronization/atomicity;
- event ordering;
- replay/conformance expectations.

## 10. Error taxonomy and observability
Define actionable categories rather than generic failure:
- invalid configuration;
- missing dependency;
- recoverable runtime condition;
- persistence/version incompatibility;
- corrupted input;
- resource/scale guardrail exceeded;
- programmer invariant violation.

Provide logs/metrics/debug views appropriate to diagnose them.

## 11. Integration review
Periodically examine:
- dependency fan-out;
- duplicate abstractions;
- contract churn;
- hidden cross-system state mutation;
- event storms/order coupling;
- save/schema drift;
- resource accumulation;
- tooling/content burden;
- tests that no longer reflect contracts.

A milestone can pass locally while the overall system degrades; integration gates catch that.

## 12. Pragmatic software-design principles
Use SOLID, Clean Architecture, composition, dependency inversion, modularity, state machines, event-driven design, ECS/jobs, and data-driven techniques **where they solve a real constraint**. Prefer the simplest architecture that satisfies current requirements while preserving explicitly required future feasibility.

## 13. Gameplay decisions before handoff

For a change to gameplay ownership, timing, reuse or performance, use the existing K13 Architecture and Decisions pages. Trace one input from intent to committed outcome to visible feedback. Name the authoritative writer, readers, lifetime and reset point. Record which clock advances rules, where random streams originate, what can be predicted and how corrections reach the display. Keep title tuning and host APIs outside portable mechanisms.

Choose the smallest design that preserves the behavior. A cooldown may need only a deadline. Cancellation during several exclusive weapon modes may justify explicit transitions. A replayable input needs identity and order. A HUD can observe a committed event without owning the rule. For a proposed optimization, provide the measured bottleneck and simpler comparison.

Pair each material choice with the failure it addresses and a K09 check. Resolve game design choices in ChatGPT before handoff. Codex uses `bh-game-programming-patterns` to implement or review the approved decision within the assigned scope.

## 14. What varies across instances, actions and hosts?

- **Instances.** A Type Object describes a variant by stable ID. A Factory validates and creates it. Keep live values local. A Flyweight shares immutable data when beneficial. Specify the definition revision for replay.
- **Actions.** Put tuning in data. Use Strategy for interchangeable algorithms, State for legal transitions over time and Decorator for optional behavior around an operation. Decide eligibility, ordering, ties, stacking and cancellation where relevant.
- **Hosts.** An Adapter converts host input to intent. The simulation owns decisions. A presenter can translate committed snapshots for a view. Define who can see each value and how a late view catches up. For double buffering, state when readers release a slot and how a slow reader affects publication.

Apply SOLID to the affected boundaries. Identify independent reasons to change, a real extension case, guarantees shared by substitutes, the smallest contract each consumer needs and the direction of dependencies. Keep title decisions in the game and host dependencies outside portable rules.

## Optional interface and input boundary

Keep action mapping in the host. Route normalized actions through one active input owner. Define what happens on held controls, dialog entry, blur, device loss and closing input. A modal can suppress local fire while an authoritative match continues. Describe mapping conflicts, reset and persistence. For a supported pad define directional neighbors and back behavior.

Portable game rules publish committed values. Define the units, rounding, sequence and entity identity for the adapter. A replacement view seeds from the current snapshot before subsequent changes, removes old subscriptions and ignores stale events. Separate durable status from transient feedback. Browser controls can use native HTML over Three.js while spatial markers follow projected coordinates. Keep DOM, client storage and engine types out of the portable simulation.

## Shared modules across repositories

Use the game's local catalog to determine file ownership. Request a private studio registry snapshot for shared module discovery and impact. Compare API, semantics, stable owner, version, commit, targets, dependencies and actual consumer pins. Reuse or configure an existing contract first. A missing reusable capability can justify a Framework Module Request (FMR) for creation or extension. Promotion needs a matching source, two materially different consumers and a regression test. Specify data compatibility, prior pin, migration and rollback. Keep the game policy and adapters local.

Use independent execution scopes for provider and consumer. A request describes the need and acceptance criteria. A delivery identifies a concrete provider commit. The consumer must verify that exact dependency against the game. Acceptance and publication remain producer decisions. Preserve the request snapshot even after the live registry advances.

### Framework placement

Read the approved private registry and check its revision against the owner copy. Distinguish foundations, simulation, world content, gameplay, AI, online services and host adapters. Pick the owner by responsibility. For example, terrain generation produces a world, motion updates it, AI chooses a route, and the client displays it. A reusable binding lives with the adapter owner. The game's actual presentation and tuning stay local. Preserve exact registered IDs and paths. Planned results indicate where to request work. Only a module with a verified API and pinned implementation can satisfy a build.

## Add a Windows client to an existing game

Keep portable code free of SDL, DOM, GPU and provider handles. Share typed input commands and read-only presentation data across hosts. Each host owns device discovery, capture, focus, rendering, packaged assets and diagnostics. Document the graphics backend, coordinate conventions, clock, input ownership, release requirements and supported devices. Give each build file a single owner. A planned framework row cannot supply a runtime dependency.

For an approved SDL3 design, keep SDL GPU, DXIL, fonts and Windows settings in the native host. Preserve the browser's own renderer, input path and schedule. An offline trial needs a launch path with no service dependency. Use an existing native target and a separate web target. Choose the delivery order from the approved design.

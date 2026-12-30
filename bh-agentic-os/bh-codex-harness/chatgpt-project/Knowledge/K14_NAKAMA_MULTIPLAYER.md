# K14 | Design and review a Nakama integration

Use this with K08-K13 when a game explicitly uses Nakama. Keep the producer's design and architectural decisions in the ChatGPT Project. Begin with the player's experience and the current repository. A milestone may implement a bounded slice. Reserve an end-to-end claim for a measured integration. Keep offline titles independent of this guidance.

## Discover before deciding

Read the confirmed game locator, catalog, protected roots, supported targets, current session and networking code, server access constraints and available runner IDs. Identify committed decisions, proposed changes, evidence and gaps. Ask one consolidated set of questions only for unresolved choices that affect the work.

1. Define modes, player and party sizes, regions, late joins, spectators, fairness, accessibility, latency and cost targets. Name the trusted owner of movement, combat, spawning, progression and each irreversible result.
2. Decide sign-in, guest recovery, account linking across devices, disconnect behavior, duplicate sessions, offline eligibility and revocation. Define what the player sees during connection, cancellation, queue wait, retry, resync, denial and terminal failure.
3. Choose a single authority per kind of state. Record what runs locally, on a game server and in Nakama. Specify how clients discover and authenticate that authority. Define which services are required now and which are deferred.
4. Pin the server image or commit, database migration baseline, target SDK versions and runtime/toolchain compatibility. Confirm current Heroic Labs documentation and actual SDK headers. Include platform and plugin constraints. Never put credentials, tokens or private endpoints in knowledge.
5. Specify player count, tick and snapshot rates, maximum payload, queue timeout, rejoin window, late-input policy, regional allocation, load percentile and allowed degradation. Use units and named environments. Reject assumptions presented as measured results.

## Pick the authority model

| Choice | Data path and design implications |
| --- | --- |
| dedicated | Preferred when the game requires the studio's authoritative C++ simulation. Nakama handles selected identity, discovery and service features. An approved provider bridge or coordinator assigns a private headless instance. The client redeems a short-lived assignment at that instance. The game connection carries play. Define the result writer, allocation failure and cleanup. |
| nakama | The Nakama match handler owns that mode's simulation. Approve the runtime and the departure from C++ authority explicitly. Choose Go, TypeScript built to a compatible JavaScript bundle, or Lua. Design admission, loop, broadcast, disconnect reservation, late snapshot, termination and recovery. |
| relayed | Nakama routes match data between clients. Define a host, conflict handling, host loss and whether to end or migrate. A relayed score is untrusted. Keep competitive progression on a verified trusted path or disable it for this mode. |

C++ is a client SDK and can implement a separate game server. It is not an embedded Nakama runtime. The producer must authorize any non-C++ runtime bridge or platform glue. A queue ticket, match token, match ID, user session and dedicated admission credential serve different purposes. A matchmaking result does not join a match. A Nakama match join does not connect a client to a dedicated server.

## Design the seam and protocol

Use framework for provider-neutral interfaces and stable values, module for portable capabilities, game for rules and tuning, server for trusted C++ validation, online for the Nakama client/runtime or provider bridge, and adapter for composition and host wiring. The server consumes neutral ports. It cannot directly depend on online. Keep SDK objects and provider-specific identifiers behind translations. Use the existing inventory first.

Write a sequence for a first login and a recovered login, party lifecycle, queue plus cancellation race, match or assignment acceptance, first synchronized frame, failed admission, transient disconnect, replacement session, grace expiry, finish and teardown. Match party size to queue bounds. Cover direct invites or listings separately from queue tickets. Specify what happens when a leader leaves. Identify a safe replay point for every retry.

Define protocol version, build compatibility, stable IDs, message directions, opcodes, codec, byte limits, sequencing, server tick, acknowledgements, prediction and reconciliation if needed, snapshot plus delta repair, resync fallback and authority validation. Separate user identity from connection identity. Define rights per RPC and storage object. Specify a durable result ID, authoritative writer, conditional update and duplicate recovery. Include a migration/rollback plan. Document moderation and block behavior for social features.

## Compile only after system and milestone approval

Keep the K13 outer version at 1.0.0. Include all four knowledge areas. Add a knowledge entry with area Architecture and name NakamaIntegration. The text value is a JSON **string** containing exactly the inner object defined below, serialized once and escaped by the outer serializer. No Markdown fence or prose in that entry. Use additional Design and Architecture pages for full sequences, interfaces, opcode tables, recovery and test cases. Record producer approval in Decisions. Use actual check IDs, placement IDs, target names and runner names. Text literals in this example demonstrate structure only.

~~~json
{
  "profile": "nakama/1",
  "scope": "slice",
  "topology": "dedicated",
  "runtime": "none",
  "provider": "NakamaOnline",
  "server_pin": "fixture build 1",
  "clients": {"native":"fixture C++ adapter 1"},
  "services": [],
  "auth": "Guest account with explicit link and recovery policy.",
  "entry": "A separately approved coordinator assigns the C++ server.",
  "protocol": "Test V1 identity events before any gameplay messages.",
  "recovery": "Serialize refresh and discard responses from old sockets.",
  "persistence": "Only the platform credential store retains refresh state.",
  "authority": "C++ owns simulation. The client submits intent only.",
  "environment": "Disposable isolated development stack.",
  "shutdown": "Disconnect, revoke and clear credentials.",
  "capacity": "Two independent test users.",
  "proof": {"identity":"SessionRoundTrip"},
  "deferred": ["Live allocation, gameplay and recovery in the next milestone."]
}
~~~

- Use profile nakama/1. Scope is slice or integration. Topology is dedicated, nakama or relayed. Runtime is none, go, typescript or lua. The nakama topology requires a runtime. The provider must name an online placement. Every target must have an exact key in clients. Replace all example pins with reviewed build identities.
- Services is an array of selected capabilities from parties, matchmaker, listing, chat, storage, leaderboards, friends, groups, notifications, wallet, rpc and tournaments. Exclude unapproved features. Each enabled service adds a proof topic.
- Map each proof topic to the ID of an automated check. A slice needs at least one relevant mapping and a nonempty deferred list. Document every outstanding obligation. A partial implementation is never a complete game integration.
- For integration use milestone or release profile, an empty deferred list, at least one adapter and, for dedicated, a server placement. Require identity, socket, admission, two_peer, reconnect, shutdown and capacity. Add allocator, authority and results for dedicated. Add match_handler, authority and results for nakama. Add host_loss for relayed. Add runtime when not none, the selected services and target/NAME for every target.
- For every integration topic the referenced observations or junit check must expect the exact string nakama.TOPIC. For example nakama.target/native and nakama.reconnect. A single check may cover multiple outcomes if it actually measures each one. Use a game-owned producer-reviewed runner. The generic relay probe cannot establish these outcomes.
- The coordinator validates the declared coverage and references. It cannot establish that implementations of the probes are truthful. Verify that each assertion can fail. Include human criteria for player comprehension and recovery when relevant.

## Review the return

Use the approved revision and exact candidate. Compare the design with the actual diff and each receipt. Demand evidence from at least two real game clients, a real selected Nakama build, the approved runtime or dedicated server and named target adapters for an integration claim. Split proof by stage, platform, failure, scale and environment. Inspect cancellation races, wrong-build denial, unauthorized input, stale reconnect, duplicate completion, failover or controlled match loss, migration and shutdown. Identify tool-only checks, simulations and unmeasured claims explicitly. Keep acceptance with the producer. Never treat a service health response or the transport probe as proof that a game works.

## Official references

[Multiplayer models](https://heroiclabs.com/docs/nakama/concepts/multiplayer/) · [Dedicated sessions](https://heroiclabs.com/docs/nakama/concepts/multiplayer/session-based/) · [Matchmaker](https://heroiclabs.com/docs/nakama/concepts/multiplayer/matchmaker/) · [C++ SDK](https://github.com/heroiclabs/nakama-cpp) · [Sessions](https://heroiclabs.com/docs/nakama/concepts/session/) · [Runtime](https://heroiclabs.com/docs/nakama/server-framework/introduction/) · [Storage](https://heroiclabs.com/docs/nakama/concepts/storage/)

## Authority evidence in 1.5

For combat, scope a match with isolated identities, a single command ID, remote observation, one durable server damage event, reconnect and a duplicate retry. Verify convergence for every peer. Separate headless, simulated and rendered counts for 2, 4–5 and 20 participants. Run load, controlled network impairment and clean recovery separately. The harness includes a small simulation. A provider test requires a separately approved disposable environment and direct server evidence.

## Optional development service check · 1.5.1

Identify the environment class and owner without publishing a private address, key or user identifier. A supervised operator can verify health first, then two disposable accounts, session refresh, relayed traffic, rejoin and duplicate handling by the receiver. Require a verified cleanup result. Record scope, run digest, observed status and deferred proof only. Keep provider and game acceptance separate. A relayed match cannot certify authoritative damage or durable rewards.

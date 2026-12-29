# Server and online service implementation guide

Translate the approved design into one data path per message type. Use service-specific types inside online or a host adapter. Keep neutral ports in framework, optional reusable behavior in module, title rules in game and authoritative C++ commands in server. The composition adapter connects the server to provider ports. Do not add server-to-online or game-to-adapter dependencies.

## Pin and boot

1. Inspect the game's infrastructure manifests. Pin Nakama, database and migration versions, runtime API definitions or plugin builder, client SDK and transport schema. Resolve compatibility against the selected artifacts. Check already registered runtime names so there is only one handler per contract.
2. In an approved local environment, provide a reproducible configuration for a private database, its readiness, a database migration using the same Nakama release, server startup, runtime module directory, health probe and clean shutdown. Distinguish readiness from actual RPC registration by invoking a harmless authenticated capability. Include migration failure and rollback instructions. Keep any stateful data outside disposable images.
3. Bind local development access to loopback and keep the console and database private. Verify WebSocket upgrades, TLS, proxy timeouts, transport limits and client version compatibility before use outside a local lab. Parameterize environment configuration through the producer's secret store and runbook. Keep client-facing socket key, runtime HTTP key, database, console, access and refresh signing configuration separate. Never ship privileged material with clients or write it into fixtures.
4. For runtime none, document the existing trusted integration point. If the design needs a new registered hook or RPC, runtime none is a conflict. Ask ChatGPT to approve a supported provider module or revise the flow. No language choice is automatic.
5. For Go, match the approved server release, builder, Go compiler, nakama-common, architecture and shared dependencies. Build and load-test the plugin on the intended server platform. For TypeScript, pin definitions and emit the supported JavaScript bundle and entry point. Do not rely on Node, browser or native APIs in the embedded VM. For Lua, pin modules, paths and startup registration. Test the actual runtime load and compatible error responses, including an intentional wrong-configuration case.

## Runtime implementation map

Use the game's pinned signatures. These entry points were checked against the [Go runtime interface](https://github.com/heroiclabs/nakama-common/blob/cc0243df52a54b5a62f0d6d48b690fe89142c3ac/runtime/runtime.go), [TypeScript definitions](https://github.com/heroiclabs/nakama-common/blob/cc0243df52a54b5a62f0d6d48b690fe89142c3ac/index.d.ts) and [authoritative examples](https://heroiclabs.com/docs/nakama/concepts/multiplayer/authoritative/). Use only the selected runtime. A dedicated integration may have a coordination handler with no simulation, or no embedded handler at all.

| Operation | Go plugin | TypeScript bundle | Lua module |
| --- | --- | --- | --- |
| Register callable API | initializer.RegisterRpc | initializer.registerRpc | nk.register_rpc, function before ID |
| Handle matched roster | initializer.RegisterMatchmakerMatched | initializer.registerMatchmakerMatched | nk.register_matchmaker_matched |
| Resolve handler | initializer.RegisterMatch with constructor | initializer.registerMatch with handler object | Resolve the returned match module by its name |
| Start a Nakama match | nk.MatchCreate | nk.matchCreate | nk.match_create |
| Read and conditionally write | nk.StorageRead and nk.StorageWrite | nk.storageRead and nk.storageWrite | nk.storage_read and nk.storage_write |

For a Go handler implement all seven methods on the registered runtime.Match type. The TypeScript equivalent supplies matchInit, matchJoinAttempt, matchJoin, matchLeave, matchLoop, matchTerminate and matchSignal. Use the typed dispatcher for broadcasts and label changes. Check registration and creation errors at their source. Test the real module load with a valid request, an unauthenticated request and an incompatible build. Confirm the exact matched result reaches both clients. Reject a relay fallback whenever an authoritative or coordination match is required.

For example, a dedicated design may approve an assignment RPC taking a coordination match reference, protocol version and retry ID. Look up the current user from context, require that user's confirmed roster entry, check build and lease, and return only that user's assignment. A repeated request must not allocate another seat. On redemption enforce expiry, single use, assigned instance and the approved replacement policy. A player must never choose the trusted result writer. Keep the contract's request and response versions in the game knowledge pages.

## Shared control flow

Use a player-scoped RPC for player actions. Derive the actor from authenticated context. Validate the shape, bounds, membership, authenticated authorization and current state before work. Check provider rate limits and map transient, denied and conflict errors to the game's contract. For server-only RPCs use a trusted server credential over the approved protected connection, reject player-context calls, verify the expected backend or instance association and require request identity. A missing player ID alone is insufficient authentication. Avoid privileged keys in URLs and logs. Never give the runtime HTTP key to a game client.

Use registered before hooks when a submitted action must be rejected or normalized before it takes effect. Use after hooks for appropriate follow-up, without relying on a failed after hook to undo a completed action. Do not return full contexts or secrets. Define retries, side effects, cancellation and timeouts for every remote operation.

- **Matchmaker.** Decide min/max, team size multiple, region and widening rules. Validate requirements against party size. Decide what happens when distribution or latency would make a match unfair. Validate or derive trusted skill and entitlement outside client properties. Subscribe before ticket submission. Test solo and party cancellation, disconnection and late results.
- **Match listing.** Use bounded, non-secret JSON labels for searchable attributes. Update labels when joinability changes. Readers still need admission controls. A listing is a snapshot, not a reservation.
- **Direct invitation.** Limit validity and roster membership. Provide distinct errors for expired, full, wrong-build and revoked invitations. Never convert possession of a public identifier into authorization.

## Dedicated C++ game server

Use the [session-based model](https://heroiclabs.com/docs/nakama/concepts/multiplayer/session-based/) as a starting point. Check the availability and edition of any selected fleet provider. The following reservation protocol is a BH design pattern that must be implemented in the game. It is not a built-in Nakama allocation command.

| Stage | Trusted operation | Required failure handling |
| --- | --- | --- |
| Match or invite | Turn the trusted roster into an allocation request with unique ID, build, capacity, region and expiry. An optional Nakama coordination match has its own ID. | Dedupe retries. Do not allocate twice after a delayed response. |
| Allocate | A private coordinator selects or starts an instance, records the reservation and waits for a ready acknowledgement from the approved build. | Time out, compensate, release seats and notify clients. Do not route to an unhealthy instance. |
| Assign | Return a user-bound, session-specific admission credential and endpoint to each eligible player through an authenticated channel. Use the approved issuer or opaque single-use redemption service. | Reject wrong roster, audience, build, expired and replayed admissions. Avoid endpoint or token leakage in labels and events. |
| Enter | The game transport establishes a connection to the C++ instance. Atomically redeem the admission, bind the connection and transfer current state. | Do not activate input until admission and baseline are acknowledged. Reconcile races between old and replacement sessions. |
| Simulate | Validate allowed input, actor, tick window, bounds and sequence. Let C++ advance the authoritative state. Keep high-frequency payloads on the approved gameplay transport. | Reject impossible or repeated actions. Bound queue growth and resync slow consumers. Define behavior during temporary loss of online services. |
| Finish | Authenticate the reporting instance, verify the allocated roster and persist a versioned result with a stable match and result ID. | Retain pending outcomes until confirmed. Retrying a report cannot grant the same result twice. |
| Drain | Stop admissions, finalize records, revoke reservations, update labels and return or shut down the instance. | Recover orphaned leases and incomplete reports on restart. Retain audit evidence. |

With a matched hook, returning a Nakama match ID creates a join target in Nakama. Use that only when an actual coordination or authoritative match exists. Do not return a host and port as a match ID. A dedicated provider can instead use an explicitly designed authenticated assignment path. Document correlation, delivery, expiry, failover and rejoin. Test the C++ instance and the provider independently and together.

## Nakama-hosted authority

Register the match handler at startup. Create it through an authorized RPC or a matchmaker-matched handler using the runtime's actual name. Return its real match ID. A matched handler returning no match ID can fall through to relay. Detect this mismatch immediately. Check the runtime's callback signatures and state-return shape against the approved release.

| Callback responsibility | Implementation work |
| --- | --- |
| Init | Construct match-local state, roster constraints, phase, tick rate, small public label and an empty timeout. Budget loop time below the tick interval. |
| Join attempt | Verify identity, build, phase, seats, roster, duplicate user policy and rejoin entitlement. Bound short reservations for concurrent joins. Reject with a safe reason. |
| Join | Reconcile confirmed presences with pending seats. Deliver a targeted snapshot and publish the approved roster delta. |
| Loop | Decode bounded messages. Derive senders from service context. Check opcode, actor, limits and sequence. Update state once per valid intent. Dispatch deltas to entitled recipients. Advance deadlines even when no messages arrive. |
| Leave | Remove the precise session. Apply the approved grace period, forfeiture or replacement rule. Release abandoned reservations. |
| Signal | Process only the defined internal command set against current state. Keep game clients on player-authorized APIs. |
| Terminate | Stop accepting work and finish durable operations within the permitted shutdown interval. Explicitly end normal matches and empty matches through the runtime's documented state termination result. |

Do not count on an empty authoritative match shutting itself down. Design recovery from abrupt process loss separately from graceful termination. Avoid unbounded network or database work inside the tick loop. For long turns, consider a separately approved persistent turn record with version checks.

## Relay and persistence

A relayed session has no gameplay arbiter in Nakama. Specify host selection, sequencing, snapshot requests, disconnect policy and conflict resolution. Explicitly test host loss and the final departure. Do not persist client-asserted wins or valuable assets as trusted outcomes.

For each storage object define collection, owner or server ownership, key, schema, read/write permissions and migration. Keep authoritative writes server-only. Derive the owner from the validated identity. Use version-matched writes for concurrency and create-only semantics where required. Re-read after conflicts, revalidate the intended transition and retry within bounds. Distinguish permission denial from stale version. Runtime access can bypass client permissions, so enforce ownership in runtime code.

Define the transaction boundary for the result receipt, inventory, wallet and progression. If one atomic operation cannot cover all sinks, use a durable pending record and idempotent per-sink processing with reconciliation. Test a crash before and after each effect. A separate result flag written after granting is insufficient. Keep leaderboard submissions authoritative for trusted rankings. Define tournament windows, ties, score operators and repeat submissions. Check group and friend permissions, chat moderation, notification deduplication and pagination where used.

## Observable behavior

Provide structured, redacted counters for authentication failures, queue time, allocation time, admission denial, roster size, tick cost, dropped messages, reconnections, snapshot recovery, storage conflicts, pending finalizations and result deduplication. Include build, environment, workload and sample windows. Never log tokens, raw identifiers, private player text or entire request bodies. Define a version-compatible rollout and rollback including active matches, cached clients and saved data.

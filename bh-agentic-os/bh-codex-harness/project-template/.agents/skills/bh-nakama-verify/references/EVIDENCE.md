# Evidence matrix for nakama/1

Use per-game runners or JUnit outputs with the installed harness. For full integrations each approved topic maps to a check whose expected list includes nakama. followed by the exact topic below. Use a distinct measured assertion for each token. If the test is not executable, fails its control or produces no current result, withhold the token and report the issue. Do not generate passing tokens by iterating over the design record.

## Common obligations

| Topic | Positive assertion | Counterexample or recovery |
| --- | --- | --- |
| identity | Two accounts sign in, refresh and restore the intended identity. | Expired or revoked refresh, duplicate link, account switch and logout cannot expose the old account. |
| socket | Actual game clients connect, receive callbacks and maintain accurate session rosters. | Disconnect during load, silence, old-generation callbacks and repeated startup do not leave stale state. |
| admission | The intended player enters the correct compatible session exactly once. | Deny a wrong version, full session, unauthorized roster or expired ticket. Test cancellation versus a late match. |
| two_peer | One real client's action produces the expected authoritative state at the other game client. Correlate operation and baseline IDs. | A duplicate or malformed action cannot apply a second transition. Detect a wrong destination or stale snapshot. |
| reconnect | A disconnected player resumes the correct current state inside the approved window. | Confirm denial or clean re-entry outside grace. Old session departure cannot evict a new occupant. Verify each separate transport. |
| shutdown | Leave, game close and server drain release the correct tickets, resources, member records and reservations. | Restart or abandon the last peer. Check empty match expiry, pending saves and outstanding allocations. |
| capacity | Run the approved workload against the named build. Record concurrent users, rates, payloads, percentiles and error counts. Compare actual values to the approved budget. | Demonstrate overload handling and that a deliberately failed budget stops the test. A two-user smoke test alone does not measure capacity. |
| target/NAME | A real build for that exact target runs the integration scenario through its adapter. | A different target, editor-only run or stale executable cannot establish support. |

## Topology obligations

| Topic | What must be observed |
| --- | --- |
| allocator | Dedicated server assignment, instance readiness, per-player redemption and release. Exercise no capacity, timeout, replay and expired credentials. |
| authority | The approved authority rejects an invalid intent and accepts a valid one. The same outcome reaches both peers. Test server-owned state and late input. |
| results | Finalize through the trusted path. Retry the same outcome and restart between effects. Verify exactly one durable grant and correct reconciliation. |
| match_handler | Real Nakama handler initialization, rejection and admission, targeted baseline, validated loop, leave, signal and end behavior. Reject an unexpected relayed result. |
| host_loss | The relay host exits. Observe the approved end or migration strategy and confirm no trusted rewards are accepted from clients. |
| runtime | Correct artifact and registrations are present. Exercise one approved operation and a denied request. A missing or incompatible runtime fails readiness. |

## Selected services

| Topic | Representative proof |
| --- | --- |
| parties | Test invite or join request, leader transition, roster reconciliation and all-member queue results. |
| matchmaker | Validate constraints and result kind, remove a pending ticket, disconnect and reject a late result. A match still needs admission. |
| listing | Filter by approved labels, refresh stale entries and reject a now-full or incompatible result. |
| rpc | Prove caller identity, role, input bounds, response version, error mapping and safe replay. Deny player calls to trusted-only operations. |
| storage | Prove ownership, forbidden writes, version conflict, schema migration and reconnect read-back. |
| leaderboards | Verify authorized submissions, operator behavior, score bounds and duplicate result handling. |
| tournaments | Check window boundaries, ties, score submission and reward deduplication. |
| wallet | Verify durable server changes, ledger reconciliation, retries and rejected client grants. |
| chat | Verify room membership, block behavior, safe history, pagination and resubscription. |
| friends | Verify request, accept, block, removal and consistency across devices. |
| groups | Verify role transitions and authorization after removal. |
| notifications | Verify routing, cursor recovery, deduplication and no cross-account delivery. |

## Test design

A deterministic fixture can prove a state machine. A local HTTP and WebSocket exercise can prove a provider transport. A full claim needs the actual game, approved targets and service participants. Use independent game clients A and B, a controlled server and an additional denied identity when needed. Capture build identity, environment class, workload, seed, operation sequence and result counts. Keep raw logs private and redact before generating a return.

For a representative result test, establish a baseline ledger, issue the same approved request twice with identical identity, interrupt the finalizer, reconnect and re-read persistent state. Assert one net change and a consistent result receipt. A broken fixture that increments twice must fail before this check is accepted.

For real-time performance, separate client pump delay, RTT, queue wait, allocation delay, tick time, bandwidth and recovery time. Fix the target, build mode, seed, warm-up and sample sizes. Compare percentiles and failure rates to the decision record. Avoid extrapolating a desktop localhost timing to the web or a console.

Include the reviewed plan, candidate, check and run IDs, environment and target matrix, pass and failure details, limitations and human criteria in the return. Never publish credentials, raw player data or private service URLs. The producer performs final sign-off.

## Connection transitions

For an approved multiplayer criterion select the relevant rows below. Cross each with a clean run and the approved fault conditions. Record where the fault was applied, how often the transition occurred, the expected and observed effects, and recovery time. Test duplicate application commands separately from transport delay, jitter or loss.

| Transition | Fault to exercise | Observation |
| --- | --- | --- |
| Assigned to admitted | Cancel while admission is pending, then deliver the old success | No roster entry or callback survives cancellation. A fresh admission still works. |
| Valid intent to committed result | Delay confirmation after the authority commits the result | Correlate one match, actor, stable command ID, authoritative event and remote observation. A predicted client effect alone cannot prove commitment. |
| Disconnected to resumed | Resend that command after a new connection is admitted | Check one total committed effect and convergence on both clients. In a separate control, a new eligible command must still succeed. |
| Snapshot to presentation | Delay one remote update, then restore delivery | Observe the approved divergence and recovery limits. Keep visual smoothing out of the authoritative state. |
| Leaving to rejoining | Deliver an old departure after the new session joins | The old session cannot remove its replacement. After final shutdown, all owned sessions are gone. |

For a dedicated topology verify the headless server's decision separately from Nakama admission. Test host migration only for a topology that defines it. If the profile denies reconnect, assert denial and exercise the approved fresh entry path instead. Keep the existing topic names and use separate checks for extra observations.
